DOMAIN = "faber_itc"
DEFAULT_PORT = 58779
UDP_PORT = 59779
CONF_HOST = "host"
CONF_NAME = "name"
CONF_SENDER_ID = "sender_id"
CONF_ZERO_IS_OFF = "zero_is_off"
DEFAULT_ZERO_IS_OFF = True  # 0 % turns the fireplace off (electric-safe default)

# Protocol Markers
MAGIC_START = b"\xA1\xA2\xA3\xA4"
MAGIC_END = b"\xFA\xFB\xFC\xFD"
UDP_MAGIC_START = b"\xAA\xAA\xAA\xAA\xFA\xBE\xFA\xBE"
UDP_MAGIC_END = b"\xFA\xBE\xFA\xBE"
PROTO_HEADER = b"\x00\xFA\x00\x02"
SENDER_ID = b"\x00\x00\x7D\xED"

# Opcodes (Base)
OP_IDENTIFY = 0x0020
OP_INFO_410 = 0x0410
OP_INFO_420 = 0x0420
OP_INFO_1010 = 0x1010
OP_STATUS = 0x1030
OP_CONTROL = 0x1040
OP_HEARTBEAT = 0x1080

# Device States
STATE_OFF = 0x00
STATE_ON = 0x01
STATE_IGNITING = 0x04
STATE_SHUTTING_DOWN = 0x05

# Burner Width
WIDTH_NARROW = 0x32
WIDTH_WIDE = 0x64

# Intensity Levels
INTENSITY_LEVELS = {
    0: 0x00,
    1: 0x19,
    2: 0x32,
    3: 0x4B,
    4: 0x64
}

# Presets
PRESET_NARROW = "narrow"
PRESET_WIDE = "wide"
