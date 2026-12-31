<img src="docs/images/icon.svg" alt="Hoval UltraSource icon: heat from the ground into the house" width="120" />

# Hoval UltraSource with Home Assistant

> **Not maintained.** This is a snapshot of 31 December 2026, correct for one house on that day. There will be no updates and no support. For a maintained Home Assistant integration see [gojux/hoval_unofficial](https://github.com/gojux/hoval_unofficial). Copy from here whatever helps you.

Read and control a **Hoval UltraSource T comfort** heat pump over Modbus: heating, passive cooling and hot water, room by room.

It documents one real house, with the configuration that runs there, the registers behind it and what turned out not to work. If you own the same machine, you can start from here instead of from Hoval's list with 31,000 rows.

## What you get

| | |
|---|---|
| **Reading** | 60 registers as sensors, status codes in plain text, counters, COP |
| **Season** | Winter, Shoulder, Summer, High Summer, from the weather forecast |
| **Mode** | Heating, cooling or hot water, decided from the demand of all rooms |
| **Rooms** | One valve per room, with condensation guard |
| **Hot water** | Charged on PV surplus, or shortly before it is needed |
| **Self-repair** | A register that was changed or lost is written again |

Only Home Assistant's own `modbus` integration is needed. No HACS.

## Start

**Read only, no risk:** copy [`heating_modbus.yaml`](homeassistant/packages/heating_modbus.yaml), enter the gateway address, restart. See [installation](docs/installation.md).

**Control:** the same page, step 2. Read [how the control works](docs/control.md) first.

## Documentation

| Page | Content |
|---|---|
| [Plant](docs/plant.md) | The reference plant, its settings, measured numbers |
| [Installation](docs/installation.md) | Step by step |
| [Control](docs/control.md) | Seasons, modes, what is written when |
| [Registers](docs/registers.md) | Addresses, scaling, codes, unused ones |
| [Parameters](docs/parameters.md) | Settings on the controller panel |
| [Findings](docs/findings.md) | What works, what does not, traps |
| [Open points](docs/open-points.md) | Legionella run, Smart Grid |
| [Other projects](docs/alternatives.md) | Integrations and CAN bus solutions |
| [Scanner](tools/README.md) | Read registers of your own plant |

## Not solved

The **weekly Legionella run** with the electric element cannot be started or moved from Home Assistant. The controller does it by its own clock. See [open points](docs/open-points.md#weekly-legionella-run).

## State

- Hardware: one plant, see [plant](docs/plant.md). Other Hoval models share many registers, but nothing was checked there.
- The house runs the same control with its own names. Changed for this repository: battery and PV inputs can stay empty, unset season limits fall back to 14 / 22 / 26 °C, the start gate counts rooms by area, the error sensor uses registers 1573 and 1534, and the PV surplus sensor is a simpler example. These changes were tested with Home Assistant 2026.12 against a simulated gateway, not on the heat pump.
- Hoval's list: V2-11-12.

## Risk

This writes to a heating system. Wrong values can leave a house cold, or let water condense on a floor. You use it at your own risk. Not a Hoval product, and Hoval gives no support for it.

## Licence

[CC0 1.0](LICENSE), public domain. Hoval's lists are linked, not included.
