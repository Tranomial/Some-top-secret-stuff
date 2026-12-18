"""Spread-spectrum message embedding for 16-bit PCM WAV files."""

import audio
import message
import prng

DEFAULT_SPREADING_FACTOR = 8192 # audio samples allocated to each message bit
DEFAULT_ALPHA = 0.040
CHIP_REPEAT = 8


def block_starts(sample_count, bit_count, key, spreading_factor):
    """Choose repeatable, key-shuffled non-overlapping blocks across the audio."""
    slot_count = sample_count // spreading_factor
    if bit_count > slot_count:
        raise ValueError(
            f"Audio is too short: need {bit_count} blocks of {spreading_factor} samples, "
            f"found {slot_count} blocks"
        )

    prng.setUpPrng(key + ":placement")
    width = max(1, slot_count.bit_length())
    selected = set()
    starts = []
    for _ in range(bit_count):
        value = 0
        for chip in prng.lfsr(width):
            value = (value << 1) | (1 if chip == 1 else 0)
        slot = value % slot_count
        while slot in selected:
            slot = (slot + 1) % slot_count
        selected.add(slot)
        starts.append(slot * spreading_factor)
    return starts


def encode(input_path, output_path, text, key, spreading_factor=DEFAULT_SPREADING_FACTOR,
           alpha=DEFAULT_ALPHA):
    if spreading_factor <= 0:
        raise ValueError("Spreading factor must be positive")
    if alpha <= 0:
        raise ValueError("Embedding strength must be positive")
    if spreading_factor < CHIP_REPEAT:
        raise ValueError(f"Spreading factor must be at least {CHIP_REPEAT}")

    bits = message.create_frame(text)
    samples, rate = audio.load_wav(input_path)
    flattened = [x for row in samples for x in row]
    starts = block_starts(len(flattened), len(bits), key, spreading_factor)
    prng.setUpPrng(key)
    modified = flattened.copy()
    for bit_index, bit in enumerate(bits):
        start = starts[bit_index]
        chip_count = (spreading_factor + CHIP_REPEAT - 1) // CHIP_REPEAT
        chips = prng.lfsr(chip_count)
        polarity = 1 if bit else -1
        for chip_index, chip in enumerate(chips):
            chip_start = start + chip_index * CHIP_REPEAT
            chip_end = min(start + spreading_factor, chip_start + CHIP_REPEAT)
            for sample_index in range(chip_start, chip_end):
                modified[sample_index] += alpha * polarity * chip
    rows = len(samples)
    cols = len(samples[0]) if samples else 0

    reshaped = [
        modified[i * cols:(i + 1) * cols]
        for i in range(rows)
    ]
    audio.save_wav(output_path, reshaped, rate)
    return bits

def reshape(data: list[float], rows: int) -> list[list[float]]:
    if rows <= 0 or len(data) % rows != 0:
        raise ValueError("Invalid reshape dimensions")

    cols = len(data) // rows

    return [
        data[i * cols:(i + 1) * cols]
        for i in range(rows)
    ]
