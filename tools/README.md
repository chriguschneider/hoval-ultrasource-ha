# Register scanner

`scan_registers.py` reads Modbus registers of the Hoval gateway and prints the raw values. It never writes.

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

python scan_registers.py --host 192.168.1.50                         # the 60 registers of the package
python scan_registers.py --host 192.168.1.50 --range 1546-1560       # a range
python scan_registers.py --host 192.168.1.50 --list datapoints.xlsx  # Hoval's own list
```

For the last one download the [datapoint list from Hoval](https://cdn.hoval.com/toptronice-gateway-modbus-datapoints_hybris_original.xlsx). The default is the heat pump, `WEZ` with UnitId 1. For others use `--unit-name` and `--unit-id`. Keep the file out of the repository, it belongs to Hoval.

`--csv result.csv` saves the result.

**Before a scan** switch off the Modbus hub in Home Assistant, the gateway serves one client at a time.

| Status | Meaning |
|---|---|
| `ok` | The register answers. This does not prove that the function is installed. |
| `exception 2` | The register does not exist on this plant |
| `exception 6` | The gateway is busy. Raise `--delay`. |
| `no answer` | The connection was lost |
