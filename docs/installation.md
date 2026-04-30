# Installation

## Prerequisites

- Home Assistant Core 2026.4 or newer (older versions probably work; not tested)
- The built-in `modbus` integration is available (it ships with HA — no HACS
  needed)
- Your Hoval TTE-GW gateway is reachable on the network

## Step 1 — Add gateway IP to `secrets.yaml`

Edit your `secrets.yaml` (in the same directory as `configuration.yaml`):

```yaml
hoval_gateway_host: "192.168.1.50"  # replace with your gateway IP
```

If you don't have a `secrets.yaml` yet, create one. Make sure it's in
`.gitignore` if you version your HA config.

## Step 2 — Enable packages in `configuration.yaml`

If you don't already use packages, add this to your `configuration.yaml`:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

## Step 3 — Drop the package file in place

Copy `homeassistant/packages/heating_modbus.yaml` from this repository into
your HA config directory:

```
<HA config>/
├── configuration.yaml
├── secrets.yaml
└── packages/
    └── heating_modbus.yaml      # ← put it here
```

## Step 4 — Restart Home Assistant

```bash
ha core restart
```

A YAML reload is not enough — the Modbus integration needs a full restart to
pick up the new `modbus:` block.

## Step 5 — Verify

In HA, go to **Developer Tools → States** and search for `heating_`. You
should see ~70 entities (49 Modbus + 15 templates + 6 binary).

Try a known-good sensor first:

- `sensor.heating_outdoor_temperature` — should match what your weather
  station reports (±2 °C)
- `sensor.heating_hot_water_temperature_top` — should match the value you
  see on the WFA-200 display

If a sensor reads `unavailable` or `unknown` for more than a minute:

1. Check **Settings → System → Logs** for `modbus` errors
2. Verify the gateway IP in `secrets.yaml`
3. Verify network connectivity: `ping <gateway-ip>` from the HA host
4. Verify Modbus port: `nc -zv <gateway-ip> 502`

## Step 6 — Optional: dashboard

This repository does not ship a Lovelace dashboard. The entity names are
self-explanatory and follow the pattern `sensor.heating_<area>_<measurement>`,
so building a dashboard from scratch is straightforward.

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| All sensors `unavailable` | Gateway unreachable | Check network, IP, port |
| Some sensors `unavailable`, some OK | Register doesn't exist on your installation | Run the scanner to identify which registers are valid |
| Sensors read but values are wrong | Wrong scaling/sign interpretation, or different controller firmware | Compare your scanner output against this repository's expected addresses |
| `Connection refused` | Modbus is disabled on the gateway | Enable Modbus in the TTE-GW web interface |
| Sensor lag of 1-2 minutes | `scan_interval: 60` defaults | Reduce `scan_interval` in the YAML if needed; don't go below 30 s |
