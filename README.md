<img src="https://raw.githubusercontent.com/chriguschneider/hoval-ultrasource-ha/master/docs/images/icon.svg" alt="Hoval UltraSource icon: heat from the ground into the house" width="120" />

# Hoval UltraSource — Home Assistant integration

A drop-in [Home Assistant](https://www.home-assistant.io/) Modbus configuration
for the **Hoval UltraSource T comfort** brine/water heat pump, plus the Python
scanner tools that were used to discover and validate the Modbus registers.

This repository targets people who already own this exact hardware and want to
skip the Modbus reverse-engineering step.

## What's in here

```
homeassistant/packages/heating_modbus.yaml   # The actual HA package
tools/                                       # Python Modbus scanner tools
docs/                                        # Setup & reference docs
```

The HA package provides:

- **49 Modbus sensors** — outdoor / hot water / heating circuit / heat pump /
  buffer / brine source / energy / runtime / diagnostics
- **15 template sensors** — plain-text status mappings + calculated values
  (delta T, COP, SCOP, ...)
- **6 binary sensors** — derived states (heating active, DHW charging, ...)
- **10 input helpers** — 4 mode dropdowns + 6 setpoint sliders
- **10 automations** — write user changes back to the heat pump via Modbus

Self-contained: the only HA dependency is the built-in `modbus:` integration.
No HACS, no custom components.

## Hardware requirements

See [docs/hardware.md](docs/hardware.md). Short version:

- Hoval UltraSource T comfort (brine/water heat pump)
- WFA-200 controller
- TTE-GW LAN gateway (Modbus TCP)
- 1 heating circuit (HK1) — underfloor heating with passive cooling
- Buffer tank (WPF sensor)
- External DHW tank with optional ELH-WW booster
- Geothermal (brine) source
- Passive cooling only (no active cooling valve)

## Installation

See [docs/installation.md](docs/installation.md) for the full step-by-step.

Quick path:

1. Add `hoval_gateway_host: "192.168.x.x"` to your `secrets.yaml`
2. Copy `homeassistant/packages/heating_modbus.yaml` into your HA `packages/`
   directory
3. Make sure `homeassistant: packages: !include_dir_named packages` is in your
   `configuration.yaml`
4. `ha core restart`

## Modbus scanner tools

The `tools/` directory contains four Python scanners that were used to map the
Modbus address space of the Hoval gateway. Useful if your installation differs
from the reference and you need to find your own register addresses. See
[tools/README.md](tools/README.md).

## Sensor reference

See [docs/sensor-reference.md](docs/sensor-reference.md) for the full list of
all 49 Modbus sensors with addresses, units, and read/write status.

## Tested with

- Home Assistant Core 2026.4.x
- Hoval Modbus datapoints CSV V2-11-009 D
- Last verified: 2026-04-29

## License

The code in this repository is dedicated to the **public domain** under
[CC0 1.0 Universal](LICENSE). Use it however you like; attribution is
appreciated but not required.

The Hoval Modbus datapoints CSV under `tools/data/` is **not** covered by CC0 —
it remains the work of Hoval Aktiengesellschaft and is included here for
reference only. If you intend to redistribute it, check with Hoval first.

## Contributing

Issues and pull requests welcome — especially:

- Verifications on installations with different module configurations
- Additional templates / automations
- Translations of the German Hoval terminology in code comments

This is a hobby project; response times will vary.
