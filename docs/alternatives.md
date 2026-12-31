# Other projects

State of 31 December 2026. None of them starts the Legionella run.

| Project | What it is | Licence |
|---|---|---|
| [gojux/hoval_unofficial](https://github.com/gojux/hoval_unofficial) | Home Assistant integration over the same gateway, set up in the UI. The most complete one, with thermostats, hot water, Smart Grid and a dashboard. It asks for gateway firmware 2.39, because of the room setpoints for cooling. It lacks the manual heat pump mode (1561) and the manual flow setpoint (1487), so the forced cooling described here is not possible with it. It cools with the constant setpoint instead (experimental). | MIT |
| [Taumi007/ha-hoval-modbus](https://github.com/Taumi007/ha-hoval-modbus) | Home Assistant integration over Modbus, beta | MIT |
| [Bene2103/ha-hoval-modbus](https://github.com/Bene2103/ha-hoval-modbus) | Home Assistant integration over Modbus | PolyForm Noncommercial |
| [newstedaut/HoxPi](https://github.com/newstedaut/HoxPi) | Raspberry Pi directly on the CAN bus, without the Hoval gateway | MIT |
| [trcyberoptic/hoval-connect-api](https://github.com/trcyberoptic/hoval-connect-api) | Access through Hoval's cloud | GPL-3.0 |
| [nliaudat/esp_canbus](https://github.com/nliaudat/esp_canbus) | ESP32 on the CAN bus | see project |

Discussion: [Home Assistant forum, Hoval gateway](https://community.home-assistant.io/t/hoval-belaria-integration-gateway/692870).

**Not both at once:** the gateway accepts one client, and a YAML hub keeps its own connection even if an integration uses the same device. Running both needs a Modbus proxy.

**When to use which:** for reading values and changing setpoints, use an integration. This repository shows how rooms, forced passive cooling and hot water were controlled together, with every register in plain sight.
