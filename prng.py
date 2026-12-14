from hashlib import sha256


# Why make a class? To store the state of the seed after we modify it
class LFSR:
    def __init__(self, seed, registerSize=64):
        self.REGISTER_SIZE = registerSize

        # Validate the seed
        self.seed = seed & ((2 ** self.REGISTER_SIZE) - 1)  # Make sure that the seed is NOT wider than the register
        if not isinstance(seed, int):
            raise TypeError("Seed must be an integer")
        if seed <= 0:
            raise TypeError("Seed must be a positive integer")

        self.seedToBeModified = self.seed

    # A function to reset the modified seed, in case you want to generate the
    # sequence from the start. More on that in __call__ function
    def reset(self):
        self.seedToBeModified = self.seed

    # Kinda like functors in C++.
    # This is the thing that actually generates the keystream/bitstream.
    # It doesn't generate a long bitstream in one bach, it generates the
    # keysteram in baches, so for example if you call lfsr(4) it will generate
    # the first 4 "chips", if you call lfsr(4) again, it will
    # generate THE NEXT 4 chips, if you call later lfsr(5) it will generate the
    # next 5 chips
    def __call__(self, numOfChips):
        # Validate numOfChips
        if not isinstance(numOfChips, int) or numOfChips < 0:
            raise TypeError("numOfChips must be a positive integer")

        bitstream = []

        while numOfChips > 0:
            oldLsb = self.seedToBeModified & 1
            self.seedToBeModified = self.seedToBeModified >> 1
            newLsb = self.seedToBeModified & 1
            newMsb = oldLsb ^ newLsb
            self.seedToBeModified = self.seedToBeModified | (newMsb << (self.REGISTER_SIZE - 1))

            if newLsb == 1:
                bitstream.append(1)
            else:
                bitstream.append(-1)

            numOfChips = numOfChips - 1

        return bitstream


def setUpPrng(keyValue):
    if not isinstance(keyValue, str):
        raise TypeError("Key must be a string")

    key = keyValue.encode("utf-8")
    seed = sha256()
    seed.update(key)
    global lfsr
    lfsr = LFSR(int(seed.hexdigest(), 16))
