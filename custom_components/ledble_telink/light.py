"""Light entity for LEDBLE Telink."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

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
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, entity_platform
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import LedBleTelinkConfigEntry
from .const import EFFECTS
from .entity import LedBleTelinkEntity

SERVICE_SEND_COMMAND = "send_command"
ATTR_COMMAND = "command"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LedBleTelinkConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([LedBleTelinkLight(entry)])
    entity_platform.async_get_current_platform().async_register_entity_service(
        SERVICE_SEND_COMMAND,
        {vol.Required(ATTR_COMMAND): cv.string},
        "async_send_command",
    )


class LedBleTelinkLight(LedBleTelinkEntity, LightEntity, RestoreEntity):
    _attr_name = None
    _attr_translation_key = "led"
    _attr_assumed_state = True
    _attr_color_mode = ColorMode.RGB
    _attr_supported_color_modes = {ColorMode.RGB}
    _attr_supported_features = LightEntityFeature.EFFECT
    _attr_effect_list = list(EFFECTS)

    def __init__(self, entry: LedBleTelinkConfigEntry) -> None:
        super().__init__(entry, None)

    @property
    def is_on(self) -> bool:
        return self._device.state.is_on

    @property
    def brightness(self) -> int:
        return self._device.state.brightness

    @property
    def rgb_color(self) -> tuple[int, int, int]:
        return self._device.state.rgb

    @property
    def effect(self) -> str | None:
        return self._device.state.effect

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is None:
            return
        state = self._device.state
        state.is_on = last.state == STATE_ON
        state.brightness = last.attributes.get(ATTR_BRIGHTNESS) or state.brightness
        if rgb := last.attributes.get(ATTR_RGB_COLOR):
            state.rgb = tuple(rgb)
        if (effect := last.attributes.get(ATTR_EFFECT)) in EFFECTS:
            state.effect = effect

    async def async_turn_on(self, **kwargs: Any) -> None:
        effect = kwargs.get(ATTR_EFFECT)
        if effect is not None and effect not in EFFECTS:
            raise ServiceValidationError(f"Unknown effect: {effect}")
        await self._device.turn_on(
            brightness=kwargs.get(ATTR_BRIGHTNESS),
            rgb=kwargs.get(ATTR_RGB_COLOR),
            effect=effect,
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._device.turn_off()

    async def async_send_command(self, command: str) -> None:
        """Send raw bytes, e.g. "7e 04 04 01 00 ff ff 00 ef"."""
        try:
            payload = bytes.fromhex(command)
        except ValueError as err:
            raise ServiceValidationError(f"Not a hex string: {command}") from err
        await self._device.send(payload)
