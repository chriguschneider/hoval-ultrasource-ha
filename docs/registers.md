# Registers

What the gateway of the [reference plant](plant.md) delivers. Every register is a 16-bit holding register on unit 1. "Hoval name" is the name in Hoval's German list, so that you find it there.

**Sources:** [Hoval's Modbus page](https://www.hoval.com/en/blog/modbus), [datapoint list V2-11-12](https://cdn.hoval.com/toptronice-gateway-modbus-datapoints_hybris_original.xlsx), [guide with status codes](https://cdn.hoval.com/modbus-guideline_en_hybris_original.xlsx). The lists belong to Hoval and are linked, not copied. The heat pump is the device "WEZ" with UnitId 1 there.

**Checked:** on 26 April 2026 all 368 datapoints of the list at that time were read, 307 answered. A hot water charge was running. The registers in the first section are read all the time since then.

## Used by the package

### Outdoor

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 1477 | `sensor.heating_outdoor_temperature` | AF1 - Aussenfühler 1 | int16, x 0.1, °C | read | Outdoor sensor of the controller; input of the heating curve. |

### Hot water

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 1500 | `sensor.heating_hot_water_temperature_top` | Warmwasser-Ist SF | int16, x 0.1, °C | read | Upper tank sensor, the temperature at the tap. |
| 27483 | `sensor.heating_hot_water_temperature_bottom` | Warmwasser-Ist SF2 | int16, x 0.1, °C | read | Lower tank sensor. Falls first when hot water is drawn; the sensor is optional equipment. |
| 1499 | `sensor.heating_hot_water_temperature_setpoint` | Warmwasser-Soll | int16, x 0.1, °C | read | Setpoint the controller works to right now. Follows 1497 or 1498, capped by controller parameter 05-057. |
| 1504 | `sensor.heating_hot_water_status_raw` | Status Warmwasserregelung | uint16 | read | A request, not proof of a running charge. Stays 0 during the weekly Legionella run. Codes below. |
| 1496 | `sensor.heating_hot_water_operating_mode_raw` | Betriebswahl Warmwasser | uint16 | read / write | 0 standby, 1 week 1, 2 week 2, 4 constant (holds 1497), 6 eco (holds 1498). Eco is 6, not 5. |
| 1497 | `sensor.heating_hot_water_temperature_normal` | Normal-Warmwassertemperatur | int16, x 0.1, °C | read / write | Setpoint for constant mode. Write °C x 10. |
| 1498 | `sensor.heating_hot_water_temperature_eco` | Spar-Warmwassertemperatur | uint16, °C | read / write | Setpoint for eco mode. Whole degrees, NOT x 10 like 1497. |

### Heat pump

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 1525 | `sensor.heating_heat_pump_supply_temperature` | WEZ-Temperatur | int16, x 0.1, °C | read | Flow temperature leaving the heat pump, 0.5 K resolution. |
| 1535 | `sensor.heating_heat_pump_return_temperature` | Rücklauftemperatur | int16, x 0.1, °C | read | Return temperature into the heat pump, 0.5 K resolution. |
| 1536 | `sensor.heating_heat_pump_power_percent` | WEZ-Leistung | uint16, % | read | Output in %. |
| 1537 | `sensor.heating_heat_pump_power_absolute` | Absolute Leistung | uint16, % | read | Output in % as reported upwards; Hoval does not document the difference to 1536. |
| 1539 | `sensor.heating_heat_pump_status_raw` | WEZ-Status | uint16 | read | What the machine is doing. Drives the metering split and the supply status. Codes below. |
| 1561 | `sensor.heating_heat_pump_operating_mode_raw` | Betriebswahl Wärmeerzeuger | uint16 | read / write | 0 off (no heating AND no hot water), 1 automatic, 4 manual heating, 5 manual cooling. 5 blocks hot water. |
| 1562 | `sensor.heating_heat_pump_manual_setpoint` | Solltemperatur Handbetrieb | int16, x 0.1, °C | read / write | Generator setpoint for manual mode. Not used: in manual mode the circuit follows 1487. |
| 18724 | `sensor.heating_heat_pump_setpoint_temperature` | Wärmeerzeuger-Soll | int16, x 0.1, °C | read | Generator setpoint. Hoval's list says no decimal; the value only makes sense x 0.1. |
| 18725 | `sensor.heating_heat_pump_actual_temperature` | Wärmeerzeuger-Ist | int16, x 0.1, °C | read | Generator temperature, the counterpart of 18724. |
| 18726 | `sensor.heating_heat_pump_modulation` | Modulation | uint16, % | read | Compressor modulation; 0 means the compressor is off. |
| 1527 | `sensor.heating_heat_pump_cooling_switchover_threshold` | Umschalttemp. aktiv/passiv | int16, x 0.1, °C | read | Switchover between active and passive cooling. No effect on a passive-only plant. |
| 1534 | `sensor.heating_heat_pump_error_code` | Fehlercode vom Automaten | uint16 | read | Error code of the heat pump, 255 = none. Codes below. |

### Heat pump, live performance

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 25611 | `sensor.heating_heat_pump_current_electrical_power` | Aktuelle elektr. Leistungsaufnahme WEZ | int16, x 0.01, kW | read | Compressor side only, without brine and circulation pumps. |
| 25612 | `sensor.heating_heat_pump_current_thermal_power` | Aktuelle therm. Leistungsaufnahme WEZ | int16, kW | read | Heat output (the Hoval name says intake). Whole kW only, so a COP from it is coarse. |
| 27490 | `sensor.heating_heat_pump_coefficient_of_performance` | Coefficient of Performance | int16, x 0.1 | read | Hoval's own COP. Too high at part load, see [plant](plant.md). |
| 31708 | `sensor.heating_heat_pump_flow_rate` | Volumenstrom gemittelt low | uint16, x 0.1, L/min | read | Water flow through the condenser, about 30 L/min while running. |
| 18739 | `sensor.heating_heat_pump_main_pump` | Pumpe Wärmeerzeuger | uint16, % | read | Main pump between heat pump and buffer, not the circuit pump. |
| 18740 | `sensor.heating_heat_pump_main_pump_speed` | Drehzahl Hauptpumpe | uint16, % | read | Same pump, second datapoint. |

### Auxiliary heat (Zusatzwärme)

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 19485 | `sensor.heating_booster_operating_mode_raw` | Betriebswahl Wärmeerzeuger | uint16 | read / write | 0 off, 1 automatic, 4 heating. |
| 19483 | `sensor.heating_booster_manual_power` | Handbetrieb Leistung Sollwert | uint16, % | read / write | Manual power, %. |
| 19486 | `sensor.heating_booster_manual_setpoint` | Solltemperatur Handbetrieb | int16, x 0.1, °C | read / write | Manual setpoint. Write °C x 10. |
| 23740 | `sensor.heating_booster_temperature_offset` | Temperatur Überhöhung/Abschlag WEZ | int16, x 0.1, K | read / write | Setpoint offset, signed. Write K x 10. |
| 18743 | `sensor.heating_booster_status_raw` | Status Wärmeerzeugerregelung | uint16 | read | Status of this generator. Codes below. |
| 18746 | `sensor.heating_booster_temperature` | Wärmeerzeuger-Ist | int16, x 0.1, °C | read | Always 0.0 on this plant. |
| 18745 | `sensor.heating_booster_power_demand` | Sollwert Leistung Wärmeerzeuger | uint16, % | read | Requested power. |
| 18754/18755 | `sensor.heating_booster_current_power` | Aktuelle Leistung Heizen | uint32, x 0.1, kW | read | Current output, 32 bit. |

### Brine (geothermal probe)

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 27491 | `sensor.heating_geothermal_probe_source_temperature` | Sondenvorlauf-/Ansaugtemp. | int16, x 0.1, °C | read | Brine from the borehole into the evaporator. Drifts while the brine pump is off. |
| 27492 | `sensor.heating_geothermal_probe_return_temperature` | Sondenrücklauf-/Verdampferoberfl.temp. | int16, x 0.1, °C | read | Brine back into the borehole. Says nothing about passive cooling, which uses a separate exchanger. |

### Buffer tank

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 27494 | `sensor.heating_buffer_temperature` | WPF Wärmepumpenpufferfühler_low | int16, x 0.1, °C | read | Only buffer sensor of a plant without PS module (low word of 27493/27494). |

### Heating circuit 1 (underfloor)

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 1478 | `sensor.heating_ufh_operating_mode_raw` | Betriebswahl Heizung | uint16 | read / write | 0 standby, 1 week 1, 2 week 2, 4 constant, 5 eco, 7 manual heating, 8 manual cooling. |
| 1501 | `sensor.heating_ufh_status_raw` | Status Heizkreisregelung | uint16 | read | What the circuit is doing. 13 while cooling is forced. Codes below. |
| 1513 | `sensor.heating_ufh_supply_temperature` | Vorlauf-Ist | int16, x 0.1, °C | read | Flow into the floor, after the mixer. |
| 19562 | `sensor.heating_ufh_supply_heating_setpoint` | Vorlauf-Soll | int16, x 0.1, °C | read | Flow setpoint: heating curve when heating, 18763 when cooling. |
| 19482 | `sensor.heating_ufh_supply_cooling_setpoint` | Vorlauf Soll Konstantanf. Kühlen | int16, x 0.1, °C | read / write | Constant cooling setpoint, for strategies 3 to 5. Not used here, see [findings](findings.md). |
| 1490 | `sensor.heating_ufh_supply_heating_setpoint_constant` | Vorlauf Soll Konstantanf. Heizen | int16, x 0.1, °C | read / write | Only for the constant strategy. Do not leave 27510 on 3 in winter, see [findings](findings.md). |
| 27510 | `sensor.heating_ufh_control_strategy_raw` | Regelstrategie | uint16 | read / write | 0 weather-compensated, 3 constant (controller parameter 03-032). |
| 1487 | `sensor.heating_ufh_manual_supply_setpoint` | Solltemperatur Handbetrieb | int16, x 0.1, °C | read / write | Flow setpoint in manual mode (1478 = 7 or 8): THE cooling setpoint. Write °C x 10, not below 16 °C. |
| 19706 | `sensor.heating_ufh_pump_raw` | Pumpe | uint16 | read | Circuit pump, 1 = running. |
| 19658 | `sensor.heating_ufh_mixer_hk1` | Mischer | int16, % | read | Mixer drive, %: negative closes, positive opens. |

### Lifetime counters (32 bit, big-endian, no word swap)

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 1507/1508 | `sensor.heating_heat_pump_operating_hours` | Betriebsstunden Wärmeerzeuger | uint32, h | read | Compressor hours. 1516/1517 is the same counter. |
| 18727/18728 | `sensor.heating_heat_pump_operating_hours_high_load` | Betriebsstunden Wärmeerzeuger >50% | uint32, h | read | Hours above 50 % load. |
| 1518/1519 | `sensor.heating_heat_pump_switching_cycles` | Schaltzyklen Wärmeerzeuger | uint32, cycles | read | Compressor starts. |
| 25613/25614 | `sensor.heating_heat_pump_electrical_energy_total` | Elektrische Gesamtenergie WEZ | uint32, kWh | read | Raw value = kWh (Hoval shows MWh with three decimals). |
| 27484/27485 | `sensor.heating_heat_pump_thermal_energy_heating_total` | Wärmemenge Heizen | uint32, kWh | read | Heat for space heating, raw value = kWh. |
| 27488/27489 | `sensor.heating_heat_pump_thermal_energy_dhw_total` | Wärmemenge WW | uint32, kWh | read | Heat for hot water, raw value = kWh. |
| 31711/31712 | `sensor.heating_heat_pump_heating_runtime` | Laufzeit Heizbetrieb | int32, x 0.1, h | read | Use differences only: the increments are right, the absolute value is too high. |
| 31715/31716 | `sensor.heating_heat_pump_dhw_runtime` | Laufzeit Warmwasserbetrieb | int32, x 0.1, h | read | As 31711. |

### System manager (Wärmemanager)

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 18763 | `sensor.heating_system_cooling_setpoint` | Anlagetemp.Soll Kühlen aktuell | int16, x 0.1, °C | read | Plant cooling setpoint; overrides 1487 on hot days. x 0.1, although Hoval's list says no decimal. |
| 18764 | `sensor.heating_system_heating_power_demand` | Anlageleistu.Soll Heizen aktuell | int16, x 0.1, % | read | Diagnostic. Shows varying negative values when idle, so do not use it as a status. |
| 18766 | `sensor.heating_system_cooling_power_demand` | Anlageleistu.Soll Kühlen aktuell | int16, x 0.1, % | read | Diagnostic. -100 when idle. |
| 19871 | `sensor.heating_passive_cooling_valve_raw` | Status Kühlventil Allg. UHKA | uint16 | read | 1 while cool water is distributed. |

### Faults

| Register | Entity | Hoval name | Type, scale | Access | Note |
|---|---|---|---|---|---|
| 1573 | `sensor.heating_active_error_code` | Aktiver Fehler 1_error_code | uint16 | read | Newest active controller fault, 65535 = none. |

## Written by the blueprint

1561, 1478, 1487, 1496, 1497, 1498 and 27510. When and why: [control](control.md#what-each-mode-writes). The four writable registers for auxiliary heat (19483, 19485, 19486, 23740) are only written by the optional file.

## Codes

From Hoval's guide unless noted.

**1539, heat pump status**

| Code | Meaning | Code | Meaning |
|---|---|---|---|
| 0 | Off | 12 | Low pressure fault |
| 1 | Heating | 16 | Restart delay |
| 2 | Active cooling | 17 | Blocked by the power supplier |
| 3 | Locked | 18 | Pump lead time, source |
| 4 | Hot water | 19 | Pump run-on, source |
| 5 | Frost protection | 44 | MOP (evaporator limit) |
| 6 | Temperature too low | 49 | Defrost failed |
| 7 | Flow temperature too high | 51 | Pump lead time, condenser |
| 8 | Defrosting | 55 | Inverter or Modbus fault |
| 9 | Passive cooling | 72, 73, 77, 97–99 | From other users, not in the guide |
| 11 | High pressure fault | | |

**1501, heating circuit status**

| Code | Meaning | Code | Meaning |
|---|---|---|---|
| 0 | Off | 13 | Manual |
| 1 / 2 / 3 | Heating normal / comfort / eco | 14 | Protection cooling |
| 4 | Frost protection | 15 | Party cooling |
| 5 / 6 | Forced demand / forced throttling | 16–19 | Screed drying |
| 7 / 8 | Holiday / party | 22 / 23 | External or constant cooling / heating |
| 9 / 10 / 11 | Cooling normal / comfort / eco | 24 / 25 | Absent, heating / cooling |
| 12 | Fault | 26 / 27 | Smart Grid heating / cooling |

**1504, hot water status:** 0 off, 1 normal, 2 comfort, 3 forced throttling, 4 forced charging, 5 fault, 6 hot water draw, 7 warning, 8 reduced, 9 frost protection, 12 Smart Grid preferred, 13 Smart Grid forced acceptance.

**18722 and 18743, status of a heat generator:** 0 off, 1 heating, 2 heating lead time, 3 locked externally, 4 cooling, 5 cooling lead time, 15 alarm, 16 fault, 17 blocked, 21 and 22 off by temperature, 26 off by bivalence, 27 locked by hot water, 28 minimum off time, 29 minimum on time, 32 run-on, 33 sequence delay, 34 overtemperature, 42 / 43 / 44 manual heating / hot water / cooling.

**27510, control strategy:** 0 weather, 1 weather and room, 2 room, 3 constant, 4 weather for heating and constant for cooling, 5 as 4 with room. Only 0 and 3 were used here.

**1534, error of the heat pump:** 255 = none. 74–126 is W11–W63 (code − 63), 128–190 is B01–B63 (code − 127), 192–218 is E01–E27 (code − 191).

**1573, error of the controller:** 65535 = none.

## Answer, but are not used

| Register | Meaning | Read on 26 April 2026 |
|---|---|---|
| 1505/1506 | Heat, heating and hot water together, kWh | 85,094, the sum of the two counters above |
| 1509 | Second outdoor sensor | 0, not installed |
| 1520, 1521 | Setpoints for heating and for the tank, passed to the machine | 62.0 °C |
| 1538 | Water pressure | 0, no sensor |
| 1546–1550 | Relay outputs: mixer pump, mixer, circuit pump, tank charging pump. **Writable, do not write.** | 1546 = 1, 1550 = 1 |
| 1551–1558 | Variable relay outputs of controller and extensions | 0 |
| 1559, 1560 | 0–10 V outputs, % | 0 |
| 18722 | Status of the heat pump as a generator, codes above | 1 |
| 18723 | Second source for 1539 | 4, same as 1539 |
| 18747–18753 | Auxiliary heat: hours, starts, stage, heat | all 0 |
| 18760, 18761, 18762 | System manager: flow, setpoint heating, setpoint hot water | 44.0 °C, 25.2 °C, 62 °C |
| 18765 | System manager: hot water demand, % | 100 while charging |
| 19754 | Tank charging pump | 1 while charging |
| 19870 | Valve for active cooling | 0, not installed |
| 23739 | Setpoint offset of the heat pump, K × 10, writable | 0 |
| 27467 | Hoval's total efficiency | 0 |
| 27495/27496, 27497/27498 | Speed of condenser pump and brine pump, % | 80, 100 while charging |
| 27509, 27536, 27537, 27545, 27546 | Smart Grid, see [open points](open-points.md#smart-grid-over-modbus) | inactive |
| 27513, 27516, 27519 | Cooling curve: design outdoor, design flow, base flow, writable | 30 °C, 18.0 °C, 22.0 °C |
| 27522 | Start of summer compensation, writable | 25.0 °C |
| 27528 | Smart Grid room offset, heating | 0 |
| 27535 | Global radiation, W/m² | 484 |
| 27550, 27551, 27552 | Maximum output for heating, hot water, cooling, %, writable | 100 |
| 29435 | Lowest flow temperature for cooling, writable | 18.0 °C |
| 30612, 30615, 30618 | Heating curve: design outdoor, design flow, base flow, writable | −8 °C, 35.0 °C, 20.0 °C |
| 30690 | Highest flow temperature, writable | 45.0 °C |
| 31713 | Cooling hours | 0 |

"Writable" is taken from Hoval's list. None of the writable ones in this table was written here.

## Do not answer here

| Register | Meaning |
|---|---|
| 1566–1572 and the same fields of faults 2 to 5 | Date, time and type of a fault. Only the first field and the error code answer. |
| 16516–16519, 17384–17387 | Buffer sensors of the PS module, not installed |
| 27501–27508, 31651–31668 | ECR461 refrigeration controller |

Hoval's current list has 408 datapoints for this device, 40 more than were tested.

## Read them yourself

[`tools/scan_registers.py`](../tools/README.md) reads the package registers, a range or Hoval's list. It never writes.
