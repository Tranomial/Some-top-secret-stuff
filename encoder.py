from prng import setUpPrng
import prng

setUpPrng("my_secret_key")

# 1- spread a bit into chips using spreading code from PRNG

#parameters: bit is the bit we are trying to spread into chips, spreading_factor is the number of chips we will expand our bit to
def spread_bit(bit,spreading_factor):
    #check the bit is 0 or 1
    if bit != 0 and bit != 1:
        raise ValueError("a bit must be 0 or 1")
    
    #The spreading_code we multiply our bit by to get chips
    spreading_code = prng.lfsr(spreading_factor)

    #we use -1 and 1 not 0 and 1
    if bit == 1:
        bipolar_bit = 1
    else:
        bipolar_bit = -1 

    result = []

    for chip in spreading_code:
        result.append(bipolar_bit * chip)

    return result    

# 2- combine chips



# 3- implement additive embedding 









        

