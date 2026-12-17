import sys
import wave
from array import array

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

    bytesArray = array("h") # h = signed 16-bit integer
    bytesArray.frombytes(raw)

    if sys.byteorder == "big": # big-endian
        bytesArray.byteswap() # WAV file always stores in little-endian order, if it's big-endian, fix bytesArray order

    """
    bytesArray needs to be reshaped and scaled, for now, it's a flat array of 16-bit

    stereo = [
              [L0, R0], 
              [L1, R1], 
              [L2, R2]
             ]

    mono = [
             [S0],
             [S1],
             [S2]
           ]

    scaled for each value in the array (either stereo or mono) from 0 to 1
    """
    samples = [
        [bytesArray[i + c] / scale for c in range(channels)]
        for i in range(0, len(bytesArray), channels)
        ]
    
    return samples, rate

def save_wav(path, samples, rate):
    """ saves samples as 16-bit PCM """
    if len(samples) == 0:
        raise ValueError("No samples to save")
    
    if not isinstance(samples[0], (list, tuple)): # if samples variable is flat array (each element are int not list), format it
        samples = [[s] for s in samples] # mono
    
    channels = len(samples[0])
    clippedSamples = array("h")

    for frame in samples:
        if len(frame) != channels:
            raise ValueError("the number of frame's elements is the same as the one for the channels")

        for value in frame:
            value = round(value * scale)

            if value > maxPosition:
                value = maxPosition
            elif value < minPosition:
                value = minPosition

            clippedSamples.append(value)

    if sys.byteorder == "big":
        clippedSamples.byteswap()

    with wave.open(str(path), "wb") as a:
        a.setsampwidth(2)
        a.setframerate(int(rate))
        a.setnchannels(channels)
        a.writeframes(clippedSamples.tobytes())

    print("file saved successfully\n")