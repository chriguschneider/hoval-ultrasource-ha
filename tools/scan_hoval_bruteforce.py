"""
Hoval TTE-GW Modbus Brute-Force Scanner

Scans the FULL 16-bit address space (0-65535) in blocks of 100 registers.
Modbus allows up to 125 registers per request; 100 keeps a safety margin.

Strategy:
1. Block scan with 100 registers per request
2. If block responds: all 100 values stored
3. If block fails: try 10-register sub-blocks (maybe only part is populated)
4. If 10-block fails: skip
5. Fully empty 10-block: skipped silently

Output: hoval_bruteforce_<timestamp>.xlsx with all responding registers.

IMPORTANT: Disable HA modbus integration before running.

Usage:
    python scan_hoval_bruteforce.py --host 192.168.1.50
"""

import argparse
import time
from datetime import datetime

import pandas as pd
from pymodbus.client import ModbusTcpClient

# Address range
START_ADDRESS = 0
END_ADDRESS = 65535

# Modbus allows max 125 - we use 100 for safety
BLOCK_SIZE = 100
SUB_BLOCK_SIZE = 10  # If 100-block fails, try with 10s

# Pause between requests
DELAY = 0.05

# Per-request timeout
TIMEOUT = 3


def read_block(client, address, count, slave_id):
    """Read a block. Returns list of values or None on error."""
    try:
        result = client.read_holding_registers(
            address=address, count=count, device_id=slave_id
        )
        if result.isError():
            return None
        return result.registers
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", required=True, help="Hoval TTE-GW gateway IP address")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--slave", type=int, default=1, help="Modbus slave / unit ID (default: 1)")
    args = parser.parse_args()

    print("Hoval TTE-GW Brute-Force Modbus Scanner")
    print("=" * 70)
    print(f"Gateway: {args.host}:{args.port} (slave {args.slave})")
    print(f"Address range: {START_ADDRESS} - {END_ADDRESS}")
    print(f"Block size: {BLOCK_SIZE} registers per request")
    total_blocks = (END_ADDRESS - START_ADDRESS + 1) // BLOCK_SIZE
    print(f"Number of main blocks: ~{total_blocks}")
    print(f"Estimated duration (best case): ~{total_blocks * (DELAY + 0.05):.0f} seconds")
    print("=" * 70)
    print()

    client = ModbusTcpClient(args.host, port=args.port, timeout=TIMEOUT)
    if not client.connect():
        print("ERROR: could not connect.")
        return
    print("Connected.\n")

    found = {}
    start_time = time.time()
    block_count = 0
    found_count = 0

    address = START_ADDRESS
    while address <= END_ADDRESS:
        block_count += 1

        count = min(BLOCK_SIZE, END_ADDRESS - address + 1)
        values = read_block(client, address, count, args.slave)

        if values is not None:
            for i, val in enumerate(values):
                found[address + i] = val
            found_count += len(values)
            elapsed = time.time() - start_time
            print(
                f"[{elapsed:6.1f}s] OK Block {address:>5}-{address+count-1:>5}  "
                f"+{len(values)} registers  (found: {found_count})"
            )
            address += count
        else:
            sub_address = address
            sub_end = min(address + count, END_ADDRESS + 1)
            sub_found = 0

            while sub_address < sub_end:
                sub_count = min(SUB_BLOCK_SIZE, sub_end - sub_address)
                sub_values = read_block(client, sub_address, sub_count, args.slave)
                if sub_values is not None:
                    for i, val in enumerate(sub_values):
                        found[sub_address + i] = val
                    found_count += len(sub_values)
                    sub_found += len(sub_values)
                sub_address += sub_count
                time.sleep(DELAY)

            elapsed = time.time() - start_time
            if sub_found > 0:
                print(
                    f"[{elapsed:6.1f}s] -- Block {address:>5}-{address+count-1:>5}  "
                    f"+{sub_found} registers (sub-block)  (found: {found_count})"
                )
            else:
                if block_count % 50 == 0:
                    print(
                        f"[{elapsed:6.1f}s] .. Block {address:>5}-{address+count-1:>5}  "
                        f"empty  (found: {found_count})"
                    )
            address += count

        time.sleep(DELAY)

    client.close()

    elapsed = time.time() - start_time
    print()
    print("=" * 70)
    print(f"DONE after {elapsed:.1f} seconds")
    print(f"Found registers: {len(found)} of {END_ADDRESS - START_ADDRESS + 1}")
    print("=" * 70)

    rows = []
    for addr in sorted(found.keys()):
        raw = found[addr]
        signed = raw - 65536 if raw > 32767 else raw
        as_temp = f"{signed / 10:.1f} °C" if -3000 <= signed <= 3000 else ""
        rows.append({
            "Address": addr,
            "Raw value (uint16)": raw,
            "Hex": f"0x{raw:04X}",
            "As signed int16": signed,
            "As temperature (*0.1)": as_temp,
        })

    df = pd.DataFrame(rows)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"hoval_bruteforce_{timestamp}.xlsx"
    df.to_excel(output_file, index=False)

    print(f"\nResults saved: {output_file}")


if __name__ == "__main__":
    main()
