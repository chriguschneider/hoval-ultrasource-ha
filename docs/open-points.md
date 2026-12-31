# Open points

State of 31 December 2026. This repository is not maintained, so these points stay as they are here.

## Weekly Legionella run

**Goal:** start it on a sunny afternoon instead of at a fixed time.

**State: not solved.** Home Assistant neither starts nor stops the run.

What happens: every Wednesday at about 14:15 the electric element heats the tank to 59–61 °C. The house draws about 6 kW more, in winter for about 1½ hours. The heat pump is off meanwhile. One run takes about 8 kWh on average, in winter 10 to 14 kWh.

What Modbus shows during the run: nothing that identifies it. The setpoint 1499 stays at 45 °C, the status 1504 at 0, the registers for auxiliary heat (Zusatzwärme) at 0. The counters for auxiliary heat (18747–18753) read 0 in April, which suggests that the controller does not run the element as auxiliary heat. That fits the test in which those registers did not switch it.

What Hoval documents: the TopTronic E has its own parameters for this. They are set on the panel.

| Parameter | Meaning |
|---|---|
| 05-004 | Legionella temperature |
| 05-014 | Day |
| 05-015 | Time |
| 05-017 | Mode |
| 32-031 | Output for the element |
| 30-031 | Input that locks the element |

Source: [Hoval document 4 214 513, hosted by GP Joule](https://www.gp-joule.com/fileadmin/content/PDF-Dateien/Technische_Unterlagen_Steuerung_Hoval.pdf). None of them is in Hoval's Modbus list V2-11-12. The list has no datapoint with "Legionella" in its name.

**Not tested:**

1. *Read only.* Registers 1546–1560 show the relay outputs of the controller. Reading them before and during a run would show which output switches the element.
2. *On the panel.* Put the Legionella time into the hot water week programme 2, and write 1496 = 2 only on a sunny day. Works only if the programme offers Legionella as a level.
3. *By an electrician.* A relay in parallel to the Hoval contact, or on the lock input. Safety thermostat and Hoval protection must stay in the circuit.
4. *Without the element.* Let the heat pump reach 60 °C on a warm, sunny day, by setpoint, by Smart Grid (below) or by manual hot water mode (1561 = 8, only in Hoval's guide, not in the datapoint list). The efficiency at 60 °C is lower, but better than an element.

Do not switch the run off without a replacement. Which temperature and interval your tank needs depends on size, pipes and local rules. Ask your installer.

## Smart Grid over Modbus

The gateway has registers for Hoval's Smart Grid function. They answer on this plant, the function is inactive (27537 = 255) and **was never tried here**.

| Register | Meaning |
|---|---|
| 27546 | Trigger: 0 off, 1 input contacts, 2 system bus, 3 available power |
| 27545 | Command over the bus: 0 normal, 1 preferred, 2 blocked, 3 forced acceptance |
| 27509 | Offset for the hot water setpoint, K × 10 |
| 27537 | Status, read only, 255 = inactive |

According to Hoval, forced acceptance charges the tank to its limit (05-057) even without a demand. This could replace the boost of the setpoint.

## Cooling setpoint on hot days

Which parameter raises 18763? See [findings](findings.md#cooling-fades-on-hot-days). The question to Hoval is open.

## Values to confirm on the panel

- Room setpoint for heating 03-051 = 29.5 °C, probably left over from a test.
- Heating curve: the registers read −8 °C / 35 °C (design point) and 20 °C (base point) in April. Not compared with the panel.

## Start gate

The Shoulder start gate has not run in real operation.
