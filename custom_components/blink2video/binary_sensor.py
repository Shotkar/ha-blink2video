from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.const import EntityCategory
from .const import CONF_STALE, DEFAULT_STALE, DOMAIN, setting
from .entity import BlinkEntity, discover
from .model import low_battery, offline, stale


class BlinkBinary(BlinkEntity, BinarySensorEntity):
    def __init__(self, entry, key, field, name, device_class=None):
        super().__init__(entry, key, field, name)
        self._attr_device_class = device_class
        if field == "armed":
            self._attr_icon = "mdi:shield-home-outline"
        if field == "stale":
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self):
        data = self.record
        if self.field == "low_battery":
            return low_battery(data)
        if self.field == "offline":
            return offline(data)
        if self.field == "stale":
            return stale(data, setting(self.entry, CONF_STALE, DEFAULT_STALE))
        value = data.get(self.field)
        return value if type(value) is bool else None


class BridgeConnectivity(BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Connectivity"
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, entry):
        self.coordinator = entry.runtime_data
        self._attr_unique_id = entry.entry_id + ":bridge_connectivity"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry.entry_id + ":bridge")}, "name": "Blink2Video bridge"}

    @property
    def is_on(self):
        return self.coordinator.last_update_success

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.async_add_listener(self.async_write_ha_state))


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([BridgeConnectivity(entry)])
    def factory(entry, key):
        if key[0] == "system":
            return [BlinkBinary(entry, key, "armed", "Armed")]
        return [BlinkBinary(entry, key, "low_battery", "Battery low", BinarySensorDeviceClass.BATTERY),
                BlinkBinary(entry, key, "offline", "Camera offline", BinarySensorDeviceClass.PROBLEM),
                BlinkBinary(entry, key, "stale", "Reading stale", BinarySensorDeviceClass.PROBLEM),
                BlinkBinary(entry, key, "armed", "Armed")]
    discover(entry, async_add_entities, factory)
