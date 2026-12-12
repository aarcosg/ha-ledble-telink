"""Base entity for LEDBLE Telink."""

from __future__ import annotations

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from . import LedBleTelinkConfigEntry
from .const import DOMAIN


class LedBleTelinkEntity(Entity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry: LedBleTelinkConfigEntry, key: str | None) -> None:
        self._device = entry.runtime_data
        address = self._device.address
        self._attr_unique_id = address if key is None else f"{address}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, address)},
            connections={(dr.CONNECTION_BLUETOOTH, address)},
            name=entry.title,
            manufacturer="LEDBLE",
            model="Telink FFE0",
        )

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self._device.add_listener(self.async_write_ha_state))
