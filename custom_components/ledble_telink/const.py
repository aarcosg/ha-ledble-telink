"""Constants for LEDBLE Telink."""

DOMAIN = "ledble_telink"

WRITE_UUID = "0000ffe1-0000-1000-8000-00805f9b34fb"

# Idle time before the BLE link is released, so the phone app can still connect.
DISCONNECT_DELAY = 30

CMD_ON = bytes.fromhex("7e 04 04 01 00 ff ff 00 ef")
CMD_OFF = bytes.fromhex("7e 04 04 00 00 ff ff 00 ef")


def cmd_brightness(pct: int) -> bytes:
    return bytes([0x7E, 0x04, 0x01, pct, 0xFF, 0xFF, 0xFF, 0x00, 0xEF])


def cmd_speed(pct: int) -> bytes:
    return bytes([0x7E, 0x04, 0x02, pct, 0xFF, 0xFF, 0xFF, 0x00, 0xEF])


def cmd_effect(code: int) -> bytes:
    return bytes([0x7E, 0x05, 0x03, code, 0x03, 0xFF, 0xFF, 0x00, 0xEF])


def cmd_color(r: int, g: int, b: int) -> bytes:
    return bytes([0x7E, 0x07, 0x05, 0x03, r, g, b, 0x00, 0xEF])


# Names follow the official app's effect list.
EFFECTS: dict[str, int] = {
    "Estático rojo": 0x80,
    "Estático azul": 0x81,
    "Estático verde": 0x82,
    "Estático cian": 0x83,
    "Estático amarillo": 0x84,
    "Estático púrpura": 0x85,
    "Estático blanco": 0x86,
    "Transiciones tricolores": 0x87,
    "Rainbow salto": 0x88,
    "Gradiente de tres colores": 0x89,
    "Gradiente de siete colores": 0x8A,
    "Gradiente rojo": 0x8B,
    "Gradiente verde": 0x8C,
    "Gradiente azul": 0x8D,
    "Gradiente amarillo": 0x8E,
    "Gradiente cian": 0x8F,
    "Gradiente púrpura": 0x90,
    "Gradiente blanco": 0x91,
    "Gradiente rojo y verde": 0x92,
    "Gradiente rojo y azul": 0x93,
    "Gradiente verde y azul": 0x94,
    "Parpadeo siete colores": 0x95,
    "Parpadeo rojo": 0x96,
    "Parpadeo verde": 0x97,
    "Parpadeo azul": 0x98,
    "Parpadeo amarillo": 0x99,
    "Parpadeo cian": 0x9A,
    "Parpadeo púrpura": 0x9B,
    "Parpadeo blanco": 0x9C,
}
