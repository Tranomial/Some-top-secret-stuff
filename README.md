# Spread-Spectrum Audio Steganography

Embeds a UTF-8 message (up to 128 bytes) in a 16-bit PCM WAV using a keyed LFSR sequence and additive spread-spectrum modulation. Extraction uses only the stego WAV, shared key, and matching parameters.

## Run

Requires Python 3.14+ and NumPy. From the project directory:

```sh
python main.py encode \
    --input song.wav \
    --output stego.wav \
    --message "Hello World"

python main.py decode \
    --input stego.wav
```


The command encodes, blindly decodes, checks the recovered text, and prints an evaluation report. The defaults use 8192 audio samples per framed message bit, eight audio samples per PRN chip, and embedding strength 0.02. All options can be set explicitly. This single-line command works in PowerShell:

```powershell
py main.py --input song.wav --output stego_audio.wav --message "HI" --key "my_secret_key" --spreading-factor 8192 --alpha 0.02
```

`evaluation.py` calculates SNR and BER and applies a hand-coded second-order 15 kHz Butterworth low-pass filter. MP3 testing at 128 kbps runs when `ffmpeg` is installed. The evaluator reports MP3 as not tested when it is unavailable.

## Modules

- `message.py`: UTF-8 conversion, 128-byte limit, sync and length framing.
- `prng.py`: keyed LFSR chip sequence.
- `audio.py`: 16-bit PCM WAV loading and saving.
- `encoder.py` / `decoder.py`: additive embedding and blind correlation recovery.
- `evaluation.py`: SNR, BER, low-pass, and optional MP3 round-trip evaluation.
- `main.py`: command-line integration.

The PRNG, spreading, correlation, framing, SNR, BER, and low-pass filter logic are implemented in the project source. NumPy is used to convert PCM byte data to sample arrays for the permitted WAV input/output handling; it is not used for PRNG generation, embedding, extraction, correlation, or evaluation calculations.

## Submission files

- `song.wav`: sample 16-bit PCM input for the demo.
- `stego_audio.wav`: generated output for the default short-message demo (regenerate it with the command above if the source or settings change).
- `README.md`: run and build instructions.
- `build_windows.ps1`: Windows-only PyInstaller build script.

## Authorship

Based on the repository commit history:

| Contributor | Recorded contribution |
| --- | --- |
| Adham Abdallah | Audio handling and preprocessing (`audio.py`) |
| BishoyHanyRaafat | Message processing (`message.py`) |
| Tranomial | LFSR pseudo-random generator and key setup (`prng.py`) |
| ebram234 | Initial encoder/spreading prototype (`encoder.py`) |

The current `decoder.py`, `evaluation.py`, `main.py`, Windows build script, and later integration changes to `encoder.py` were prepared with Codex assistance in this workspace. The team should review and understand these parts and follow the course policy on acknowledging coding assistance; do not represent them as solely team-written without that review and approval.

## Windows executable

On Windows, run the included build script in PowerShell. PyInstaller does not cross-compile Windows executables from macOS/Linux:

```powershell
.\build_windows.ps1
```

The executable is written to `dist\audio-stego.exe`. Run it from a terminal with the same options shown above. Validate it on a clean Windows machine with a 16-bit PCM WAV, then test direct recovery, SNR > 35 dB, and BER < 1% after both required modifications.

## Demo video

Record a terminal run that (1) starts with `song.wav`, (2) encodes a short text, (3) blind-decodes and shows the recovered text, and (4) displays the SNR and robustness report. Also show the 128 kbps MP3 and 15 kHz low-pass results. Do not claim a target is met when the report says it failed or was not tested.

## Verification status

With the included `song.wav`, message `HI`, key `my_secret_key`, and default parameters, blind recovery succeeded, SNR was 37.21 dB, and low-pass BER was 0%. The embedding blocks are placed at key-shuffled positions through the file to avoid concentrating them at the start. The 128-byte message test did not recover without errors and measured 23.79 dB SNR, so the full 128-byte payload and SNR requirements are not met. MP3 robustness is unverified because `ffmpeg` is unavailable in the development environment. These results are for the short demo only.

## Current constraints

The chip timing, spreading factor, key, and embedding strength must match between encoder and decoder. Messages that do not fit the input audio are rejected. MP3 evaluation requires `ffmpeg`; executable creation and clean-machine testing require Windows. These quality and robustness targets must be validated for the particular input audio and message.
