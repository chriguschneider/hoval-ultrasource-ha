#!/usr/bin/env python3
"""Read Modbus registers of a Hoval TopTronic E gateway. Never writes.

Three ways to say what to read:

    scan_registers.py --host 192.0.2.10                       # registers of the HA package
    scan_registers.py --host 192.0.2.10 --range 1477-1573     # a range
    scan_registers.py --host 192.0.2.10 --list datapoints.xlsx  # Hoval's own list

The gateway serves one client at a time. Stop the Modbus hub in Home Assistant
(or Home Assistant itself) while this runs.
"""

import argparse
import csv
import re
import sys
import time
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent / "homeassistant/packages/heating_modbus.yaml"


def from_package(path):
    """Addresses and names of the sensors in the Home Assistant package."""
    points = []
    for block in re.split(r"\n\s+- name: ", path.read_text(encoding="utf-8"))[1:]:
        address = re.search(r"^\s+address: (\d+)", block, re.M)
        if not address:
            continue
        name = block.splitlines()[0].strip().strip("\"'")
        dtype = re.search(r"^\s+data_type: (\w+)", block, re.M)
        points.append((int(address[1]), name, dtype[1] if dtype else "int16"))
    return points


def from_range(text):
    first, _, last = text.partition("-")
    first, last = int(first), int(last or first)
    if not 0 <= first <= last <= 65535:
        raise ValueError(f"not a register range: {text}")
    return [(address, "", "uint16") for address in range(first, last + 1)]


def from_hoval_list(path, sheet, unit_name, unit_id):
    """Rows of Hoval's datapoint list that belong to one device."""
    import openpyxl

    types = {"U8": "uint16", "S8": "int16", "U16": "uint16", "S16": "int16",
             "U32": "uint32", "S32": "int32", "LIST": "uint16"}
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    if sheet not in book.sheetnames:
        raise ValueError(f"no sheet '{sheet}', the file has: {', '.join(book.sheetnames)}")
    head, points = None, {}
    for row in book[sheet].iter_rows(values_only=True):
        cells = [str(c).strip() if c is not None else "" for c in row]
        if head is None:
            if "UnitName" in cells and "UnitId" in cells:
                head = {name.lower(): i for i, name in enumerate(cells)}
            continue
        if cells[head["unitname"]] != unit_name or cells[head["unitid"]] != str(unit_id):
            continue
        address = int(float(cells[head["register address"]]))
        dtype = types.get(cells[head["typename"]].upper(), "uint16")
        points[address] = (address, cells[head["datapointname"]], dtype)
    if head is None:
        raise ValueError(f"no header row with UnitName and UnitId in sheet '{sheet}'")
    return sorted(points.values())


def decode(registers, dtype):
    value = 0
    for register in registers:
        value = value << 16 | register
    bits = 16 * len(registers)
    if dtype.startswith("int") and value >= 1 << (bits - 1):
        value -= 1 << bits
    return value


def read(client, address, count, slave):
    """Return (status, registers). An exception from the gateway is a result."""
    from pymodbus.exceptions import ModbusException

    try:
        answer = client.read_holding_registers(address=address, count=count, device_id=slave)
    except ModbusException as error:
        client.close()
        return f"no answer: {error}", None
    if answer.isError():
        code = getattr(answer, "exception_code", None)
        return (f"exception {code}" if code is not None else "error"), None
    return "ok", answer.registers


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", required=True, help="address of the gateway")
    parser.add_argument("--port", type=int, default=502)
    parser.add_argument("--slave", type=int, default=1, help="Modbus unit id (default 1)")
    parser.add_argument("--delay", type=float, default=0.3, help="pause between reads, s")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--range", dest="span", help="first-last, for example 1477-1573")
    source.add_argument("--list", type=Path, help="Hoval's datapoint list (.xlsx)")
    parser.add_argument("--sheet", default="English", help="sheet of the list")
    parser.add_argument("--unit-name", default="WEZ", help="device in the list")
    parser.add_argument("--unit-id", type=int, default=1, help="device number in the list")
    parser.add_argument("--csv", type=Path, help="also write the result to this file")
    args = parser.parse_args()

    try:
        if args.span:
            points = from_range(args.span)
        elif args.list:
            points = from_hoval_list(args.list, args.sheet, args.unit_name, args.unit_id)
        else:
            points = from_package(PACKAGE)
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Cannot build the register list: {error}")
    if not points:
        sys.exit("No registers to read.")

    from pymodbus.client import ModbusTcpClient

    client = ModbusTcpClient(args.host, port=args.port, timeout=5, retries=1)
    if not client.connect():
        sys.exit(f"No connection to {args.host}:{args.port}")

    rows, answered = [], 0
    try:
        for address, name, dtype in points:
            count = 2 if dtype.endswith("32") else 1
            status, registers = read(client, address, count, args.slave)
            value = decode(registers, dtype) if registers else ""
            answered += status == "ok"
            rows.append((address, name, dtype, status, value))
            print(f"{address:>6}  {value!s:>12}  {status:<14}  {name}", flush=True)
            time.sleep(args.delay)
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        client.close()

    print(f"\n{answered} of {len(rows)} registers answered. Values are raw, without scaling.")
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("address", "name", "type", "status", "raw value"))
            writer.writerows(rows)
        print(f"Written to {args.csv}")


if __name__ == "__main__":
    main()
