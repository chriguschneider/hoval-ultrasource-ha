# Hardware requirements

This integration was developed against a specific Hoval installation. The
closer your hardware matches, the less you'll need to adapt.

## Reference installation

| Component | Specification |
|-----------|---------------|
| Heat pump | Hoval UltraSource T comfort (brine/water, modulating) |
| Controller | WFA-200 |
| Heat source | Geothermal probe (brine circuit) |
| Buffer tank | Yes (WPF sensor) |
| DHW tank | External, with optional ELH-WW resistive booster (heating element) |
| Heating circuits | 1 (HK1) — underfloor heating, with passive cooling |
| Cooling | Passive only ("CleverCool" brine-side bypass valve, UKP). **No active cooling.** |
| Room control | Via HA actuators (not Hoval-internal room sensors) |
| Gateway | Hoval TTE-GW LAN, Modbus TCP |

## Network requirements

- TTE-GW gateway reachable on the same network as your Home Assistant instance
- Modbus TCP port (default 502) open from HA to the gateway
- A static IP for the gateway is strongly recommended

## What works without modification

- Single heating circuit setup (HK1)
- Buffer tank with top/bottom sensors
- DHW with or without ELH-WW booster (booster automation defaults to off)
- Energy / runtime / cycle metering
- Passive cooling

## What requires adaptation

| Different setup | What to adapt |
|-----------------|---------------|
| Multiple heating circuits (HK2, HK3) | Add additional sensor blocks; copy HK1 pattern with shifted addresses |
| Active cooling (UKA reversing valve) | Enable register 19870 (currently disabled) |
| Cascade installation | Use the WEZ1 scanner against UnitIds 2–8; no template available |
| No buffer tank | Remove buffer tank sensor block (~lines 2560+ in YAML) |
| No DHW booster | Already default-off; safe to keep as-is |
| Air/water heat pump | Brine source temperatures (registers 27491/27492) become irrelevant |
| Other Hoval models (Belaria, Thermalia) | Many shared registers, but verify with the scanner |

## Known limitations of the reference setup

- **Pressure sensor absent** — register 1538 reads permanently 0 bar; harmless
- **No active cooling** — register 19870 disabled by design
- **Lifetime efficiency sensor** is calculated, not Hoval-internal
- **Floor screed protection limit** hardcoded at 38 °C max flow temperature
