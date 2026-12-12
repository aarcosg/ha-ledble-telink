"""Light entity for LEDBLE Telink."""

from __future__ import annotations

from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_EFFECT,
    ATTR_RGB_COLOR,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.const import STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import LedBleTelinkConfigEntry
from .const import (
    CMD_OFF,
    CMD_ON,
    DOMAIN,
    EFFECTS,
    cmd_brightness,
    cmd_color,
    cmd_effect,
)


def device_info(entry: LedBleTelinkConfigEntry) -> DeviceInfo:
    address = entry.runtime_data.address
    return DeviceInfo(
        identifiers={(DOMAIN, address)},
        connections={(dr.CONNECTION_BLUETOOTH, address)},
        name=entry.title,
        manufacturer="LEDBLE",
        model="Telink FFE0",
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LedBleTelinkConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([LedBleTelinkLight(entry)])


class LedBleTelinkLight(LightEntity, RestoreEntity):
    """The controller cannot report its state, so it is assumed and restored."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_assumed_state = True
    _attr_color_mode = ColorMode.RGB
    _attr_supported_color_modes = {ColorMode.RGB}
    _attr_supported_features = LightEntityFeature.EFFECT
    _attr_effect_list = list(EFFECTS)

    def __init__(self, entry: LedBleTelinkConfigEntry) -> None:
        self._device = entry.runtime_data
        self._attr_unique_id = self._device.address
        self._attr_device_info = device_info(entry)
        self._attr_is_on = False
        self._attr_brightness = 255
        self._attr_rgb_color = (255, 255, 255)
        self._attr_effect = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is None:
            return
        self._attr_is_on = last.state == STATE_ON
        self._attr_brightness = last.attributes.get(ATTR_BRIGHTNESS) or 255
        if rgb := last.attributes.get(ATTR_RGB_COLOR):
            self._attr_rgb_color = tuple(rgb)
        if (effect := last.attributes.get(ATTR_EFFECT)) in EFFECTS:
            self._attr_effect = effect

    async def async_turn_on(self, **kwargs: Any) -> None:
        commands = [CMD_ON]
        if ATTR_RGB_COLOR in kwargs:
            self._attr_rgb_color = kwargs[ATTR_RGB_COLOR]
            self._attr_effect = None
            commands.append(cmd_color(*self._attr_rgb_color))
        if ATTR_EFFECT in kwargs and kwargs[ATTR_EFFECT] in EFFECTS:
            self._attr_effect = kwargs[ATTR_EFFECT]
            commands.append(cmd_effect(EFFECTS[self._attr_effect]))
        if ATTR_BRIGHTNESS in kwargs:
            self._attr_brightness = kwargs[ATTR_BRIGHTNESS]
            commands.append(cmd_brightness(round(self._attr_brightness * 100 / 255)))
        await self._device.send(*commands)
        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._device.send(CMD_OFF)
        self._attr_is_on = False
        self.async_write_ha_state()
