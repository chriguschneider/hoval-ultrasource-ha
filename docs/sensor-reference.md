# Sensor reference

Each sensor in `homeassistant/packages/heating_modbus.yaml` carries a detailed
header comment with WHAT / ADDRESS / VALUES / EXAMPLE / USAGE / VALIDATION
sections. Open the YAML file for the authoritative per-sensor information.

This page gives a grouped overview so you can locate sensors quickly.

## Modbus sensors (49)

All read from holding registers on slave / unit ID 1.

### Outdoor (1)

| Address | Sensor | Unit |
|---------|--------|------|
| 1477 | Outdoor temperature (AF1) | °C |

### Hot water — DHW (8)

| Address | Sensor | Unit |
|---------|--------|------|
| 1500 | Hot water temperature top (SF) | °C |
| 27483 | Hot water temperature bottom (SF2) | °C |
| 1499 | Hot water setpoint | °C |
| 1504 | Hot water status (raw) | enum |
| 1496 | Hot water operating mode (raw) | enum |
| 1497 | Hot water normal temperature | °C |
| 1498 | Hot water eco temperature | °C |
| (template) | Hot water status / mode (text) | — |

### Heat pump — main loop (12)

| Address | Sensor | Unit |
|---------|--------|------|
| 1525 | Supply temperature | °C |
| 1526 | Return temperature | °C |
| 1532 | Power percent | % |
| 1535 | Power absolute | kW |
| 1538 | Water pressure | bar |
| 1539 | Status (raw) | enum |
| 1531 | Operating mode (raw) | enum |
| 1562 | Manual setpoint | °C |
| 18724 | Setpoint temperature | °C |
| 18725 | Actual temperature | °C |
| 18726 | Modulation | % |
| 1527 | Cooling switchover threshold | °C |

### Heat pump — power & efficiency (3)

| Address | Sensor | Unit |
|---------|--------|------|
| 25611 | Current electrical power | W |
| 25612 | Current thermal power | W |
| 27490 | Coefficient of performance (COP) | — |

### Booster — ELH-WW heating element (7)

| Address | Sensor | Unit |
|---------|--------|------|
| 18743 | Operating mode (raw) | enum |
| 23740 | Manual power | kW |
| 19483 | Manual setpoint | °C |
| 19484 | Temperature offset | K |
| 18745 | Status (raw) | enum |
| 19485 | Temperature | °C |
| 19486 | Power demand | kW |
| 18746 | Current power | kW |

### Geothermal probe — brine source (2)

| Address | Sensor | Unit |
|---------|--------|------|
| 27491 | Source temperature | °C |
| 27492 | Return temperature | °C |

### Buffer tank (1)

| Address | Sensor | Unit |
|---------|--------|------|
| 27493 | Buffer temperature | °C |

### UFH heating circuit (HK1) (5)

| Address | Sensor | Unit |
|---------|--------|------|
| 1478 | Operating mode (raw) | enum |
| 1501 | Status (raw) | enum |
| 1513 | Supply temperature | °C |
| 19562 | Supply heating setpoint | °C |
| 19482 | Supply cooling setpoint | °C |

### Lifetime counters (3)

| Address | Sensor | Unit |
|---------|--------|------|
| 1507/1508 | Operating hours (32-bit) | h |
| 18727/18728 | Operating hours high load (32-bit) | h |
| 1518/1519 | Switching cycles (32-bit) | — |

### Energy meters (3)

| Address | Sensor | Unit |
|---------|--------|------|
| 25613/25614 | Electrical energy total (32-bit) | kWh |
| 27484/27485 | Thermal energy heating total (32-bit) | kWh |
| 27488/27489 | Thermal energy DHW total (32-bit) | kWh |

### Runtime (2)

| Address | Sensor | Unit |
|---------|--------|------|
| 31711/31712 | Heating runtime (32-bit) | h |
| 31715/31716 | DHW runtime (32-bit) | h |

### System manager (3)

| Address | Sensor | Unit |
|---------|--------|------|
| 18763 | System cooling setpoint | °C |
| 18764 | System heating power demand | % |
| 18766 | System cooling power demand | % |
| 19871 | System cooling valve UHKA (raw) | enum |

### Diagnostics (2)

| Address | Sensor | Unit |
|---------|--------|------|
| 1572 | Active error code | — |
| 1573 | Active error type | — |

## Template sensors (15)

Plain-text mappings of the raw enum sensors plus calculated values:

- Hot water status (text)
- Hot water operating mode (text)
- Heat pump status (text)
- Heat pump operating mode (text)
- Heat pump delta T
- Booster operating mode (text)
- Booster status (text)
- UFH operating mode (text)
- UFH status (text)
- System cooling valve UHKA (text)
- Active error (text)
- Lifetime SCOP
- Plus several derived values

## Binary sensors (6)

Derived boolean states like "heating active", "DHW charging", etc. — see the
YAML for the exact set.

## Input helpers (10)

- 4 × `input_select` — mode dropdowns (DHW mode, heat pump mode, UFH mode,
  booster mode)
- 6 × `input_number` — setpoint sliders (DHW normal, DHW eco, manual setpoint,
  booster setpoint, booster offset, …)

## Automations (10)

Write user changes from the input helpers back to Hoval via
`modbus.write_register`. One automation per writable parameter.
