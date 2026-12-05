# Project rules
- Only GET /webhook/status; never call snapshot, live, wake, arming or direct Blink endpoints. No background camera capture.
- Treat source status as last reported. Distinguish stale, offline and bridge failure. Missing values are unknown, not false or zero.
- Never log, commit or expose the webhook secret; it can also control cameras. Do not follow HTTP redirects.
- Convert reported voltage from hundredths of a volt using the documented BlinkPy convention; preserve raw value. Do not infer battery percent, motion state or storage usage from unverified fields.
- Use one DataUpdateCoordinator for all entities. Preserve persistent IDs; names are the only upstream IDs currently available.
- Add tests for schema changes, missing fields, offline, stale and HTTP failures. Verify against real HA before releasing.
- Preserve existing unique IDs and stored entry values on updates; never require removal to change polling settings or rotate secrets.
- Diagnostics must use an explicit allowlist of aggregate metrics and never serialize raw records, camera names, server URLs or credentials.
- Do not merge unverified changes to the working main branch; run tests and validate the HA update path first.
