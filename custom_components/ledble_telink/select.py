"""Mode selector for LEDBLE Telink."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import LedBleTelinkConfigEntry
from .const import EFFECTS
from .entity import LedBleTelinkEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LedBleTelinkConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([LedBleTelinkMode(entry)])


class LedBleTelinkMode(LedBleTelinkEntity, SelectEntity):
    """Same effects as the light, as a dropdown. Selecting one turns the light on."""

    _attr_translation_key = "mode"
    _attr_options = list(EFFECTS)

    def __init__(self, entry: LedBleTelinkConfigEntry) -> None:
        super().__init__(entry, "mode")

    @property
    def current_option(self) -> str | None:
        return self._device.state.effect

    async def async_select_option(self, option: str) -> None:
        await self._device.turn_on(effect=option)
