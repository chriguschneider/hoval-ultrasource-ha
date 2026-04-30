# Hoval TTE-GW Modbus Scanners

Python tools to systematically read Modbus registers from a Hoval TTE-GW
gateway, identify which registers exist on your installation, and classify
their values.

> **Status:** Helper tooling, not part of the Home Assistant config. Run
> ad-hoc and locally. Output (Excel) is the data source for the addresses
> used in `homeassistant/packages/heating_modbus.yaml`.

## Reference installation

The address lists in these scripts target this configuration:

- Hoval UltraSource T comfort heat pump (UHKA) with buffer tank
- 1 heating circuit (HK1)
- 1 hot water tank (Warmwasser 1)

For a different setup (multiple heating circuits, cascade, etc.) you may need
to extend the register lists. The brute-force scanner can help discover
unknown addresses.

## Requirements

- Python 3.11 or newer
- Network access to a Hoval TTE-GW gateway (default Modbus TCP port 502)

## Installation

```bash
cd tools/
pip install -r requirements.txt
```

A virtual environment is recommended:

```bash
python -m venv .venv
. .venv/bin/activate           # Linux / macOS
.venv\Scripts\Activate.ps1     # Windows PowerShell
pip install -r requirements.txt
```

## Scripts

| Script | Purpose | Runtime |
|--------|---------|---------|
| `scan_hoval.py`            | Curated scan of ~60 hand-picked registers | ~30 s |
| `scan_hoval_wez1.py`       | Exhaustive scan of all 368 WEZ UnitId 1 datapoints | ~10 min |
| `scan_hoval_heatpump.py`   | Filtered scan: only registers relevant for single-circuit HP setup | ~4 min |
| `scan_hoval_bruteforce.py` | Full 16-bit address-space sweep | ~30 min |

## Usage

All scripts take the gateway IP as a required argument:

```bash
python scan_hoval.py --host 192.168.1.50
python scan_hoval_wez1.py --host 192.168.1.50
python scan_hoval_heatpump.py --host 192.168.1.50
python scan_hoval_bruteforce.py --host 192.168.1.50
```

Optional flags:

- `--port 502`   — Modbus TCP port (default: 502)
- `--slave 1`    — Modbus slave / unit ID (default: 1, Hoval standard)
- `--datapoints PATH` — alternative path to the Hoval CSV / register JSON
  (only `scan_hoval_wez1.py` and `scan_hoval_heatpump.py`)

> **Important:** Disable the HA Modbus integration before running the longer
> scans (`scan_hoval_wez1.py`, `scan_hoval_heatpump.py`,
> `scan_hoval_bruteforce.py`) — they hold many short connections and would
> otherwise compete with HA for gateway time.

## Status meanings

| Status | Meaning |
|--------|---------|
| `ok` | Register responds with a plausible value |
| `ok_but_zero` | Register responds, but with 0 — could be unused |
| `implausible` | Register responds, but with a default/error sentinel (e.g. -300°C, 32767) |
| `modbus_error` / `modbus_exception` | Gateway returns an error — register does not exist |
| `connection_error` | Lost connection to gateway |

## Data files

`data/` contains:

- `TTE-GW-Modbus-datapoints.xlsx - Modbus datapoints V2-11-009 D.csv` — the
  official Hoval datapoints reference. **Property of Hoval AG.** Included as
  a reference; not covered by the repository license.
- `wez_unitid_1_registers.json` — auto-generated subset (368 WEZ UnitId 1
  datapoints) extracted from the CSV.

## Safety

- Scripts only **read**; nothing is written to the heat pump controller
- Can be aborted with `Ctrl + C` at any time
- During a scan, HA Modbus sensors may briefly lag (uncritical)
