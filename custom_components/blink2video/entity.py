import json
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.core import callback
from .const import DOMAIN


def identifier(entry, key):
    return json.dumps([entry.entry_id, *key], ensure_ascii=False, separators=(",", ":"))


class BlinkEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, entry, key, field, name):
        super().__init__(entry.runtime_data)
        self.entry = entry
        self.key = key
        self.field = field
        self._attr_name = name
        ident = identifier(entry, key)
        self._attr_unique_id = f"{ident}:{field}"
        device = self.coordinator.data.get(key, {})
        info = {"identifiers": {(DOMAIN, ident)}, "name": key[-1], "manufacturer": "Blink", "model": device.get("model") or device.get("module"), "sw_version": device.get("firmware")}
        if key[0] == "camera":
            info["via_device"] = (DOMAIN, identifier(entry, ("system", key[1])))
        self._attr_device_info = DeviceInfo(**info)

    @property
    def record(self):
        return self.coordinator.data.get(self.key, {})

    @property
    def available(self):
        return super().available and self.key in self.coordinator.data


def discover(entry, async_add_entities, factory):
    coordinator = entry.runtime_data
    seen = set()

    @callback
    def add_new():
        if not coordinator.last_update_success:
            return
        new = set(coordinator.data) - seen
        if new:
            seen.update(new)
            async_add_entities([entity for key in sorted(new) for entity in factory(entry, key)])
    add_new()
    entry.async_on_unload(coordinator.async_add_listener(add_new))
