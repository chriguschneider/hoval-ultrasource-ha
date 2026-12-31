# Settings on the controller

Parameters read from the panel of the [reference plant](plant.md), June and July 2026. Most have no Modbus register. They explain why the plant behaves as it does, and they are the first thing to compare when yours does not.

They sit in the service level: `Service → TTE-WEZ → …`. It needs an access code, ask Hoval or your installer. A wrong value can damage the plant or the floor.

**Changed** marks values set differently from before during the tests. **Modbus** gives the register where there is one.

## Hot water

`Service → TTE-WEZ → Hot water → Hot water → Parameters`

| Parameter | Meaning | Value | |
|---|---|---|---|
| 05-000 | Switching difference: a charge starts this far below the setpoint | 10 K | |
| 05-001 | Flow above the setpoint while charging | 10 K | |
| 05-002 | Hot water priority | 0.1 h | |
| 05-003 | Pump run-on | 0.5 min | |
| 05-006 | Circulation pump | 0, off | |
| 05-010 | Release temperature for recharging | 100 °C | |
| 05-011 | Charging mode | option 2 | |
| 05-050 | Mode | written by Home Assistant | Modbus 1496 |
| 05-051 | Normal temperature | written by Home Assistant | Modbus 1497 |
| 05-056 | Switch-off offset, lower sensor | 3 K | |
| **05-057** | **Upper limit of the setpoint** | **60 °C** | **Changed**, was 53 °C. The boost needs it. |
| 05-077 | Smart Grid offset | 0 K | Modbus 27509 |
| 05-081 | Longest charge | 0, no limit | |
| 05-086 | Eco temperature | written by Home Assistant | Modbus 1498 |
| 36-070 | A charge is not interrupted below this | 50 °C | |

The Legionella parameters (05-004, 05-014, 05-015, 05-017) have not been read yet, see [open points](open-points.md).

## Heating circuit 1

`Service → TTE-WEZ → Heating circuit → Heating circuit 1`

| Parameter | Meaning | Value | |
|---|---|---|---|
| 03-002 | Heating limit, eco | 15 °C | |
| 03-008 | Heating limit, flow setpoint | 1 K | |
| 03-020 | Averaging time of the outdoor temperature | 24 h | |
| 03-021 | Heating limit outdoors | 17 °C | |
| 03-023 | Frost limit outdoors | 2 °C | |
| 03-032 | Control strategy | written by Home Assistant | Modbus 27510 |
| 03-033 | Weight of the outdoor temperature | 20 % | 0 % tested |
| 03-036 | Cooling limit outdoors | 23 °C | |
| 03-039 | Margin above the dew point | 1 K | no sensor, so no effect |
| 03-043 | Cooling curve, base flow | 18 °C | **Changed**, flat |
| 03-044 | Summer compensation, start | 30 °C | **Changed**, was 25 °C |
| 03-045 | Summer compensation, slope | 0 % | 50 % tested |
| 03-047 | Cooling curve, design outdoor | 20 °C | Modbus 27513 |
| 03-048 | Cooling curve, design flow | 18 °C | **Changed**, flat. Modbus 27516 |
| 03-050 | Mode | written by Home Assistant | Modbus 1478 |
| 03-051 | Room setpoint, heating | 29.5 °C | to be confirmed |
| 03-054 | Room setpoint, cooling | 23 °C | |
| 07-003 | Pump run-on | 5 min | |
| 07-009 | Flow setpoint, manual mode | written by Home Assistant | Modbus 1487 |
| 07-014 | Cooling released | 3 | |
| 07-035 | Type of setpoint request | 1 | |
| 07-036 | Flow setpoint, constant heating | 20 °C | Modbus 1490 |
| 07-044 | Lowest flow for cooling | 18 °C | Modbus 29435 |
| 07-047 | Flow setpoint, constant cooling | 0 °C, not used | Modbus 19482 |
| 07-076 | Circuit application | option 4 | |
| 30-056 | Input: release cooling | 0, off | |
| 30-092 | Input: room temperature | 0, off | no indoor sensor |

1490 and 19482 are the values of 31 December 2026, read over Modbus. The heating curve itself was only read over Modbus, see [registers](registers.md#answer-but-are-not-used).

The system flow control (06-060) is off.

## Auxiliary heat (Zusatzwärme)

`Service → TTE-WEZ → Heat generator → Auxiliary heat → Parameters`

The element is configured here as a one-stage heat generator. Writing the registers did not switch it, see [findings](findings.md#switching-the-heating-element).

| Parameter | Meaning | Value | |
|---|---|---|---|
| 09-012 | Release below this outdoor temperature | −50 °C | |
| 09-020 | Setpoint, manual mode | 25 °C | Modbus 19486 |
| 09-032 | Lowest generator temperature | 55 °C | |
| 09-037 | Offset | 0 K | Modbus 23740 |
| 09-058 | Power, manual mode | 10 % | Modbus 19483 |
| 09-074 | External lock | 0, none | |
| 09-075 | Mode | off | Modbus 19485 |
| 10-031 | Highest temperature | 90 °C | |
| 20-024 | Type | 2, one stage | |

## Smart Grid

| Parameter | Meaning | Value |
|---|---|---|
| 21-090 | Status | 255, inactive (over Modbus, 27537) |
| 30-052, 30-053 | The two input contacts | not read, factory setting 0 |
