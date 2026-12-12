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


# Keys are translated in strings.json; order follows the official app.
EFFECTS: dict[str, int] = {
    "static_red": 0x80,
    "static_blue": 0x81,
    "static_green": 0x82,
    "static_cyan": 0x83,
    "static_yellow": 0x84,
    "static_purple": 0x85,
    "static_white": 0x86,
    "jump_three_colors": 0x87,
    "jump_seven_colors": 0x88,
    "fade_three_colors": 0x89,
    "fade_seven_colors": 0x8A,
    "fade_red": 0x8B,
    "fade_green": 0x8C,
    "fade_blue": 0x8D,
    "fade_yellow": 0x8E,
    "fade_cyan": 0x8F,
    "fade_purple": 0x90,
    "fade_white": 0x91,
    "fade_red_green": 0x92,
    "fade_red_blue": 0x93,
    "fade_green_blue": 0x94,
    "blink_seven_colors": 0x95,
    "blink_red": 0x96,
    "blink_green": 0x97,
    "blink_blue": 0x98,
    "blink_yellow": 0x99,
    "blink_cyan": 0x9A,
    "blink_purple": 0x9B,
    "blink_white": 0x9C,
}
