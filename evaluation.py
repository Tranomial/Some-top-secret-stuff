"""Quality and robustness measurements for the spread-spectrum system."""

import math
import shutil
import subprocess
import sys
import tempfile
import utils
from pathlib import Path

import audio
import decoder
import message


def calculate_snr(original, modified):
    """Calculate SNR in dB using the original and added-noise sample energy."""
    if len(original) != len(modified):
        raise ValueError("Audio arrays must have the same length")
    signal_energy = sum(float(sample) ** 2 for sample in original)
    noise_energy = sum((float(a) - float(b)) ** 2 for a, b in zip(original, modified))
    if noise_energy == 0:
        return math.inf
    if signal_energy == 0:
        return -math.inf
    return 10.0 * math.log10(signal_energy / noise_energy)


def calculate_ber(expected_bits, recovered_bits):
    if len(expected_bits) != len(recovered_bits):
        raise ValueError("Bit sequences must have the same length")
    if not expected_bits:
        return 0.0
    errors = sum(a != b for a, b in zip(expected_bits, recovered_bits))
    return errors / len(expected_bits)


def low_pass_15khz(samples, sample_rate):
    """Apply a second-order Butterworth low-pass using a hand-coded biquad."""
    cutoff = 15000.0
    if sample_rate <= 2 * cutoff:
        raise ValueError("Sample rate must be above 30 kHz for a 15 kHz low-pass")
    omega = 2.0 * math.pi * cutoff / sample_rate
    cosine = math.cos(omega)
    alpha = math.sin(omega) / math.sqrt(2.0)
    a0 = 1.0 + alpha
    b0 = ((1.0 - cosine) / 2.0) / a0
    b1 = (1.0 - cosine) / a0
    b2 = b0
    a1 = (-2.0 * cosine) / a0
    a2 = (1.0 - alpha) / a0

    output = samples.copy()
    x1 = x2 = y1 = y2 = 0.0
    for index, value in enumerate(samples):
        x0 = float(value)
        y0 = b0 * x0 + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        output[index] = y0
        x2, x1 = x1, x0
        y2, y1 = y1, y0
    return output


def evaluate(original_path, stego_path, expected_text, key,
             spreading_factor=8192):
    original, rate = audio.load_wav(original_path)
    stego, stego_rate = audio.load_wav(stego_path)
    if rate != stego_rate:
        raise ValueError("Original and stego WAV formats do not match")

    expected_bits = message.create_frame(expected_text)
    flattened_original = [x for row in original for x in row]
    flattened_stego = [x for row in stego for x in row]
    result = {
        "snr_db": calculate_snr(flattened_original, flattened_stego),
        "direct_recovery": decoder.decode(stego_path, key, spreading_factor),
    }

    filtered = [list(row) for row in stego]

    shape = (len(stego), len(stego[0]))

    for channel in range(shape[1]):
        channel_data = [row[channel] for row in stego]
        filtered_data = low_pass_15khz(channel_data, rate)

        for i in range(shape[0]):
            filtered[i][channel] = filtered_data[i]
    with tempfile.TemporaryDirectory() as temporary_directory:
        filtered_path = Path(temporary_directory) / "filtered.wav"
        audio.save_wav(filtered_path, filtered, rate)
        filtered_text = decoder.decode(filtered_path, key, spreading_factor)
        recovered = message.create_frame(filtered_text)
        result["low_pass_15khz_ber"] = calculate_ber(expected_bits, recovered)

        is_pyinstaller = getattr(sys, "frozen", False)

        ffmpeg = utils.get_ffmpeg_path() if is_pyinstaller else shutil.which("ffmpeg")
        if ffmpeg:
            mp3_path = Path(temporary_directory) / "compressed.mp3"
            roundtrip_path = Path(temporary_directory) / "roundtrip.wav"
            subprocess.run(
                [ffmpeg, "-y", "-v", "error", "-i", str(stego_path),
                 "-b:a", "128k", str(mp3_path)], check=True
            )
            subprocess.run(
                [ffmpeg, "-y", "-v", "error", "-i", str(mp3_path),
                 "-acodec", "pcm_s16le", str(roundtrip_path)], check=True
            )
            mp3_text = decoder.decode(roundtrip_path, key, spreading_factor)
            result["mp3_128kbps_ber"] = calculate_ber(
                expected_bits, message.create_frame(mp3_text)
            )
            result["mp3_status"] = "tested"
        else:
            result["mp3_128kbps_ber"] = None
            result["mp3_status"] = "not tested: ffmpeg is not installed"

    result["meets_snr_target"] = result["snr_db"] > 35.0
    result["meets_low_pass_ber_target"] = result["low_pass_15khz_ber"] < 0.01
    result["meets_mp3_ber_target"] = (
        result["mp3_128kbps_ber"] is not None
        and result["mp3_128kbps_ber"] < 0.01
    )
    return result
