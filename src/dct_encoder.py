# we only change the mid-frequency dct coefficients
# low frequencies: changes are way too visible
# high frequencies: coefficients are very small to begin with and will be quantized to 0, so we loose our message
# we ignore the first 5 and last 10 coefficients 

# import block
import numpy as np
from PIL import Image
from scipy.fftpack import dct,  idct

from zigzag import zigzag, inverse_zigzag
from image_preparation import splitRGB, eightByeight
from custom_encoder import text2bin, int2bin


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
    string = binMessage +"00000000"
    bit_index = 0

# we first embed into the R coefficients  
    for block in ordered_coefficients:
        for i in range(5, 50): # loop through mid-frequency coefficients
            if bit_index >= len(string):
                return ordered_coefficients

            bit = string[bit_index] 
            c = block[i] # c = ith coefficient (signed floating point)

            # we need to preserve the sign as it dictates the phase of the frequency component 
            if c == 0.0: # prevent 0 from wiping out everything
                sign = 1
            else:
                sign = np.sign(c)

            # embedding logic (the maximum amount of change per coefficient <=1)
            integer_part = int(abs(c)) 
            decimal_part = abs(c) - integer_part

            if int(bit) == 0: 
                new_integer = integer_part - (integer_part % 2) # we make the int bit even 

            else: 
                new_integer = integer_part - (integer_part % 2) + 1 # we make the int bit odd 

            block[i] = (new_integer + decimal_part) * sign  # we restore the sign 

            bit_index += 1 # keeping track of our bit 
    return ordered_coefficients

# check if we need to use both colour channels, then embed the message
def check_message_len(binMessage, ordered_R, ordered_B, padded_h, padded_w):
    n = padded_h * padded_w *50
    if len(binMessage) >= n:
        binMessage_into_R = binMessage[:n]
        binMessage_into_B = binMessage[n:]
        R_embedded = embed(binMessage_into_R, ordered_R)
        B_embedded = embed(binMessage_into_B, ordered_B)

    else:
        R_embedded = embed(binMessage, ordered_R)
        B_embedded= ordered_B

    return R_embedded, B_embedded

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
    G, h_original, w_original, padded_R, padded_B, padded_h, padded_w = splitRGB(image_path) 


    # spliting the Cb abd Cr layers to 8x8 pixel blocks
    R_block = eightByeight(padded_R)
    B_block = eightByeight(padded_B)

    # carrying out dct 
    dct_R = [dct2(block) for block in R_block]  
    dct_B = [dct2(block) for block in B_block]  

    # ordering the coefficients from low to high frequencies 
    # zigzag
    zigzag_R = order_coefficients(dct_R)
    zigzag_B = order_coefficients(dct_B)

    # embed message into the lsb of the mid frequency dct coeffcients
    R_embedded, B_embedded = check_message_len(binMessage, zigzag_R, zigzag_B, padded_h, padded_w)


# test 
    print("First 16 embedded bits:", ''.join(
        '1' if abs(int(block[i])) % 2 != 0 else '0'
        for block in R_embedded[:1]
        for i in range(5, 21)
    ))


    # inverse zigzag each block of 8x8
    izigzag_R = inverse_coefficients(R_embedded)
    izigzag_B = inverse_coefficients(B_embedded)

    # apply inverse dct 
    idct_R = [idct2(block) for block in izigzag_R]  # stucture -> lists of 8x8 blocks
    idct_B = [idct2(block) for block in izigzag_B]


    # reassemble the blocks of 8x8 back into a 2D array
    reassembled_R = reassemble(idct_R, padded_h, padded_w)
    reassembled_B = reassemble(idct_B, padded_h, padded_w)


    # remove the 0 paddings, crop to original dimensions 
    resize_R = reassembled_R[:h_original, :w_original]
    resize_B = reassembled_B[:h_original, :w_original]


    # convert 2D arrays back to PIL image
    R_image = Image.fromarray(np.round(resize_R).clip(0, 255).astype(np.uint8))
    B_image = Image.fromarray(np.round(resize_B).clip(0, 255).astype(np.uint8))

    # merge Y Cb and Cr channels
    merged = Image.merge("RGB", (R_image, G, B_image))
    output_image = merged.convert("RGB")

    output_image.show()
    output_image.save(outputImgPath)


# small test image
# image_path = r"C:\steganography\steganography-detector\tests\modified_image_small.png"

# large test image
image_path = r"C:\steganography\steganography-detector\tests\test_image.png"

messageFilePath = None # r"C:\steganography\steganography-detector\tests\secret_text.txt"

messageAsText = 'Spoons is a very good kitty'

outputImgPath = r"C:\steganography\steganography-detector\tests\dct_stegno_image.png"

dct_encoder(image_path, messageAsText, messageFilePath, outputImgPath, message_is_file=False)