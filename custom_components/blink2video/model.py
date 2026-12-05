"""Pure status parsing; no camera control or network calls."""
import math
from datetime import datetime, timedelta, timezone


def parse_status(payload, received_at=None):
    received_at = received_at or datetime.now(timezone.utc)
    if not isinstance(payload, dict) or not isinstance(payload.get("systems"), list):
        raise ValueError("Invalid status response")
    devices = {}
    for system in payload["systems"]:
        if not isinstance(system, dict) or not isinstance(system.get("name"), str) or not system["name"] or not isinstance(system.get("cameras"), list):
            raise ValueError("Invalid system response")
        key = ("system", system["name"])
        if key in devices:
            raise ValueError("Duplicate system name")
        system_record = {k: v for k, v in system.items() if k != "cameras"}
        devices[key] = system_record
        records = []
        for camera in system["cameras"]:
            if not isinstance(camera, dict) or not isinstance(camera.get("name"), str) or not camera["name"]:
                raise ValueError("Invalid camera response")
            key = ("camera", system["name"], camera["name"])
            if key in devices:
                raise ValueError("Duplicate camera name")
            record = dict(camera)
            record["last_reported"] = last_reported(record, received_at)
            devices[key] = record
            records.append(record)
        system_record.update(system_counts(records))
    return devices


def number(value):
    return value if type(value) in (int, float) and math.isfinite(value) else None


def age_seconds(data):
    age = number(data.get("age_seconds"))
    return age if age is not None and age >= 0 else None


def low_battery(data):
    value = data.get("battery")
    return True if value == "low" else False if value == "ok" else None


def offline(data):
    value = data.get("online")
    return not value if type(value) is bool else None


def stale(data, minutes):
    age = age_seconds(data)
    return age >= minutes * 60 if age is not None else None


def voltage_volts(data):
    """Blink reports battery voltage in hundredths of a volt."""
    raw = number(data.get("voltage"))
    return raw / 100 if raw is not None and raw > 0 else None


def last_reported(data, received_at):
    """Estimate report time from upstream age, not HA's poll timestamp."""
    age = age_seconds(data)
    if age is None:
        return None
    try:
        return (received_at - timedelta(seconds=age)).replace(microsecond=0)
    except (OverflowError, ValueError):
        return None


def system_counts(records):
    """Count confirmed states; unknown never counts as healthy."""
    return {
        "camera_count": len(records),
        "online_count": sum(c.get("online") is True for c in records),
        "offline_count": sum(c.get("online") is False for c in records),
        "unknown_connection_count": sum(type(c.get("online")) is not bool for c in records),
        "low_battery_count": sum(low_battery(c) is True for c in records),
        "unknown_battery_count": sum(low_battery(c) is None for c in records),
    }
