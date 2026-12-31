# Findings

What was tried on the [reference plant](plant.md), and what came out. All tests ran in 2026. Another plant can behave differently.

## Works

| Goal | How |
|---|---|
| Passive cooling | 1561 = 5, 1478 = 8, setpoint in 1487. The flow drops to the setpoint, 1539 shows 9, valve 19871 opens. |
| Forced heating | 1561 = 4, 1478 = 7, setpoint in 1487. The circuit follows 1487, not 1562. Not used by the blueprint. |
| Start a hot water charge now | Raise 1497 (constant) or 1498 (eco) more than 10 K above the tank. Pull it back at the target. |
| Limit heating to the demand | 1478 = 0 stops the circuit pump, 1 lets the heating curve run |

## Does not work

### Cooling with the constant strategy

An alternative to 1561 = 5: leave 1561 on automatic and write the setpoint to 19482. One attempt with 1561 = 1, 1478 = 4 and 19482 = 19 °C heated instead, the flow rose from 27 to 30 °C. This is no proof that the way is wrong: according to [gojux/hoval_unofficial](https://github.com/gojux/hoval_unofficial/blob/main/REGISTERS.md) the heating setpoint 1490 must be 0 for it, and its value was not recorded. It was not followed up, because cooling with 1561 = 5 ran through the whole summer of 2026.

### Constant strategy left on in winter

27510 = 3 is written for cooling. When it stayed on 3 in autumn, the floor got no heat in Auto, because the circuit then runs to the fixed setpoint 1490 instead of the heating curve. The blueprint therefore writes 27510 = 0 in Auto.

### Switching the heating element

19485 = 4 (heating), 19486 = 60 °C and 19483 = 100 % were accepted and read back. The element stayed off, 0 W. See [open points](open-points.md).

## Cooling and hot water block each other

A hot water charge was running when cooling was forced (1561 = 5). For 45 minutes neither happened: the tank fell from 47.2 to 46.4 °C, the flow in the floor rose, and the status still showed a charge. The open request blocked the cooling, and 1561 = 5 blocked the charge. It did not resolve itself. Back on automatic the tank rose at once.

So: never force cooling while a charge runs, and write 1496 = 0 before 1561 = 5.

## Cooling fades on hot days

At night the flow holds 18 to 19 °C. On hot days the controller raises it by itself, up to about 23.5 °C, although the brine is cold enough (13 to 15 °C).

The value comes from the system manager, register 18763, read only. It overrides 1487. Observed: it starts at about 25 °C outdoors, rises about 0.5 K per K, stops at about 23.5 °C, and follows the outdoor temperature with hours of delay.

Without effect on it: a flat cooling curve, summer compensation 0 %, outdoor weighting 0 %, constant strategy and setpoints (with 1490 above 0, see above). Ruled out as a cause: lack of capacity, dew point limit (no indoor sensor), system flow control (off). Possibly a protection against condensation with the outdoor temperature as a stand-in for humidity. Not confirmed by Hoval.

Way around it: cool the floor at night and in the morning, which is what High Summer does.

## Registers that mislead

| Register | Trap |
|---|---|
| 1498 | Whole degrees. 1497 is × 10. |
| 1504 | A request, not a running charge. The tank temperature shows the truth. |
| 1572 | Error type. Never answers here. Use 1573 and 1534. |
| 18724, 18763 | × 0.1, although Hoval's list gives no decimal |
| 18764, 18766 | Varying negative values when idle. Not usable as a status. |
| 27490 | COP too high at part load, see [plant](plant.md#hovals-cop-is-too-high) |
| 27491 | Drifts towards room temperature while the brine pump is off |
| 31711, 31715 | Differences are right, absolute values are not: together 22,488 h against 10,707 h on the compressor counter |
| HK2 and HK3 | Their registers answer although the circuits do not exist |

An answer from a register does not prove that the function is installed.

## Gateway

- One client at a time. A second one (scanner, other software) disturbs the first.
- Requests go on to a slow bus. Without a pause of about 150 ms between them the gateway answers "busy" (exception 6).
