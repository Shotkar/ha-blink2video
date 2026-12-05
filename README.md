# Blink2Video for Home Assistant (0.1.1)

Experimental native custom integration for the observed Blink2Video status API. No direct Blink authentication, snapshots, live views or control actions. One cached-status GET per poll; redirects disabled. Not yet tested inside a running Home Assistant instance.

## Manual installation
Copy `custom_components/blink2video` into the Home Assistant configuration directory's `custom_components` folder. Restart Home Assistant. Open Settings > Devices & services > Add integration > Blink2Video. Enter the server base URL, webhook secret (not full URL), polling interval (default 60 seconds) and stale threshold (default 180 minutes, adjust to normal camera check-in cadence).
The secret is stored in HA config entries: protect backups, keep the port private and prefer HTTPS on untrusted networks. To rotate the secret or change intervals in this initial version, remove and re-add the integration; recheck automations and entity IDs.

## Entities
Bridge connectivity; system armed; camera battery condition, battery low, raw battery signal, voltage in V (raw / 100), raw voltage, Celsius temperature, raw Wi-Fi signal, reported status, reading age, stale, offline and armed. Device metadata includes model and firmware. Camera armed is not assumed to mean motion detection is enabled. Missing values are unknown; API failures make dependent entities unavailable rather than falsely reporting cameras offline. Names are used for identity because upstream does not expose stable IDs; renaming creates new devices.

Use HA automations for low battery, offline, stale and bridge connectivity alerts. No notifications are installed automatically. Avoid triggering on unknown/unavailable transitions without deliberate handling.

The observed JSON does not expose last recording timestamp, storage usage, Sync Module signal or reliable battery percentage. The normalized voltage represents reported voltage, not necessarily total battery pack voltage. Missing or nonpositive measurements are unknown. No upstream code copied.

## Development
Run `python -m unittest discover -s tests -v` and `python -m compileall -q custom_components tests`. HACS directory structure is provided; this private repository is intended for manual installation until public distribution is explicitly approved.

Sources: [Blink2Video](https://github.com/nico579/blink2video), [BlinkPy voltage convention](https://github.com/fronzbot/blinkpy/blob/dev/blinkpy/camera.py), [Home Assistant data coordinator](https://developers.home-assistant.io/docs/integration_fetching_data/).
