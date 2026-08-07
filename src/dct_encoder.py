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

the plan:

1. Open image and convert to YCbCr → RGB2YCbCr()
2. Split into 8×8 blocks → eightByeight()
3. Apply DCT to each block
4. Zigzag scan each block → zigzag()
5. Embed message bits into mid-frequency coefficients
6. Inverse zigzag → inverse_zigzag()
7. Inverse DCT
8. Reconstruct image and save

"""
# loop through colour_block and apply dct on each of the 8x8 arrays individually
def dct2(block):
    return dct(dct(block.T, norm='ortho').T, norm='ortho') # orthonormal normalization 

def idct2(block):
    return idct(idct(block.T, norm='ortho').T, norm='ortho') # orthonormal normalization 

# apply zigzag to each 8x8 block, this returns a 64x1 array
def order_coefficients(colour_block):
    colour_block = np.array(colour_block)

    ordered_coefficients = []
    for block in colour_block:
        ordered = zigzag(block, 8, 8)
        ordered_coefficients.append(ordered)
    return ordered_coefficients

# apply inverse zigzag
def inverse_coefficients(colour_block):
    colour_block = np.array(colour_block)

    ordered_coefficients = []
    for block in colour_block:
        ordered = inverse_zigzag(block, 8, 8)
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

            # we need to preserve the sign as it dictates the phase of the frequency component 
            if c == 0.0: # prevent 0 from wiping out everything
                sign = 1
            else:
                sign = np.sign(c)

            # embedding logic
            integer_part = int(abs(c))
            decimal_part = abs(c) - integer_part

            if int(bit) == 0: 
                new_integer = integer_part - (integer_part % 2)

            else: 
                new_integer = integer_part - (integer_part % 2) + 1

            block[i] = (new_integer + decimal_part) * sign 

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

# reassemble the blocks of 8x8 back into a 2D array
def reassemble(blocks, padded_h, padded_w):
    full_array = np.zeros((padded_h, padded_w))
    block_index = 0
    for height in range(0, padded_h, 8):
        for width in range(0, padded_w, 8):
            full_array[height:height+8, width:width+8] = blocks[block_index]
            block_index += 1
    return full_array 



# putting it all together!!
def dct_encoder(image_path, messageAsText, messageFilePath, outputImgPath, message_is_file=False):
    # retrieving the message
    if message_is_file:
        with open(messageFilePath, "r", encoding="utf-8") as f:
            message = f.read()

    else:
        message = messageAsText
    
    binMessage = text2bin(message)

    # turning RBG to YCbCr
    # only using the Chrominance components
    Y, h_original, w_original, padded_Cb, padded_Cr, padded_h, padded_w = RGB2YCbCr(image_path) 

    # spliting the Cb abd Cr layers to 8x8 pixel blocks
    Cb_block = eightByeight(padded_Cb)
    Cr_block = eightByeight(padded_Cr)

    # carrying out dct 
    dct_Cb = [dct2(block) for block in Cb_block]  
    dct_Cr = [dct2(block) for block in Cr_block]  

    # ordering the coefficients from low to high frequencies 
    # zigzag
    zigzag_Cb = order_coefficients(dct_Cb)
    zigzag_Cr = order_coefficients(dct_Cr)

    # embed message into the lsb of the mid frequency dct coeffcients
    Cb_embedded, Cr_embedded = check_message_len(binMessage, zigzag_Cb, zigzag_Cr, padded_h, padded_w)

    # inverse zigzag each block of 8x8
    izigzag_Cb = inverse_coefficients(Cb_embedded)
    izigzag_Cr = inverse_coefficients(Cr_embedded)

    # apply inverse dct 
    idct_Cb = [idct2(block) for block in izigzag_Cb]  # stucture -> lists of 8x8 blocks
    idct_Cr = [idct2(block) for block in izigzag_Cr]

    # reassemble the blocks of 8x8 back into a 2D array
    reassembled_Cb = reassemble(idct_Cb, padded_h, padded_w)
    reassembled_Cr = reassemble(idct_Cr, padded_h, padded_w)

    # remove the 0 paddings, crop to original dimensions 
    resize_Cb = reassembled_Cb[:h_original, :w_original]
    resize_Cr = reassembled_Cr[:h_original, :w_original]

    # convert 2D arrays back to PIL image
    Cb_image = Image.fromarray(resize_Cb.astype(np.uint8)) # dct coefficients are floating point numbers
    Cr_image = Image.fromarray(resize_Cr.astype(np.uint8)) #PIL needs them to be unsigned 8-bit int (0-255)

    # merge Y Cb and Cr channels
    merged = Image.merge("YCbCr", (Y, Cb_image, Cr_image))
    output_image = merged.convert("RGB")

    output_image.show()
    output_image.save(outputImgPath)


# small test image
# image_path = r"C:\steganography\steganography-detector\tests\modified_image_small.png"

# large test image
image_path = r"C:\steganography\steganography-detector\tests\test_image.png"

messageFilePath = r"C:\steganography\steganography-detector\tests\secret_text.txt"

messageAsText = None # 'Spoons is a very good kitty'

outputImgPath = r"C:\steganography\steganography-detector\tests\dct_stegno_image.png"

dct_encoder(image_path, messageAsText, messageFilePath, outputImgPath, message_is_file=True)