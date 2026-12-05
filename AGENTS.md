# Project rules
- Only GET /webhook/status; never call snapshot, live, wake, arming or direct Blink endpoints. No background camera capture.
- Treat source status as last reported. Distinguish stale, offline and bridge failure. Missing values are unknown, not false or zero.
- Never log, commit or expose the webhook secret; it can also control cameras. Do not follow HTTP redirects.
- Convert reported voltage from hundredths of a volt using the documented BlinkPy convention; preserve raw value. Do not infer battery percent, motion state or storage usage from unverified fields.
- Use one DataUpdateCoordinator for all entities. Preserve persistent IDs; names are the only upstream IDs currently available.
- Add tests for schema changes, missing fields, offline, stale and HTTP failures. Verify against real HA before releasing.
