"""Effect speed for LEDBLE Telink."""

from __future__ import annotations

from homeassistant.components.number import NumberMode, RestoreNumber
from homeassistant.const import EntityCategory, PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import LedBleTelinkConfigEntry
from .const import cmd_speed
from .light import device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LedBleTelinkConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([LedBleTelinkSpeed(entry)])


class LedBleTelinkSpeed(RestoreNumber):
    _attr_has_entity_name = True
    _attr_translation_key = "effect_speed"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER

    def __init__(self, entry: LedBleTelinkConfigEntry) -> None:
        self._device = entry.runtime_data
        self._attr_unique_id = f"{self._device.address}_effect_speed"
        self._attr_device_info = device_info(entry)
        self._attr_native_value = 50

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_number_data()) and last.native_value is not None:
            self._attr_native_value = last.native_value

    async def async_set_native_value(self, value: float) -> None:
        await self._device.send(cmd_speed(int(value)))
        self._attr_native_value = value
        self.async_write_ha_state()
