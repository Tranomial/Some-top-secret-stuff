
"""Extended end-to-end tests for audio steganography."""
# =================================================================
#                      FINAL REPORT
# =================================================================
# Total tests:       1632
# Passed:            1457
# Failed:            175
# Exact success:     89.28%
# Average accuracy:  94.62%
# =================================================================
#
# ACCURACY BY CONFIGURATION
# SF= 4096 ALPHA=0.040 Accuracy= 99.82% Exact=90/96
# SF= 4096 ALPHA=0.060 Accuracy=100.00% Exact=96/96
# SF= 4096 ALPHA=0.080 Accuracy=100.00% Exact=96/96
# SF= 8192 ALPHA=0.020 Accuracy= 89.81% Exact=43/96
# SF= 8192 ALPHA=0.025 Accuracy= 99.70% Exact=80/96
# SF= 8192 ALPHA=0.030 Accuracy=100.00% Exact=96/96
# SF= 8192 ALPHA=0.035 Accuracy=100.00% Exact=96/96
# SF= 8192 ALPHA=0.040 Accuracy=100.00% Exact=96/96
# SF= 8192 ALPHA=0.045 Accuracy=100.00% Exact=96/96
# SF= 8192 ALPHA=0.050 Accuracy=100.00% Exact=96/96
# SF=16384 ALPHA=0.015 Accuracy= 94.25% Exact=70/96
# SF=16384 ALPHA=0.020 Accuracy=100.00% Exact=96/96
# SF=16384 ALPHA=0.025 Accuracy=100.00% Exact=96/96
# SF=16384 ALPHA=0.030 Accuracy=100.00% Exact=96/96
# SF=32768 ALPHA=0.015 Accuracy= 74.95% Exact=70/96
# SF=32768 ALPHA=0.020 Accuracy= 75.00% Exact=72/96
# SF=32768 ALPHA=0.030 Accuracy= 75.00% Exact=72/96
# =================================================================
import argparse
import tempfile
from pathlib import Path

import encoder
import decoder

MESSAGES = [
    # Very short
    "A",
    "HI",
    "OK",
    "1234567890",

    # Short
    "Hello World!",
    "Testing audio steganography.",
    "The quick brown fox jumps over the lazy dog.",

    # Medium
    "Spread spectrum steganography hides signals inside audio files.",
    "Testing punctuation: !@#$%^&*()_+-=[]{}:;,.?",
    "Numbers and symbols: 1234567890 ABC xyz !@#$%",

    # Longer
    "Audio steganography uses signal processing to hide secret messages.",
    "The message is distributed across many samples to improve robustness.",
    "This is an experiment to measure encoding and decoding reliability.",

    # UTF-8
    "café résumé naïve",
    "こんにちは",
    "Testing UTF-8: café and naïve.",
]

KEYS = [
    "secret",
    "Nebula_7x!Audio#92_Kappa",
    "audio-stego-test-2026",
    "spread-spectrum-key",
    "a-longer-random-test-key-92831",
]

CONFIGURATIONS = [
    # Spreading factor: 4096
    {"spreading_factor": 4096, "alpha": 0.04},
    {"spreading_factor": 4096, "alpha": 0.06},
    {"spreading_factor": 4096, "alpha": 0.08},

    # Spreading factor: 8192
    {"spreading_factor": 8192, "alpha": 0.020},
    {"spreading_factor": 8192, "alpha": 0.025},
    {"spreading_factor": 8192, "alpha": 0.030},
    {"spreading_factor": 8192, "alpha": 0.035},
    {"spreading_factor": 8192, "alpha": 0.040},
    {"spreading_factor": 8192, "alpha": 0.045},
    {"spreading_factor": 8192, "alpha": 0.050},

    # Spreading factor: 16384
    {"spreading_factor": 16384, "alpha": 0.015},
    {"spreading_factor": 16384, "alpha": 0.020},
    {"spreading_factor": 16384, "alpha": 0.025},
    {"spreading_factor": 16384, "alpha": 0.030},

    # Spreading factor: 32768
    {"spreading_factor": 32768, "alpha": 0.015},
    {"spreading_factor": 32768, "alpha": 0.020},
    {"spreading_factor": 32768, "alpha": 0.030},
]


def calculate_accuracy(expected, actual):
    """Calculate byte-level accuracy."""

    expected = expected.encode("utf-8")
    actual = actual.encode("utf-8")

    total = max(len(expected), len(actual))

    if total == 0:
        return 100.0

    correct = sum(
        a == b
        for a, b in zip(expected, actual)
    )

    return correct / total * 100


def run_test(input_path, output_path, text, key, config):
    """Run one complete encode/decode test."""

    try:
        encoder.encode(
            input_path,
            output_path,
            text,
            key,
            config["spreading_factor"],
            config["alpha"],
        )

        recovered = decoder.decode(
            output_path,
            key,
            config["spreading_factor"],
        )

        accuracy = calculate_accuracy(text, recovered)

        return {
            "passed": text == recovered,
            "accuracy": accuracy,
            "expected": text,
            "recovered": recovered,
            "error": None,
        }

    except Exception as exc:
        return {
            "passed": False,
            "accuracy": 0.0,
            "expected": text,
            "recovered": None,
            "error": str(exc),
        }


def test_block_placement():
    """Verify deterministic and unique block placement."""

    starts1 = encoder.block_starts(
        1_000_000,
        50,
        "secret",
        8192,
    )

    starts2 = encoder.block_starts(
        1_000_000,
        50,
        "secret",
        8192,
    )

    assert starts1 == starts2
    assert len(set(starts1)) == 50
    assert all(start >= 0 for start in starts1)
    assert all(start + 8192 <= 1_000_000 for start in starts1)

    print("PASS: block placement is deterministic and unique")


def test_invalid_parameters():
    """Verify encoder rejects invalid parameters."""

    invalid_cases = [
        {"spreading_factor": 0, "alpha": 0.02},
        {"spreading_factor": 4, "alpha": 0.02},
        {"spreading_factor": 8192, "alpha": 0},
        {"spreading_factor": 8192, "alpha": -0.1},
    ]

    for config in invalid_cases:
        try:
            encoder.encode(
                "unused.wav",
                "unused_output.wav",
                "HI",
                "secret",
                config["spreading_factor"],
                config["alpha"],
            )
        except ValueError:
            continue

        raise AssertionError(
            f"Invalid parameters were accepted: {config}"
        )

    print("PASS: invalid parameters are rejected")


def main():
    parser = argparse.ArgumentParser(
        description="Extended steganography testing"
    )

    parser.add_argument("--input", default="song.wav")
    parser.add_argument("--key", default="secret")

    args = parser.parse_args()

    if not Path(args.input).exists():
        parser.error(f"Input file not found: {args.input}")

    print("=" * 65)
    print("       SPREAD-SPECTRUM STEGANOGRAPHY TEST SUITE")
    print("=" * 65)

    test_block_placement()
    test_invalid_parameters()

    results = []

    with tempfile.TemporaryDirectory() as temp_dir:

        for message_index, text in enumerate(MESSAGES):
            if len(text.encode("utf-8")) > 128:
                print(f"SKIP: Message exceeds 128 bytes: {text[:30]}")
                continue

            for key in [args.key, *KEYS]:
                for config in CONFIGURATIONS:

                    output_path = (
                        Path(temp_dir)
                        / f"test_{len(results)}.wav"
                    )

                    result = run_test(
                        args.input,
                        output_path,
                        text,
                        key,
                        config,
                    )

                    result["config"] = config
                    result["message"] = text
                    results.append(result)

                    status = "PASS" if result["passed"] else "FAIL"

                    print(
                        f"[{status}] "
                        f"SF={config['spreading_factor']} "
                        f"ALPHA={config['alpha']} "
                        f"Accuracy={result['accuracy']:.2f}%"
                    )

                    if result["error"]:
                        print(f"       Error: {result['error']}")
                    elif not result["passed"]:
                        print(f"       Expected: {text}")
                        print(f"       Recovered: {result['recovered']}")

    # Final report
    passed = sum(r["passed"] for r in results)
    failed = len(results) - passed

    average_accuracy = (
        sum(r["accuracy"] for r in results) / len(results)
        if results else 0
    )

    print("\n" + "=" * 65)
    print("                     FINAL REPORT")
    print("=" * 65)

    print(f"Total tests:       {len(results)}")
    print(f"Passed:            {passed}")
    print(f"Failed:            {failed}")
    print(f"Exact success:     {passed / len(results) * 100:.2f}%"
          if results else "Exact success:     N/A")
    print(f"Average accuracy:  {average_accuracy:.2f}%")

    print("=" * 65)

    # Accuracy grouped by configuration
    print("\nACCURACY BY CONFIGURATION")

    for config in CONFIGURATIONS:
        matching = [
            r for r in results
            if r["config"] == config
        ]

        if not matching:
            continue

        accuracy = sum(r["accuracy"] for r in matching) / len(matching)
        exact = sum(r["passed"] for r in matching)

        print(
            f"SF={config['spreading_factor']:5} "
            f"ALPHA={config['alpha']:.3f} "
            f"Accuracy={accuracy:6.2f}% "
            f"Exact={exact}/{len(matching)}"
        )

    print("=" * 65)


if __name__ == "__main__":
    main()
