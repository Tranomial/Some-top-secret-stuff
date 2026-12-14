import numpy as np
import wave

maxPosition = 32767
minPosition = -32768
scale = 32768.0 # [minPosition to maxPosition] normalized to [-1, 0.99997]

def load_wav(path):
    """ returns (samples, sampling rate), samples: float64 in [-1, 1) and shape (frames, channels) """
    with wave.open(str(path), "rb") as a:
        if a.getsampwidth() != 2: # 2 bytes == 16 bits
            raise ValueError("file must be 16-bit PCM WAV")

        rate, channels = a.getframerate(), a.getnchannels()
        raw = a.readframes(a.getnframes())

    if not raw:
        raise ValueError("the file has no audio")

    samples = np.frombuffer(raw, dtype="<i2").reshape(-1, channels)
    return samples.astype(np.float64) / scale, rate

def save_wav(path, samples, rate):
    """ saves samples as 16-bit PCM """
    samples = np.asarray(samples, dtype=np.float64)

    if samples.ndim == 1: # check if it's flat array with no column, shape(n,)
        samples = samples[:, None] # add 1 dimension for column, shape(n, 1)

    if samples.ndim != 2:
        raise ValueError("samples must be 1D (mono) or 2D (stereo)")

    values = np.round(samples * scale)
    clippedSamples = np.clip(values, minPosition, maxPosition).astype("<i2")

    with wave.open(str(path), "wb") as a:
        a.setsampwidth(2)
        a.setframerate(int(rate))
        a.setnchannels(clippedSamples.shape[1])
        a.writeframes(clippedSamples.tobytes())

    print("file saved successfully\n")
