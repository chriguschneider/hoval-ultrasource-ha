# The reference plant

A house in Switzerland, as it runs in December 2026. Everything in this repository was built and checked here, and only here.

| Part | Here |
|---|---|
| Heat pump | Hoval UltraSource T comfort, brine/water, modulating |
| Source | Borehole |
| Controller | TopTronic E, heat pump controller WFA-200 |
| Gateway | Hoval TTE-GW, LAN, Modbus TCP |
| Heating | One circuit (HK1), underfloor, 16 valves driven by Home Assistant |
| Cooling | Passive only, through the borehole. No reversing valve. |
| Buffer | One tank, one sensor (WPF) |
| Hot water | Separate tank, two sensors, with an electric heating element |
| Room sensors on the Hoval | None. Rooms are measured by Home Assistant. |
| Not present | HK2 and HK3, PS module, second heat generator, water pressure sensor |

The element is wired to the heat pump and switched by it. Home Assistant has no access to it, see [open points](open-points.md).

## Settings in use

| Setting | Value |
|---|---|
| Season limits | 14 / 22 / 26 °C, night 15 °C |
| Cooling flow | 18 °C |
| Circulation windows in High Summer | 5 minutes every 3 hours |
| Hot water, PV surplus | to 53 °C, starts below 47 °C, 12:00–17:00 |
| Hot water, comfort | to 45 °C, starts below 44 °C, 120 minutes ahead |
| Hot water, eco | to 45 °C, starts below 35 °C |
| Hot water, night | setpoint 30 °C, 22:00–06:00 |
| Start gate | off |

Settings on the controller itself: [parameters](parameters.md).

## Measured numbers

Hoval counters on 31 December 2026, since commissioning:

| | |
|---|---|
| Compressor hours | 10,707 h, 55 % of them above half load |
| Starts | 4,483, about 2.4 h per start |
| Electricity | 16,978 kWh |
| Heat for heating / hot water | 38,689 / 53,012 kWh |
| Heat per electricity | 5.4 (compressor side only) |

By month, 2026, Hoval counters, kWh:

| | Electricity | Heating | Hot water |
|---|---|---|---|
| May | 133 | 63 | 532 |
| June | 73 | 2 | 335 |
| July | 81 | 0 | 348 |
| August | 72 | 0 | 332 |
| September | 73 | 0 | 336 |
| October | 108 | 219 | 390 |
| November | 245 | 1,389 | 330 |
| December (to the 31st) | 349 | 1,889 | 350 |

Behaviour worth knowing:

| | |
|---|---|
| Hot water charge | up to 1.5 kW, about 7.5 K per hour, 0.13 kWh per K |
| Tank loss | about 1 K/h at 53 °C, 0.5 K/h at 38 °C |
| Flow at the condenser | about 30 L/min |
| Heating flow | 30.7 °C at 5.3 °C outdoors |
| Brine from the borehole | about 10 °C in December, 13–15 °C on hot days |

## Hoval's COP is too high

Register 27490 reads 9 to 11 at about 2 kW. Two reasons: the thermal power comes in whole kW, so 3.4 kW and 2.6 kW look the same, and the electrical power covers the compressor side without the brine and circulation pumps.

Split by use, from the counters and the power while each mode runs: 4.5 for hot water, 7.1 for heating, both compressor side. One day measured with separate electricity meters gave 6.0.

[`heating_cop_check.yaml`](../homeassistant/optional/heating_cop_check.yaml) calculates an independent value from flow and temperatures. Read it as a daily mean.
