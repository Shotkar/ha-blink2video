# Blink2Video for Home Assistant

Battery-friendly, read-only monitoring of your existing [Blink2Video](https://github.com/nico579/blink2video) installation. Unofficial community integration; not affiliated with Blink or Home Assistant.

## Installation

**Marketplace:** add `https://github.com/Shotkar/ha-blink2video` as a custom integration repository, install and restart if requested. HACS custom repositories and manual installation (copy `custom_components/blink2video` into HA's configuration directory) are also supported by the layout. The initial v0.1.1 was live-tested on Home Assistant through Marketplace; v0.2.0 is a development update pending live verification.

Add Blink2Video from Settings > Devices & services. Use the base server URL (including port) and the secret after `token=` in Blink2Video's Settings > Access & automation. Never paste a secret into a public issue or repository. Only a GET to `/webhook/status` is performed. No snapshots, live sessions, direct Blink requests, motion controls or wake commands.

## Settings

- Polling interval: 60 seconds by default; queries cached bridge data only.
- Stale threshold: 180 minutes by default. Adjust for the normal reporting cadence of sleeping cameras.
- Configure: change monitoring preferences without removing the entry.
- Reconfigure: replace the webhook secret; authentication failures can also start a reauthentication flow. A 403 may mean trusted-host rejection rather than an invalid secret.
- The bridge URL is intentionally immutable in this release because it is the existing config-entry identity; a different URL requires a new entry.
- Protect HA backups (credentials are stored in the config entry); use trusted LAN or HTTPS and do not expose an unauthenticated Blink2Video dashboard to the internet.

## Sensors

Each camera: armed, battery condition, low battery, reported voltage (raw / 100), raw voltage, battery signal, temperature, Wi-Fi level, reported status, reading age, estimated last reported timestamp, offline and stale status. System: armed plus total, online, offline, unknown connection, low battery and unknown battery counts. Bridge: connectivity. Existing entity unique IDs are unchanged.

Battery voltage and temperature support measurement statistics. The reported voltage is not necessarily total battery-pack voltage. Wi-Fi and battery signal are raw reported levels, not dBm or percent. Last reported is estimated from response age and the HA clock; a stale reading is not proof of disconnection. Offline and low-battery states are last reported, not real-time. Missing values remain unknown; HTTP failures make dependent entities unavailable. Names are used for identity because the observed API does not expose stable IDs. The camera armed flag is not a verified motion-detection flag. Sync Module storage use, module signal and last clip time are not in the confirmed status API.

## Alerts and dashboard

Import the optional [camera problem/recovery blueprint](https://github.com/Shotkar/ha-blink2video/blob/main/blueprints/automation/blink2video/camera_health.yaml) or [bridge connection blueprint](https://github.com/Shotkar/ha-blink2video/blob/main/blueprints/automation/blink2video/bridge_health.yaml) into Settings > Automations & scenes > Blueprints. Create automations, select the appropriate binary sensors and choose your own notification actions. Use `{{ alert_message }}` as the message. Camera problem alerts may fire for already-active problems when HA starts; recovery requires an actual on-to-off transition. Unknown/unavailable is not treated as offline. Bridge connectivity may be unavailable while the integration is not loaded or awaiting reauth; this blueprint alerts on confirmed off, not unavailable. Blueprints are not installed automatically.

See [dashboard example](docs/dashboard.md) for a native UI layout; adjust entity IDs to your registry. Diagnostics available from the entry menu include only whitelisted aggregate health/configuration metrics; no credentials, URLs, device names or raw records.

## Development

```sh
python -m pip install aiohttp
python -m compileall -q custom_components tests
python -m unittest discover -s tests -v
```

CI checks Python 3.12–3.14, status parsing, the read-only HTTP contract, voltage and missing values. Full HA runtime and blueprint behavior require live testing. No upstream code copied. Local brand assets require HA 2026.3+; older versions may not display them.

[Changelog](CHANGELOG.md) · [Contributing instructions](AGENTS.md) · [License](LICENSE)
