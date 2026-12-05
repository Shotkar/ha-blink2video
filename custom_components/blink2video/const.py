DOMAIN = "blink2video"
CONF_TOKEN = "token"
CONF_INTERVAL = "interval"
CONF_STALE = "stale_minutes"
DEFAULT_INTERVAL = 60
DEFAULT_STALE = 180


def setting(entry, key, default):
    """Retain legacy config-entry values until an option is explicitly saved."""
    return entry.options.get(key, entry.data.get(key, default))
