"""
Hoval TTE-GW Modbus Register Scanner

Reads a curated set of Modbus registers from a Hoval TTE-GW gateway and
classifies each one as available / unavailable / implausible.

Output: hoval_scan_result_<timestamp>.xlsx in the current directory.

Target system (example):
- Hoval UltraSource heat pump with buffer tank
- 1 heating circuit (HK1)
- 1 hot water tank (Warmwasser 1)
- Hoval TTE-GW LAN gateway (Modbus TCP)

Usage:
    python scan_hoval.py --host 192.168.1.50
    python scan_hoval.py --host 10.0.0.42 --port 502 --slave 1
"""

import argparse
import time
from datetime import datetime

import pandas as pd
from pymodbus.client import ModbusTcpClient
from pymodbus.exceptions import ConnectionException, ModbusException

# Pause between requests (seconds) — keeps load on gateway and HA low
DELAY_BETWEEN_REQUESTS = 0.1

# Per-request timeout
REQUEST_TIMEOUT = 3

# === REGISTERS TO SCAN ===
# Format: (address, name, type, unit, comment)
# type: 'int16', 'uint16', 'int32_high', 'uint32_high'  (32-bit reads 2 registers)
# All addresses come from the Hoval TTE-GW Modbus datapoints spreadsheet.

REGISTERS = [
    # === Range 1400-2000: existing sensors (HKW module) ===
    (1477, "Outdoor temperature", "int16", "°C", "existing sensor"),
    (1478, "Heating circuit operating mode (UFH)", "uint16", "", "existing sensor"),
    (1493, "Heating circuit room setpoint (UFH)", "int16", "°C", "existing sensor"),
    (1499, "Hot water setpoint", "int16", "°C", "existing sensor"),
    (1500, "Hot water actual", "int16", "°C", "existing sensor"),
    (1501, "Heating status (HC controller)", "uint16", "", "existing sensor"),
    (1504, "Hot water status", "uint16", "", "existing sensor"),
    (1505, "UFH heat quantity high", "uint16", "kWh", "existing sensor"),
    (1506, "UFH heat quantity low", "uint16", "kWh", "existing sensor"),
    (1507, "HP operating hours high", "uint16", "h", "existing sensor"),
    (1508, "HP operating hours low", "uint16", "h", "existing sensor"),
    (1513, "Heating circuit flow actual (UFH)", "int16", "°C", "existing sensor"),
    (1516, "HP cycles high", "uint16", "", "existing sensor"),
    (1517, "HP cycles low", "uint16", "", "existing sensor"),
    (1539, "Hoval operating status", "uint16", "", "existing sensor"),

    # === Range 16000: buffer tank (PS module, UnitId 129) ===
    (16516, "Buffer status", "uint16", "", "PS module UnitId 129"),
    (16517, "Buffer setpoint", "int16", "°C", "PS module UnitId 129"),
    (16518, "Buffer PF/KPF2 actual (top)", "int16", "°C", "PS module UnitId 129"),
    (16519, "Buffer PF2/KPF actual (bottom)", "int16", "°C", "PS module UnitId 129"),

    # === Range 19000: power sensors ===
    (19562, "UFH flow setpoint (legacy)", "int16", "°C", "existing sensor"),
    (19658, "Heating energy high", "uint16", "kWh", "existing sensor"),
    (19659, "Heating energy low", "uint16", "kWh", "existing sensor"),
    (19706, "UFH pump / total energy high", "uint16", "?", "CAUTION: address used twice"),
    (19707, "Total energy low", "uint16", "kWh", "existing sensor"),

    # === Range 20100-20200: HK1 setpoints (FW UnitId 204) ===
    (20131, "HK1 heating operating mode", "uint16", "", "FW UnitId 204"),
    (20136, "HK1 normal room temperature", "int16", "°C", "FW UnitId 204"),
    (20137, "HK1 eco room temperature", "int16", "°C", "FW UnitId 204"),
    (20146, "HK1 room setpoint", "int16", "°C", "FW UnitId 204"),
    (20176, "HK1 HC controller status", "uint16", "", "FW UnitId 204"),
    (20187, "HK1 room actual", "int16", "°C", "FW UnitId 204"),
    (20192, "HK1 flow actual", "int16", "°C", "FW UnitId 204"),

    # HK2 control probe (should NOT exist on a single-circuit system)
    (20132, "HK2 heating operating mode [probe]", "uint16", "", "should not exist"),
    (20193, "HK2 flow actual [probe]", "int16", "°C", "should not exist"),

    # === Hot water 1 (FW UnitId 204) ===
    (20151, "WW1 operating mode", "uint16", "", "FW UnitId 204"),
    (20156, "WW1 normal hot water temperature", "int16", "°C", "FW UnitId 204"),
    (20157, "WW1 eco hot water temperature", "uint16", "°C", "FW UnitId 204"),
    (20166, "WW1 hot water setpoint", "int16", "°C", "FW UnitId 204"),
    (20167, "WW1 hot water actual SF", "int16", "°C", "FW UnitId 204"),
    (20181, "WW1 hot water controller status", "uint16", "", "FW UnitId 204"),

    # === Range 23000: HK1 actuators ===
    (23258, "HK1 mixer", "uint16", "%", "FW UnitId 204"),
    (23259, "HK1 pump", "uint16", "", "FW UnitId 204"),
    (23260, "HK1 flow setpoint", "int16", "°C", "FW UnitId 204"),

    # === Hot water actuators ===
    (23273, "WW1 SLP1 charge pump", "uint16", "", "FW UnitId 204"),
    (23274, "WW1 SLP2 charge pump", "uint16", "", "FW UnitId 204"),
    (23275, "WW1 circulation loop temperature", "int16", "°C", "FW UnitId 204"),
    (23276, "WW1 circulation pump", "uint16", "", "FW UnitId 204"),

    # === Heat pump (range 25000-27000) ===
    (25611, "HP electrical power", "int16", "W", "ASSUMPTION, verify!"),
    (25612, "HP thermal power", "int16", "W", "ASSUMPTION, verify!"),
    (27490, "HP COP", "int16", "", "ASSUMPTION, verify!"),
    (27491, "Geothermal source temperature", "int16", "°C", "existing sensor"),
    (27492, "Geothermal return temperature", "int16", "°C", "existing sensor"),

    # === HK1 heating curve parameters (range 26900) ===
    (26914, "HK1 base point flow temp heating curve", "uint16", "°C", "FW UnitId 204"),
    (26919, "HK1 base point outdoor temp heating curve", "int16", "°C", "FW UnitId 204"),
    (26924, "HK1 design point outdoor temp heating curve", "int16", "°C", "FW UnitId 204"),
    (26929, "HK1 design point flow temp heating curve", "int16", "°C", "FW UnitId 204"),
    (26934, "HK1 heating curve from design point", "uint16", "", "FW UnitId 204"),
    (26939, "HK1 heating limit outdoor temperature", "int16", "°C", "FW UnitId 204"),
    (26944, "HK1 generator boost flow setpoint", "int16", "K", "FW UnitId 204"),
    (26949, "HK1 flow minimum temperature", "int16", "°C", "FW UnitId 204"),
    (26954, "HK1 flow maximum temperature", "int16", "°C", "FW UnitId 204"),

    # === HK1 thresholds ===
    (28749, "HK1 fault duration flow disturbance", "uint16", "h", "FW UnitId 204"),
    (28754, "HK1 deviation flow disturbance", "uint16", "K", "FW UnitId 204"),

    # === HK1 advanced ===
    (30562, "HK1 flow setpoint constant demand", "int16", "°C", "FW UnitId 204"),
    (30811, "HK1 manual mode setpoint", "int16", "°C", "FW UnitId 204"),
    (30876, "HK1 control strategy", "uint16", "", "FW UnitId 204"),

    # === Known ghost registers, kept as confirmation ===
    (30813, "HK3 manual mode setpoint [ghost]", "int16", "°C", "throws Modbus error"),
    (30815, "HK5 manual mode setpoint [ghost]", "int16", "°C", "throws Modbus error"),
]


def classify_value(register, value):
    """Classify a read value as plausible or implausible."""
    addr, name, dtype, unit, comment = register

    if value is None:
        return "no_response"

    # Temperature sensors with °C: -300 or 32767 are common default/error values
    if unit == "°C":
        # Values are scaled *0.1 → raw -3000 = -300°C
        if value in (-3000, 32767, -32768, 0xFFFF, 0):
            # 0 may be plausible, but not for flow temperatures etc.
            if value == 0 and "setpoint" not in name.lower() and "minimum" not in name.lower():
                return "ok_but_zero"
            elif value != 0:
                return "implausible"
        return "ok"

    return "ok"


def format_value(register, value):
    """Format a value for display."""
    addr, name, dtype, unit, comment = register
    if value is None:
        return ""

    if unit == "°C":
        return f"{value / 10:.1f} °C"
    elif unit == "kWh":
        return f"{value} kWh"
    elif unit == "%":
        return f"{value} %"
    elif unit == "h":
        return f"{value} h"
    elif unit == "K":
        return f"{value} K"
    elif unit == "W":
        return f"{value} W"
    elif unit == "":
        return f"{value}"
    else:
        return f"{value} {unit}"


def scan_register(client, register, slave_id):
    """Read a single register and return status + value."""
    addr, name, dtype, unit, comment = register

    try:
        # All read as holding_register (input_type: holding in HA)
        result = client.read_holding_registers(address=addr, count=1, device_id=slave_id)

        if result.isError():
            return ("modbus_error", None, str(result))

        raw_value = result.registers[0]

        # Signed conversion when needed
        if dtype == "int16" and raw_value > 32767:
            value = raw_value - 65536
        else:
            value = raw_value

        return ("ok", value, "")

    except ConnectionException as e:
        return ("connection_error", None, str(e))
    except ModbusException as e:
        return ("modbus_exception", None, str(e))
    except Exception as e:
        return ("error", None, str(e))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", required=True, help="Hoval TTE-GW gateway IP address")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--slave", type=int, default=1, help="Modbus slave / unit ID (default: 1)")
    args = parser.parse_args()

    print(f"Hoval TTE-GW Modbus Scanner")
    print(f"=" * 60)
    print(f"Gateway: {args.host}:{args.port} (slave {args.slave})")
    print(f"Register count: {len(REGISTERS)}")
    print(f"Estimated duration: ~{len(REGISTERS) * (DELAY_BETWEEN_REQUESTS + 0.1):.0f} seconds")
    print(f"=" * 60)
    print()

    print(f"Connecting to {args.host}:{args.port}...")
    client = ModbusTcpClient(args.host, port=args.port, timeout=REQUEST_TIMEOUT)

    if not client.connect():
        print(f"ERROR: Could not connect.")
        print(f"Check that:")
        print(f"  - The Hoval gateway is powered on")
        print(f"  - The IP address {args.host} is correct")
        print(f"  - You are on the same network")
        return

    print(f"Connected.\n")

    results = []
    for i, register in enumerate(REGISTERS, 1):
        addr, name, dtype, unit, comment = register

        status, value, error = scan_register(client, register, args.slave)
        category = classify_value(register, value) if status == "ok" else status

        symbol = {
            "ok": "OK",
            "ok_but_zero": "?",
            "implausible": "!",
            "modbus_error": "X",
            "modbus_exception": "X",
            "connection_error": "DEAD",
            "no_response": "?",
            "error": "X",
        }.get(category, "?")

        formatted = format_value(register, value) if value is not None else ""

        print(f"[{i:3}/{len(REGISTERS)}] {symbol:<4} {addr:>6} {name:<50} {formatted}")

        results.append({
            "Address": addr,
            "Name": name,
            "Type": dtype,
            "Unit": unit,
            "Comment": comment,
            "Status": category,
            "Raw value": value if value is not None else "",
            "Formatted": formatted,
            "Error": error,
        })

        time.sleep(DELAY_BETWEEN_REQUESTS)

    client.close()

    df = pd.DataFrame(results)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"hoval_scan_result_{timestamp}.xlsx"
    df.to_excel(output_file, index=False)

    print()
    print(f"=" * 60)
    print(f"DONE")
    print(f"=" * 60)
    print(f"Results saved to: {output_file}")
    print()
    print(f"Status summary:")
    for status, count in df["Status"].value_counts().items():
        print(f"  {status:<25} {count}")


if __name__ == "__main__":
    main()
