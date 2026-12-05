from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.const import UnitOfTemperature, UnitOfTime, UnitOfElectricPotential, EntityCategory
from .entity import BlinkEntity, discover
from .model import number, age_seconds, voltage_volts

CAMERA = {
    "battery": ("Battery condition", None, None),
    "battery_signal": ("Battery signal", None, None),
    "voltage": ("Battery voltage raw", None, None),
    "voltage_v": ("Battery voltage", SensorDeviceClass.VOLTAGE, UnitOfElectricPotential.VOLT),
    "temperature_c": ("Temperature", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    "wifi": ("Wi-Fi signal", None, None),
    "status": ("Reported status", None, None),
    "age_seconds": ("Reading age", SensorDeviceClass.DURATION, UnitOfTime.SECONDS),
}


class BlinkSensor(BlinkEntity, SensorEntity):
    def __init__(self, entry, key, field, name, device_class, unit):
        super().__init__(entry, key, field, name)
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = unit
        if field == "voltage_v":
            self._attr_state_class = SensorStateClass.MEASUREMENT
            self._attr_suggested_display_precision = 2
        if field not in ("battery", "temperature_c", "voltage_v"):
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        if self.field == "voltage_v":
            return voltage_volts(self.record)
        if self.field == "age_seconds":
            age = age_seconds(self.record)
            return round(age) if age is not None else None
        value = self.record.get(self.field)
        if self.field in ("battery", "status"):
            return value if isinstance(value, str) else None
        return number(value)


async def async_setup_entry(hass, entry, async_add_entities):
    def factory(entry, key):
        if key[0] == "camera":
            return [BlinkSensor(entry, key, field, *desc) for field, desc in CAMERA.items()]
        return []
    discover(entry, async_add_entities, factory)
