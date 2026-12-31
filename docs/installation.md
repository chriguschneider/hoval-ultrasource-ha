# Installation

Two steps that stand on their own: **read** the plant, then **control** it. Reading changes nothing on the heat pump.

Tested with Home Assistant 2026.12. The Hoval gateway (TTE-GW) must be in the network, with Modbus TCP on port 502 and a fixed address.

## 1. Read

1. In `secrets.yaml`:

   ```yaml
   hoval_gateway_host: "192.168.1.50"  # address of your gateway
   ```

2. In `configuration.yaml`, if not there yet:

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

3. Copy [`heating_modbus.yaml`](../homeassistant/packages/heating_modbus.yaml) to `<config>/packages/`.
4. Restart Home Assistant. A reload is not enough for a new Modbus hub.
5. Compare with the panel: outdoor temperature, tank temperature, mode. If a value is wrong or missing, compare the register in [registers](registers.md) with Hoval's list for your plant.

## 2. Control

Before you start:

- Your plant should match the [reference plant](plant.md): one heating circuit, passive cooling, a separate tank. For anything else read [control](control.md) first and adapt the registers.
- The hot water limit 05-057 on the panel must not be lower than the boost setpoint (60 °C). See [parameters](parameters.md).
- Note the present values of 1561, 1478, 1487, 1496, 1497, 1498 and 27510. The blueprint overwrites them.
- No other program may write to the same registers.

Then:

1. Copy the other files from [`packages/`](../homeassistant/packages/) to `<config>/packages/`. In `heating_demand.yaml` make one helper per valve.
2. Copy the folder [`blueprints/automation/hoval_ultrasource/`](../homeassistant/blueprints/automation/hoval_ultrasource/) to `<config>/blueprints/automation/`.
3. Per room you need a temperature sensor, a setpoint and a valve that Home Assistant can open. For cooling also a sensor on the return pipe and a dew point. See [`examples/room.yaml`](../homeassistant/examples/room.yaml).
4. Restart, then set the four season limits (14 / 22 / 26 °C, night 15 °C).
5. Create one automation per valve, and the supply automation last. From then on the heat pump is controlled. See [`examples/automations.yaml`](../homeassistant/examples/automations.yaml).
6. Watch the first days: `input_select.heating_supply_mode`, `sensor.heating_supply_status`, the tank temperature and the flow.

### Back to Hoval's own control

Switch the supply automation off and set the modes as they were. Usual: 1561 = 1, 1478 = 1, 1496 = 1, 27510 = 0, and the hot water setpoints on the panel. The valves must be open, or the floor stays cold.

## Optional

| File | For |
|---|---|
| [`heating_solar_surplus.yaml`](../homeassistant/optional/heating_solar_surplus.yaml) | Hot water with PV surplus. Three sensor names to replace. |
| [`heating_cop_check.yaml`](../homeassistant/optional/heating_cop_check.yaml) | COP from flow and temperatures. Needs electricity meters. |
| [`heating_auxiliary_heat.yaml`](../homeassistant/optional/heating_auxiliary_heat.yaml) | Registers for auxiliary heat. **Without effect on the reference plant.** |

## Problems

| Sign | Cause |
|---|---|
| All sensors unavailable | Address or port wrong, or another program holds the connection |
| Some sensors unavailable | The register does not exist on your plant. Remove it. |
| "Busy", exception 6 in the log | Too many requests. Raise `message_wait_milliseconds`. |
| Heat pump cools or heats, valve stays closed | The demand of the room does not match `sensor.heating_supply_status` |
| Hot water does not start | 05-057 below the boost setpoint, or 1561 is not 1 |
| Floor stays cold in Auto | 27510 is 3 instead of 0 |
