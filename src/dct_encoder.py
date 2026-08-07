# we only change the mid-frequency dct coefficients
# low frequencies: changes are way too visible
# high frequencies: coefficients are very small to begin with and will be quantized to 0, so we loose our message
# we ignore the first 5 and last 10 coefficients 

# import block
import numpy as np
from PIL import Image
from scipy.fftpack import dct,  idct

from zigzag import zigzag, inverse_zigzag
from image_preparation import RGB2YCbCr, eightByeight
from custom_encoder import text2bin, int2bin

"""

1. Open image and convert to YCbCr → RGB2YCbCr()
2. Split into 8×8 blocks → eightByeight()
3. Apply DCT to each block
4. Zigzag scan each block → zigzag()
5. Embed message bits into mid-frequency coefficients
6. Inverse zigzag → inverse_zigzag()
7. Inverse DCT
8. Reconstruct image and save
"""

image_path = r"C:\steganography\steganography-detector\tests\test_image.png"
messageFilePath = r"C:\steganography\steganography-detector\tests\secret_text.txt"

# loop through colour_block and apply dct on each of the 8x8 arrays individually
def dct2(block):
    return dct(dct(block.T, norm='ortho').T, norm='ortho') # orthonormal normalization 

# apply zigzag to each 8x8 block, this returns a 64x1 array
def order_coefficients(colour_block):
    colour_block = np.array(colour_block)

    ordered_coefficients = []
    for block in colour_block:
        ordered = zigzag(block, 8, 8)
        ordered_coefficients.append(ordered)
    return ordered_coefficients


# embedding 
def embed(binMessage, ordered_coefficients):
    string = binMessage 
    bit_index = 0

# we first embed into the Cb coefficients
        
    for block in ordered_coefficients:
        for i in range(5,55): # loop through mid-frequency coefficients
            if bit_index >= len(string):
                return ordered_coefficients

            bit = string[bit_index] 
            c = block[i] # c = ith coefficient 

            # embedding logic
            integer_part = int(abs(c))
            decimal_part = abs(c) - integer_part

            if int(bit) == 0: 
                new_integer = integer_part - (integer_part % 2)

            else: 
                new_integer = integer_part - (integer_part % 2) + 1

            block[i] = new_integer + decimal_part
            bit_index += 1 # keeping track of our bit 
    return ordered_coefficients

# check if we need to use both colour channels, then embed the message
def check_message_len(binMessage, ordered_Cb, ordered_Cr, padded_h, padded_w):
    n = padded_h * padded_w *50
    if len(binMessage) >= n:
        binMessage_into_Cb = binMessage[:n]
        binMessage_into_Cr = binMessage[n:]
        Cb_embedded = embed(binMessage_into_Cb, ordered_Cb)
        Cr_embedded = embed(binMessage_into_Cr, ordered_Cr)

    else:
        Cb_embedded = embed(binMessage, ordered_Cb)
        Cr_embedded= ordered_Cr

    return Cb_embedded, Cr_embedded




def dct_encoder(image_path, messageAsText, messageFilePath, outputImgPath, message_is_file=False):
    # retrieving the message
    if message_is_file:
        with open(messageFilePath, "r", encoding="utd-8") as f:
            message = f.read()

    else:
        message = messageAsText
    
    binMessage = text2bin(message)


    # turning RBG to YCbCr
    # only using the Chrominance components
    h_original, w_original, Cb_array, Cr_array, padded_Cb, padded_Cr, padded_h, padded_w = RGB2YCbCr(image_path) 

    # spliting the Cb abd Cr layers to 8x8 pixel blocks
    Cb_block = eightByeight(padded_Cb)
    Cr_block = eightByeight(padded_Cr)

    # carrying out dct 
    dct_Cb = [dct2(block) for block in Cb_block]  
    dct_Cr = [dct2(block) for block in Cr_block]  

    # ordering the coefficients from low to high frequencies 
    ordered_Cb = order_coefficients(dct_Cb)
    ordered_Cr = order_coefficients(dct_Cr)

    # embed message into the lsb of the mid frequency dct coeffcients
    # we have 64 coefficients to work with
    Cb_embedded, Cr_embedded = check_message_len(binMessage, ordered_Cb, ordered_Cr, padded_h, padded_w)


# next steps
# inverse zigzag each block of 8x8
# inverse DCT on each block
# reconstruct the full image and save it 