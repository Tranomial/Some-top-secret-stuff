"""CLI for spread-spectrum audio steganography."""

import argparse
import json

import decoder
import encoder
# import evaluation


def encode_command(args):
    encoder.encode(
        args.input,
        args.output,
        args.message,
        args.key,
        args.spreading_factor,
        args.alpha,
    )

    print(f"Encoded audio saved to: {args.output}")

    # if not args.skip_evaluation:
    #     report = evaluation.evaluate(
    #         args.input,
    #         args.output,
    #         args.message,
    #         args.key,
    #         args.spreading_factor,
    #     )
    #     print(json.dumps(report, indent=2, ensure_ascii=False))


def decode_command(args):
    recovered = decoder.decode(
        args.input,
        args.key,
        args.spreading_factor,
    )

    print(f"Recovered message: {recovered}")


def main():
    parser = argparse.ArgumentParser(
        description="Spread-spectrum audio steganography"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # Encode
    encode_parser = subparsers.add_parser(
        "encode",
        help="Embed a message into an audio file",
    )

    encode_parser.add_argument(
        "--input",
        default="song.wav",
        help="Input 16-bit PCM WAV",
    )
    encode_parser.add_argument(
        "--output",
        default="stego_audio.wav",
        help="Output stego WAV",
    )
    encode_parser.add_argument(
        "--message",
        default="HI",
        help="Text to embed (up to 128 UTF-8 bytes)",
    )
    encode_parser.add_argument(
        "--key",
        default="Nebula_7x!Audio#92_Kappa",
        help="Shared secret key",
    )
    encode_parser.add_argument(
        "--spreading-factor",
        type=int,
        default=encoder.DEFAULT_SPREADING_FACTOR,
    )
    encode_parser.add_argument(
        "--alpha",
        type=float,
        default=encoder.DEFAULT_ALPHA,
    )
    encode_parser.add_argument(
        "--skip-evaluation",
        action="store_true",
    )
    encode_parser.set_defaults(func=encode_command)

    # Decode
    decode_parser = subparsers.add_parser(
        "decode",
        help="Extract a message from an audio file",
    )

    decode_parser.add_argument(
        "--input",
        required=True,
        help="Input stego WAV",
    )
    decode_parser.add_argument(
        "--key",
        default="Nebula_7x!Audio#92_Kappa",
        help="Shared secret key",
    )
    decode_parser.add_argument(
        "--spreading-factor",
        type=int,
        default=encoder.DEFAULT_SPREADING_FACTOR,
    )
    decode_parser.set_defaults(func=decode_command)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
