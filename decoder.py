"""Blind spread-spectrum extraction from stego WAV audio."""

import audio
import message
import prng
from encoder import CHIP_REPEAT, block_starts


def recover_bit(samples, start, spreading_factor):
    """Decide a bit using the sign of the correlation with its PRN chips."""
    chip_count = (spreading_factor + CHIP_REPEAT - 1) // CHIP_REPEAT
    chips = prng.lfsr(chip_count)
    correlation = 0.0
    for chip_index, chip in enumerate(chips):
        chip_start = start + chip_index * CHIP_REPEAT
        chip_end = min(start + spreading_factor, chip_start + CHIP_REPEAT)
        for sample_index in range(chip_start, chip_end):
            correlation += samples[sample_index] * chip
    return 1 if correlation > 0 else 0


def decode(path="stego_audio.wav", key="my_secret_key", spreading_factor=8192):
    if spreading_factor <= 0:
        raise ValueError("Spreading factor must be positive")
    samples, _ = audio.load_wav(path)
    samples = [x for row in samples for x in row]

    header_bits = message.SYNC_BITS + message.LENGTH_BITS
    if len(samples) // spreading_factor < header_bits:
        raise ValueError("Audio is too short to contain a complete message header")

    starts = block_starts(len(samples), header_bits, key, spreading_factor)
    prng.setUpPrng(key)
    bits = []
    for bit_index in range(header_bits):
        bits.append(recover_bit(samples, starts[bit_index], spreading_factor))

    sync = message.bytes_to_bits(message.SYNC_PATTERN.to_bytes(2, "big"))
    if bits[:message.SYNC_BITS] != sync:
        raise message.InvalidFrameError("Synchronization pattern not found")

    payload_length = int.from_bytes(
        message.bits_to_bytes(bits[message.SYNC_BITS:header_bits]), "big"
    )
    if payload_length > message.MAX_MESSAGE_BYTES:
        raise message.InvalidFrameError("Payload exceeds the maximum size")

    total_bits = header_bits + payload_length * message.BITS_PER_BYTE
    starts = block_starts(len(samples), total_bits, key, spreading_factor)
    prng.setUpPrng(key)
    chip_count = (spreading_factor + CHIP_REPEAT - 1) // CHIP_REPEAT
    prng.lfsr(header_bits * chip_count)

    for bit_index in range(header_bits, total_bits):
        bits.append(recover_bit(samples, starts[bit_index], spreading_factor))
    return message.parse_frame(bits)
