"""
Message processing and framing for DSSS audio steganography.

Frame format:
    [16-bit sync][16-bit payload length][payload]

Payload:
    UTF-8 encoded text, maximum 128 bytes.

Bit order: MSB first.
Bipolar mapping: 0 -> -1, 1 -> +1.
"""

from dataclasses import dataclass
from typing import Sequence

MAX_MESSAGE_BYTES = 128

SYNC_PATTERN = 0b1010101010101010
SYNC_BITS = 16
LENGTH_BITS = 16

BITS_PER_BYTE = 8


class MessageError(ValueError):
    """Base exception for message processing errors."""


class MessageTooLongError(MessageError):
    """Raised when the message exceeds the maximum size."""


class InvalidFrameError(MessageError):
    """Raised when a frame is invalid or corrupted."""


@dataclass(frozen=True)
class MessageFrame:
    text: str
    payload: bytes
    bits: list[int]
    bipolar: list[int]


def bytes_to_bits(data: bytes) -> list[int]:
    """Convert bytes into bits, MSB first."""
    return [(byte >> shift) & 1 for byte in data for shift in range(7, -1, -1)]


def bits_to_bytes(bits: Sequence[int]) -> bytes:
    """Convert bits into bytes, MSB first."""
    if len(bits) % BITS_PER_BYTE != 0:
        raise MessageError("Bit count must be divisible by 8.")

    if any(bit not in (0, 1) for bit in bits):
        raise MessageError("Bits must contain only 0 and 1.")

    result = bytearray()

    for i in range(0, len(bits), BITS_PER_BYTE):
        value = 0

        for bit in bits[i : i + BITS_PER_BYTE]:
            value = (value << 1) | bit

        result.append(value)

    return bytes(result)


def bits_to_bipolar(bits: Sequence[int]) -> list[int]:
    """Map binary bits to bipolar values."""
    if any(bit not in (0, 1) for bit in bits):
        raise MessageError("Bits must contain only 0 and 1.")

    return [1 if bit else -1 for bit in bits]


def bipolar_to_bits(values: Sequence[int]) -> list[int]:
    """Recover binary bits from hard-decision bipolar values."""
    if any(value not in (-1, 1) for value in values):
        raise MessageError("Bipolar values must be -1 or +1.")

    return [1 if value == 1 else 0 for value in values]


def text_to_bits(text: str) -> list[int]:
    """Encode UTF-8 text into binary bits."""
    payload = text.encode("utf-8")

    if len(payload) > MAX_MESSAGE_BYTES:
        raise MessageTooLongError(
            f"Message is {len(payload)} bytes; maximum is {MAX_MESSAGE_BYTES} bytes."
        )

    return bytes_to_bits(payload)


def bits_to_text(bits: Sequence[int]) -> str:
    """Decode binary bits into UTF-8 text."""
    try:
        return bits_to_bytes(bits).decode("utf-8")
    except UnicodeDecodeError as exc:
        raise MessageError("Recovered payload is not valid UTF-8.") from exc


def create_frame(text: str) -> list[int]:
    """
    Build a complete binary frame.

    Returns:
        [sync bits][length bits][payload bits]
    """
    payload = text.encode("utf-8")

    if len(payload) > MAX_MESSAGE_BYTES:
        raise MessageTooLongError(
            f"Message is {len(payload)} bytes; maximum is {MAX_MESSAGE_BYTES} bytes."
        )

    sync = bytes_to_bits(SYNC_PATTERN.to_bytes(2, "big"))
    length = bytes_to_bits(len(payload).to_bytes(2, "big"))
    payload_bits = bytes_to_bits(payload)

    return sync + length + payload_bits


def parse_frame(bits: Sequence[int]) -> str:
    """
    Parse a complete binary frame and recover its text.

    The decoder must provide the frame starting at its sync pattern.
    """
    if any(bit not in (0, 1) for bit in bits):
        raise InvalidFrameError("Frame contains invalid binary values.")

    header_size = SYNC_BITS + LENGTH_BITS

    if len(bits) < header_size:
        raise InvalidFrameError("Frame is shorter than its header.")

    sync_bits = bytes_to_bits(SYNC_PATTERN.to_bytes(2, "big"))

    if list(bits[:SYNC_BITS]) != sync_bits:
        raise InvalidFrameError("Synchronization pattern not found.")

    length = int.from_bytes(bits_to_bytes(bits[SYNC_BITS:header_size]), "big")

    if length > MAX_MESSAGE_BYTES:
        raise InvalidFrameError("Payload exceeds the maximum size.")

    expected_size = header_size + length * BITS_PER_BYTE

    if len(bits) != expected_size:
        raise InvalidFrameError(f"Expected {expected_size} bits, received {len(bits)}.")

    payload_bits = bits[header_size:]

    return bits_to_text(payload_bits)


def encode_message(text: str) -> MessageFrame:
    """Convert text into a complete framed bipolar message."""
    payload = text.encode("utf-8")

    if len(payload) > MAX_MESSAGE_BYTES:
        raise MessageTooLongError(
            f"Message is {len(payload)} bytes; maximum is {MAX_MESSAGE_BYTES} bytes."
        )

    bits = create_frame(text)

    return MessageFrame(
        text=text,
        payload=payload,
        bits=bits,
        bipolar=bits_to_bipolar(bits),
    )


def decode_message(bipolar: Sequence[int]) -> str:
    """Recover a message from bipolar frame values."""
    bits = bipolar_to_bits(bipolar)
    return parse_frame(bits)
