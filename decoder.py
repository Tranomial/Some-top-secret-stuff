"""Blind spread-spectrum extraction from stego WAV audio."""

import audio
import message
import prng
from encoder import CHIP_REPEAT, block_starts


def recover_bit(samples, start, spreading_factor):
    """Decide a bit using the sign of the correlation with its PRN chips."""
    chip_count = (spreading_factor + CHIP_REPEAT - 1) // CHIP_REPEAT
    # we count the number of chips needed since we know the block size based on the samples and we know every chip covers 8 samples
    chips = prng.lfsr(chip_count)
    # it starts from the same place it ended by
    correlation = 0.0
    # it's a value to help us to know whether this block is containing a bit of 1 or 0 by comparing the samples to the sequence we expect from the prng
    for chip_index, chip in enumerate(chips):
        chip_start = start + chip_index * CHIP_REPEAT
        chip_end = min(start + spreading_factor, chip_start + CHIP_REPEAT)
# we need to know which of these samples related to which chip
        for sample_index in range(chip_start, chip_end):
            correlation += samples[sample_index] * chip
    # we we take each sample and multiply it by its chip and then add the result to the correlation (we basically searching for the sequence that the encoder addedin the sound file)
    return 1 if correlation > 0 else 0
    # if the correlation is + then we consider the bit is 1, otherwise it's 0 
# so this functions basically counts the num of chips needed
# generates the chips using prng
# determine the samples related to each chip
# multiplies each sample to the chip related to and adds the result to the correlation and then decide whether this bit is 0 or 1
#
def decode(path="stego_audio.wav", key="my_secret_key", spreading_factor=8192):
    if spreading_factor <= 0:
        raise ValueError("Spreading factor must be positive")
    # we need to make sure that the spreading factor is larger than 0 since we can't get the bits if there are no enough samples for every bit
    samples, _ = audio.load_wav(path)
    samples = [x for row in samples for x in row]
    # it reads the sound as frames and channels

    header_bits = message.SYNC_BITS + message.LENGTH_BITS
    # the sync size is 16 bits and the length size is 16 bits but we don't know the message's length yet
    if len(samples) // spreading_factor < header_bits:
        raise ValueError("Audio is too short to contain a complete message header")
    # we make sure that the sound has enough amount of blocks since if it's smaller than 32 (16 + 16) from earlier we can't get the header comopletely

    starts = block_starts(len(samples), header_bits, key, spreading_factor)
    # using the same places the encoder used for the blocks of the secret key
    prng.setUpPrng(key)
    bits = []
    for bit_index in range(header_bits):
        bits.append(recover_bit(samples, starts[bit_index], spreading_factor))
    # now the first 16 bits presents sync and the next ones represent the length
    #
    sync = message.bytes_to_bits(message.SYNC_PATTERN.to_bytes(2, "big"))
    # we get the sync value we expect
    if bits[:message.SYNC_BITS] != sync:
        raise message.InvalidFrameError("Synchronization pattern not found")
    # we compare the first 16 bit with the sync patters that we expect to make sure we get the right value of the key
    payload_length = int.from_bytes(
        message.bits_to_bytes(bits[message.SYNC_BITS:header_bits]), "big"
    )
    # making the length to bytes to knwo the message size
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
