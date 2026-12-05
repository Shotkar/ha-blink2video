"""Privacy-first diagnostics. Never serialize raw API records or config entries."""
from .const import CONF_INTERVAL, CONF_STALE, DEFAULT_INTERVAL, DEFAULT_STALE, setting
from .model import offline, low_battery, stale


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    threshold = setting(entry, CONF_STALE, DEFAULT_STALE)
    cameras = [record for key, record in (coordinator.data or {}).items() if key[0] == "camera"]
    systems = sum(key[0] == "system" for key in (coordinator.data or {}))
    return {
        "poll_success": coordinator.last_update_success,
        "poll_interval_seconds": setting(entry, CONF_INTERVAL, DEFAULT_INTERVAL),
        "stale_threshold_minutes": threshold,
        "system_count": systems,
        "camera_count": len(cameras),
        "offline_count": sum(offline(c) is True for c in cameras),
        "low_battery_count": sum(low_battery(c) is True for c in cameras),
        "stale_count": sum(stale(c, threshold) is True for c in cameras),
        "unknown_connection_count": sum(offline(c) is None for c in cameras),
        "unknown_battery_count": sum(low_battery(c) is None for c in cameras),
    }
