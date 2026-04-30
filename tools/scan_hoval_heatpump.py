"""
Hoval TTE-GW Scanner - Heat Pump (WEZ UnitId 1, filtered)

Scans all WEZ UnitId 1 datapoints relevant to a single brine/water heat pump
with one heating circuit.

Source: TTE-GW-Modbus-datapoints CSV (V2-11-009 D)

Filter:
- UnitName=WEZ and UnitId=1
- Only the following FunctionGroup|Function combinations:
    Allgemein|Allgemein         - outdoor temperature, general settings
    Automat|FA Allgemein        - automation status, operating messages
    Heizkreis|Heizkreis 1       - HK1 (single configured circuit)
    Warmwasser|Warmwasser 1     - DHW (CSV has 2 spelling variants - both kept)
    Wärmeerz.|Wärmeerz.         - heat generator / heat pump
    Wärmeerz.|Zusatzwärme.      - aux heater / ELH heating element
    Wärmemanager|Wärmemanager   - heat manager

Ignored:
- Heizkreis 2/3 (not configured)
- Cascade modules 1-8 (single unit, no cascade)

Scan strategy (same as scan_hoval_wez1.py):
- One request per second
- Fresh connection per request
- Cleanly close after each read

Output: hoval_heatpump_<timestamp>.xlsx with all metadata + official
Hoval text mappings (Text 0..31) for LIST/U8 types.

IMPORTANT: Disable HA modbus integration before running.

Estimated runtime: ~4 minutes (190 requests × 1.3 s)

Usage:
    python scan_hoval_heatpump.py --host 192.168.1.50
"""

import argparse
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
from pymodbus.client import ModbusTcpClient

DELAY_BETWEEN_REQUESTS = 1.0
TIMEOUT = 5

DEFAULT_CSV_FILE = Path(__file__).parent / "data" / "TTE-GW-Modbus-datapoints.xlsx - Modbus datapoints V2-11-009 D.csv"

# Filter: relevant FunctionGroup|Function combinations
RELEVANT_FUNCTIONS = {
    ("Allgemein", "Allgemein"),
    ("Automat", "FA Allgemein"),
    ("Heizkreis", "Heizkreis 1"),
    ("Warmwasser", "Warmwasser 1"),
    ("Warmwasser ", "Warmwasser 1"),  # CSV variant with trailing space
    ("Wärmeerz.", "Wärmeerz."),
    ("Wärmeerz.", "Zusatzwärme."),
    ("Wärmemanager", "Wärmemanager"),
}


def load_datapoints(csv_path):
    """Load CSV and filter to WEZ UnitId 1 + relevant functions."""
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)

    df = df[(df["UnitName"] == "WEZ") & (df["UnitId"] == "1")].copy()

    df["_key"] = list(zip(df["FunctionGroup name"], df["Function name"]))
    df = df[df["_key"].isin(RELEVANT_FUNCTIONS)].copy()
    df = df.drop(columns=["_key"])

    df["ModbusId"] = df["ModbusId"].astype(int)
    df = df.sort_values("ModbusId").reset_index(drop=True)

    return df.to_dict("records")


def read_one_register(host, port, slave_id, address):
    """Read a register with a fresh connection."""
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


def interpret_value(raw, type_name, decimal_str):
    """Interpret raw uint16 value based on TypeName and Decimal."""
    if raw is None:
        return (None, "")

    try:
        decimal = int(decimal_str) if decimal_str else 0
    except (ValueError, TypeError):
        decimal = 0

    if type_name in ("S16", "S8"):
        value = raw - 65536 if raw > 32767 else raw
    else:
        value = raw

    if decimal == 1:
        return (value, f"{value/10:.1f}")
    elif decimal == 2:
        return (value, f"{value/100:.2f}")
    else:
        return (value, str(value))


def get_list_mapping(record):
    """Extract Text 0..31 as dict (only non-empty entries)."""
    mapping = {}
    for i in range(32):
        text = record.get(f"Text {i}", "")
        if text and text.strip():
            mapping[i] = text.strip()
    return mapping


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", required=True, help="Hoval TTE-GW gateway IP address")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--slave", type=int, default=1, help="Modbus slave / unit ID (default: 1)")
    parser.add_argument("--datapoints", type=Path, default=DEFAULT_CSV_FILE,
                        help=f"Path to Hoval CSV (default: {DEFAULT_CSV_FILE})")
    args = parser.parse_args()

    print("Hoval TTE-GW Scanner - Heat Pump (filtered)")
    print("=" * 70)
    print(f"Gateway: {args.host}:{args.port} (slave {args.slave})")

    if not args.datapoints.exists():
        print(f"ERROR: CSV not found: {args.datapoints}")
        return

    records = load_datapoints(args.datapoints)
    total = len(records)
    estimated_min = (total * (DELAY_BETWEEN_REQUESTS + 0.3)) / 60
    print(f"Register count (filtered): {total}")
    print(f"Estimated duration: ~{estimated_min:.0f} minutes")
    print("=" * 70)
    print()

    print("Connection test (outdoor temperature 1477)...")
    test_status, _, test_err = read_one_register(args.host, args.port, args.slave, 1477)
    if test_status != "ok":
        print(f"ERROR: connection test failed: {test_err}")
        print("Check that HA modbus is disabled and the gateway is reachable.")
        return
    print("OK - connection works.\n")

    results = []
    start_time = time.time()

    for i, rec in enumerate(records, 1):
        addr = int(rec["ModbusId"])
        name = rec["DatapointName"]
        type_name = rec["TypeName"]
        decimal = rec["Decimal"]
        unit = rec["unit"]
        group = rec["FunctionGroup name"]
        function = rec["Function name"]
        writable = rec["Writable"]
        commentary = rec["Commentary"]

        status, raw, error = read_one_register(args.host, args.port, args.slave, addr)
        signed, formatted = interpret_value(raw, type_name, decimal)

        list_mapping = get_list_mapping(rec)
        text_value = ""
        if list_mapping and signed is not None and signed in list_mapping:
            text_value = list_mapping[signed]

        symbol = {
            "ok": "OK",
            "modbus_error": "ER",
            "connection_error": "!!",
            "exception": "EX",
        }.get(status, "??")

        elapsed = time.time() - start_time
        eta_min = ((total - i) * (DELAY_BETWEEN_REQUESTS + 0.3)) / 60

        if status == "ok" or i % 10 == 0:
            display = formatted
            if text_value:
                display = f"{formatted} ({text_value})"
            if unit and display:
                display = f"{display} {unit}"
            print(
                f"[{i:>3}/{total}] [{elapsed/60:>5.1f}m] "
                f"{symbol} {addr:>5} {name[:48]:<48} "
                f"{display[:30]:<30} "
                f"ETA: {eta_min:.0f}m"
            )

        results.append({
            "Address": addr,
            "Name": name,
            "Status": status,
            "Raw value": raw if raw is not None else "",
            "Value (signed)": signed if signed is not None else "",
            "Formatted": formatted,
            "Text value": text_value,
            "Unit": unit,
            "Type": type_name,
            "Decimal": decimal,
            "FunctionGroup": group,
            "Function": function,
            "Writable": writable,
            "Commentary": commentary,
            "Text mapping": "; ".join(
                f"{k}={v}" for k, v in list_mapping.items()
            ) if list_mapping else "",
            "Error": error,
        })

        if i % 50 == 0:
            df_partial = pd.DataFrame(results)
            df_partial.to_excel("hoval_heatpump_partial.xlsx", index=False)

        time.sleep(DELAY_BETWEEN_REQUESTS)

    df = pd.DataFrame(results)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"hoval_heatpump_{timestamp}.xlsx"
    df.to_excel(output_file, index=False)

    elapsed = time.time() - start_time
    print()
    print("=" * 70)
    print(f"DONE after {elapsed/60:.1f} minutes")
    print("=" * 70)
    print("Status summary:")
    for status, count in df["Status"].value_counts().items():
        print(f"  {status:<20} {count}")
    print()
    print(f"Results: {output_file}")


if __name__ == "__main__":
    main()
