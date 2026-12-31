# How the control works

Two layers. Every room says what it wants. One place decides what the heat pump does.

```mermaid
flowchart LR
    R["Room<br/>temperature, setpoint,<br/>return, dew point"] --> D["heating_demand.yaml<br/>one per valve"]
    D -- "off / heating / cooling" --> S["heating_supply.yaml<br/>one per house"]
    W["Weather forecast<br/>Hot water tank<br/>PV surplus"] --> S
    S -- "Modbus" --> H["Hoval controller"]
    H -- "status" --> T["sensor.heating_supply_status"]
    T -- "Heating / Cooling / Off" --> D
    D --> V["Valve"]
```

A valve opens only when its demand matches what the plant really delivers. A warm room therefore never gets heating water because another room is cold, and the other way round.

The heat pump keeps its own logic for everything it does well: heating curve, compressor, pumps, protection. Home Assistant only chooses the mode and the hot water setpoints.

## Season

Derived every hour from the next 24 hours of the forecast.

| Season | Condition | Heating | Cooling |
|---|---|---|---|
| Winter | peak ≤ 14 °C | yes | no |
| Shoulder | peak < 22 °C | yes | yes, if no room wants heating |
| Summer | everything above | no | yes |
| High Summer | peak ≥ 26 °C and lowest temperature ≥ 15 °C | no | yes, plus circulation windows |

The limits are helpers in [`heating_season.yaml`](../homeassistant/packages/heating_season.yaml), the numbers are those of the reference plant. Without a forecast the season is Shoulder, because both directions stay possible there. High Summer ends 2 K lower than it starts.

Why the night counts: after a cool night the floor has emptied itself, and cooling ahead of the heat is not needed.

## Mode

| Season | First match wins |
|---|---|
| Winter, Shoulder | Cooling, if a room wants cooling, none wants heating and no hot water charge is due. Otherwise Auto. |
| Summer | Hot Water, then Cooling, then Standby |
| High Summer | Hot Water, then RecheckCooling (window), then Cooling, then Standby |

A running hot water charge is never interrupted.

**RecheckCooling:** in High Summer all valves open for 5 minutes every 3 hours. A closed loop has no meaningful return temperature. After the window each room knows how warm its floor is and cools on if needed.

## What each mode writes

| Register | Meaning | Auto | Standby | Cooling, RecheckCooling | Hot Water |
|---|---|---|---|---|---|
| 1561 | Heat generator mode | 1 automatic | 1 | **5 manual cooling** | 1 |
| 1478 | Heating circuit mode | 1 week programme with a heating demand, else 0 | 0 standby | **8 manual cooling** | 0 |
| 27510 | Control strategy | 0 heating curve | unchanged | 3 constant | unchanged |
| 1487 | Flow setpoint in manual mode | unchanged | unchanged | cooling setpoint, 18 °C | unchanged |
| 1496 | Hot water mode | 4 constant on PV surplus, else 6 eco | 0 standby | 0 standby | as Auto |
| 1497 | Normal hot water setpoint | 53 °C, or 60 °C while charging, in every mode | | | |
| 1498 | Eco hot water setpoint | 45 °C, at night 30 °C, or 60 °C while a comfort charge runs, in every mode | | | |

Auto writes 1478 = 0 without a demand, otherwise the circuit pump would run against closed valves.

### Write order

1497 → 1498 → 1487 → 1496 → 27510 → 1561 → 1478

Setpoints come before modes. Hot water is parked (1496 = 0) **before** cooling is forced (1561 = 5). The other way round the plant can lock itself, see [findings](findings.md#cooling-and-hot-water-block-each-other).

### Self-repair

The decision runs every two minutes and compares each target with the value read back. A register is written only when they differ. A changed value, a lost write or a restarted controller is therefore corrected by itself. It also means: a setting changed on the panel in one of these seven registers does not last. Switch the automation off for tests.

## Hot water

| Band | When | Charge starts below | Charges to |
|---|---|---|---|
| Normal | PV surplus, 12:00–17:00 | 47 °C (Summer), below the target (Winter, Shoulder) | 53 °C |
| Comfort | 2 hours before the times of a schedule | 44 °C | 45 °C |
| Night | 22:00–06:00 | about 20 °C | 30 °C |
| Eco | rest of the day | 35 °C | 45 °C |

**PV surplus** means: signal on (surplus ≥ 1.5 kW for 10 minutes), battery ≥ 95 %, and the forecast surplus until 17:00 covers the whole charge. Without PV only the other bands apply.

**Boost and release:** the controller starts a charge only 10 K below its setpoint (parameter 05-000), and there is no register for "charge now". While a charge is due the setpoint is therefore raised to 60 °C, and the heat pump starts at once. At the target the setpoint falls back and the heat pump stops. For this the limit 05-057 must be at 60 °C, see [parameters](parameters.md).

## Room

`heating_demand.yaml`, one instance per valve.

| | Starts | Ends |
|---|---|---|
| Heating | 0.2 K below the setpoint | 0.2 K above it |
| Cooling, Shoulder | 3 K above the setpoint | return at the setpoint |
| Cooling, Summer | 2 K above the setpoint | return at the setpoint |
| Cooling, High Summer | as Summer, then stays on | return at setpoint + 1 K |

- **Condensation:** the valve closes when the return is no more than 2 K above the dew point of the room. This needs both sensors. Without them only the 16 °C lower limit of the flow protects the floor.
- **Optional:** window guard, frost protection, a schedule for heating regardless of temperature, setpoint boost and setback.

## Shoulder start gate

Off by default and **not used on the reference plant so far**. With warm days ahead, one cold room alone does not start the heat pump. The start happens when several rooms are cold, when one room has waited for hours, or when the buffer is still warm.

## What is not controlled

- The heating element in the tank and the weekly Legionella run, see [open points](open-points.md).
- The hot water circulation pump. It is a separate device.
- The heating curve. It belongs to the controller.
