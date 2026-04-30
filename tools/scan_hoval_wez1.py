"""
Hoval TTE-GW Scanner - WEZ UnitId 1 (heat pump module)

Scans all 368 datapoints of the WEZ module (UnitId 1) one by one and slowly.
This is the main module of a Hoval system - heat generator, heating circuits,
hot water, general.

Strategy (lesson learned from the brute-force attempt):
- ONE request per second - no pipelining, no transaction-id conflicts
- Fresh connection per request (reliable, slow, but safe)
- Connection is cleanly closed after each read
- On connection error: short wait and retry
- Address list from data/wez_unitid_1_registers.json (extracted from Hoval Excel)

Estimated runtime: ~10 minutes (368 requests × 1.5 s)

IMPORTANT: Disable HA modbus integration before running.

Usage:
    python scan_hoval_wez1.py --host 192.168.1.50
"""

import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
from pymodbus.client import ModbusTcpClient

# Pause between requests - intentionally slow, the Hoval doesn't like haste
DELAY_BETWEEN_REQUESTS = 1.0

# Per-request timeout
TIMEOUT = 5

# Default datapoints file (relative to script directory)
DEFAULT_REGISTER_FILE = Path(__file__).parent / "data" / "wez_unitid_1_registers.json"


def read_one_register(host, port, slave_id, address):
    """
    Read a single register with a fresh connection.
    Returns (status, value, error_text).

    status: 'ok', 'modbus_error', 'connection_error', 'exception'
    """
    client = None
    try:
        client = ModbusTcpClient(host, port=port, timeout=TIMEOUT)
        if not client.connect():
            return ("connection_error", None, "Could not connect")

        result = client.read_holding_registers(
            address=address, count=1, device_id=slave_id
        )

        if result.isError():
            return ("modbus_error", None, str(result))

        return ("ok", result.registers[0], "")

    except Exception as e:
        return ("exception", None, f"{type(e).__name__}: {e}")
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass


def interpret_value(raw, type_name, decimal):
    """
    Interpret a raw uint16 value based on TypeName from Hoval documentation.
    Returns (signed_value, formatted_string).
    """
    if raw is None:
        return (None, "")

    if type_name in ("S16", "S8"):
        if raw > 32767:
            value = raw - 65536
        else:
            value = raw
    else:
        value = raw

    if decimal == 1:
        scaled = value / 10
        return (value, f"{scaled:.1f}")
    elif decimal == 2:
        scaled = value / 100
        return (value, f"{scaled:.2f}")
    else:
        return (value, str(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", required=True, help="Hoval TTE-GW gateway IP address")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--slave", type=int, default=1, help="Modbus slave / unit ID (default: 1)")
    parser.add_argument("--datapoints", type=Path, default=DEFAULT_REGISTER_FILE,
                        help=f"Path to register JSON (default: {DEFAULT_REGISTER_FILE})")
    args = parser.parse_args()

    print("Hoval TTE-GW Scanner - WEZ UnitId 1 (heat pump)")
    print("=" * 70)
    print(f"Gateway: {args.host}:{args.port} (slave {args.slave})")

    try:
        with open(args.datapoints, "r", encoding="utf-8") as f:
            registers = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: file {args.datapoints} not found.")
        return

    total = len(registers)
    estimated_min = (total * (DELAY_BETWEEN_REQUESTS + 0.3)) / 60
    print(f"Register count: {total}")
    print(f"Estimated duration: ~{estimated_min:.0f} minutes")
    print("=" * 70)
    print()

    print("Connection test...")
    test_status, _, test_err = read_one_register(args.host, args.port, args.slave, 1477)
    if test_status != "ok":
        print(f"ERROR: connection test failed: {test_err}")
        print(f"Check that HA modbus is disabled and the gateway is reachable.")
        return
    print("Connection works.\n")

    results = []
    start_time = time.time()

    for i, reg in enumerate(registers, 1):
        addr = reg["address"]
        name = reg["name"]
        type_name = reg["type"]
        unit = reg["unit"]
        decimal = reg["decimal"]

        status, raw, error = read_one_register(args.host, args.port, args.slave, addr)
        signed, formatted = interpret_value(raw, type_name, decimal)

        symbol = {
            "ok": "OK",
            "modbus_error": "X",
            "connection_error": "DEAD",
            "exception": "!",
        }.get(status, "?")

        elapsed = time.time() - start_time
        eta_min = ((total - i) * (DELAY_BETWEEN_REQUESTS + 0.3)) / 60
        if status == "ok" or i % 10 == 0:
            print(
                f"[{i:>3}/{total}] [{elapsed/60:>5.1f}m] "
                f"{symbol:<4} {addr:>5} {name[:50]:<50} "
                f"{formatted + ' ' + unit if formatted else '':<15} "
                f"ETA: {eta_min:.0f}m"
            )

        results.append({
            "Address": addr,
            "Name": name,
            "Status": status,
            "Raw value (uint16)": raw if raw is not None else "",
            "Value (signed)": signed if signed is not None else "",
            "Formatted": formatted,
            "Unit": unit,
            "Type": type_name,
            "Decimal": decimal,
            "FunctionGroup": reg["group"],
            "Function": reg["function"],
            "Writable": reg["writable"],
            "Error": error,
        })

        if i % 50 == 0:
            df_partial = pd.DataFrame(results)
            df_partial.to_excel("hoval_wez1_partial.xlsx", index=False)

        time.sleep(DELAY_BETWEEN_REQUESTS)

    df = pd.DataFrame(results)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"hoval_wez1_{timestamp}.xlsx"
    df.to_excel(output_file, index=False)

    elapsed = time.time() - start_time
    print()
    print("=" * 70)
    print(f"DONE after {elapsed/60:.1f} minutes")
    print("=" * 70)
    print(f"Status summary:")
    for status, count in df["Status"].value_counts().items():
        print(f"  {status:<20} {count}")
    print()
    print(f"Results: {output_file}")


if __name__ == "__main__":
    main()
