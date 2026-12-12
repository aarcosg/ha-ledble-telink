"""BLE link to an LEDBLE controller with a Telink chip."""

from __future__ import annotations

import asyncio
import logging

from bleak.backends.device import BLEDevice
from bleak.exc import BleakError
from bleak_retry_connector import (
    BleakClientWithServiceCache,
    establish_connection,
)

from homeassistant.core import HomeAssistant, callback

from .const import DISCONNECT_DELAY, WRITE_UUID

_LOGGER = logging.getLogger(__name__)


class LedBleTelink:
    """Connects on demand, writes commands and drops the link when idle."""

    def __init__(self, hass: HomeAssistant, ble_device: BLEDevice) -> None:
        self._hass = hass
        self._ble_device = ble_device
        self._client: BleakClientWithServiceCache | None = None
        self._lock = asyncio.Lock()
        self._idle_handle: asyncio.TimerHandle | None = None

    @property
    def address(self) -> str:
        return self._ble_device.address

    @callback
    def set_ble_device(self, ble_device: BLEDevice) -> None:
        self._ble_device = ble_device

    async def send(self, *commands: bytes) -> None:
        """Write commands in order, reconnecting once if the link dropped."""
        async with self._lock:
            for attempt in (1, 2):
                try:
                    client = await self._ensure_connected()
                    for cmd in commands:
                        _LOGGER.debug("%s: sending %s", self.address, cmd.hex(" "))
                        await client.write_gatt_char(WRITE_UUID, cmd, response=False)
                        # The controller drops bytes sent back to back.
                        await asyncio.sleep(0.1)
                    break
                except BleakError as err:
                    _LOGGER.debug("%s: write failed (%s), attempt %s", self.address, err, attempt)
                    await self._disconnect()
                    if attempt == 2:
                        raise
            self._schedule_idle_disconnect()

    async def _ensure_connected(self) -> BleakClientWithServiceCache:
        if self._client and self._client.is_connected:
            return self._client
        _LOGGER.debug("%s: connecting", self.address)
        self._client = await establish_connection(
            BleakClientWithServiceCache,
            self._ble_device,
            self._ble_device.name or self.address,
            disconnected_callback=self._on_disconnect,
            max_attempts=4,
            ble_device_callback=lambda: self._ble_device,
        )
        return self._client

    def _on_disconnect(self, _client) -> None:
        _LOGGER.debug("%s: disconnected", self.address)
        self._client = None

    def _schedule_idle_disconnect(self) -> None:
        if self._idle_handle:
            self._idle_handle.cancel()
        self._idle_handle = self._hass.loop.call_later(
            DISCONNECT_DELAY,
            lambda: self._hass.async_create_task(self._idle_disconnect()),
        )

    async def _idle_disconnect(self) -> None:
        async with self._lock:
            await self._disconnect()

    async def _disconnect(self) -> None:
        client, self._client = self._client, None
        if client and client.is_connected:
            await client.disconnect()

    async def stop(self) -> None:
        if self._idle_handle:
            self._idle_handle.cancel()
            self._idle_handle = None
        await self._disconnect()
