"""Command-line integration for encoding, blind decoding, and evaluation."""

import argparse
import json

import decoder
import encoder
import evaluation


def main():
    parser = argparse.ArgumentParser(description="Spread-spectrum audio steganography")
    parser.add_argument("--input", default="song.wav", help="Input 16-bit PCM WAV")
    parser.add_argument("--output", default="stego_audio.wav", help="Output stego WAV")
    parser.add_argument("--message", default="HI", help="Text to embed (up to 128 UTF-8 bytes)")
    parser.add_argument("--key", required=True, help="Shared secret key")
    parser.add_argument("--spreading-factor", type=int, default=encoder.DEFAULT_SPREADING_FACTOR)
    parser.add_argument("--alpha", type=float, default=encoder.DEFAULT_ALPHA)
    parser.add_argument("--skip-evaluation", action="store_true")
    args = parser.parse_args()

    encoder.encode(args.input, args.output, args.message, args.key,
                   args.spreading_factor, args.alpha)
    recovered = decoder.decode(args.output, args.key, args.spreading_factor)
    print(f"Recovered message: {recovered}")
    if recovered != args.message:
        raise SystemExit("Direct message recovery failed")

    if not args.skip_evaluation:
        report = evaluation.evaluate(args.input, args.output, args.message,
                                     args.key, args.spreading_factor)
        print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
