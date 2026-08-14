# we only change the mid-frequency dct coefficients
# low frequencies: changes are way too visible
# high frequencies: coefficients are very small to begin with and will be quantized to 0, so we loose our message
# we ignore the first 5 and last 10 coefficients 

# think again about whether you want to modify luminance vs chrominance channels
# quantization!


# import block
import numpy as np
from PIL import Image
from scipy.fftpack import dct,  idct

from zigzag import zigzag, inverse_zigzag
from image_preparation import RGB2YCbCr, eightByeight


"""
the plan:

1. Open image and convert to YCbCr → RGB2YCbCr()
2. Split into 8×8 blocks → eightByeight()
3. Apply DCT to each block
4. Quantize each block                          
5. Zigzag scan each block → zigzag()
6. Embed message bits into mid-frequency coefficients
7. Inverse zigzag → inverse_zigzag()
8. Dequantize each block                        
9. Inverse DCT
10. Reconstruct image and save

"""
QUANT_TABLE = np.array([
    [16, 11, 10, 16,  24,  40,  51,  61],
    [12, 12, 14, 19,  26,  58,  60,  55],
    [14, 13, 16, 24,  40,  57,  69,  56],
    [14, 17, 22, 29,  51,  87,  80,  62],
    [18, 22, 37, 56,  68, 109, 103,  77],
    [24, 35, 55, 64,  81, 104, 113,  92],
    [49, 64, 78, 87, 103, 121, 120, 101],
    [72, 92, 95, 98, 112, 100, 103,  99]
], dtype=np.float32)

def quantize(block):
    return np.round(np.divide(block, QUANT_TABLE))

def dequantize(block):
    return np.multiply(block, QUANT_TABLE)

def text2bin(text):
    bintext = ''
    for char in text:
       bintext += format(ord(char), '08b')
    bintext += '00000000'
    return bintext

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


def embed(binMessage, ordered_coefficients):
    string = binMessage
    bit_index = 0

    for block in ordered_coefficients:
        for i in range(1, len(block)):          # skip index 0 (DC coefficient) 
            if bit_index >= len(string):
                return ordered_coefficients

            c = block[i]

            # - abs() handles large negative coefficients 
            # - <= 1 threshold skips unsafe near-zero coefficients 
            if abs(int(c)) <= 1:
                continue

            bit = string[bit_index]

            integer_part = int(abs(c))
            decimal_part = abs(c) - integer_part

            if int(bit) == 0:
                new_integer = integer_part - (integer_part % 2)
            else:
                new_integer = integer_part - (integer_part % 2) + 1

            if c < 0:
                block[i] = -(new_integer + decimal_part) 
            else:
                block[i] =   new_integer + decimal_part

            bit_index += 1

    return ordered_coefficients


# check if we need to use both colour channels, then embed the message
def check_message_len(binMessage, ordered_Y):
    Y_embedded = embed(binMessage, ordered_Y)
    return Y_embedded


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


    # only using the luminance components
    padded_Y, Cb, Cr, h_original, w_original, padded_h, padded_w = RGB2YCbCr(image_path) 

    # spliting the Cb abd Cr layers to 8x8 pixel blocks
    Y_block = eightByeight(padded_Y)

    # carrying out dct 
    dct_Y = [dct2(block) for block in Y_block]  

    quant_Y = [quantize(block) for block in dct_Y]

    # ordering the coefficients from low to high frequencies 
    # zigzag
    zigzag_Y = order_coefficients(quant_Y)

    # embed message into the lsb of the mid frequency dct coeffcients
    Y_embedded = check_message_len(binMessage, zigzag_Y)

    # inverse zigzag each block of 8x8
    izigzag_Y = inverse_coefficients(Y_embedded)

    dequant_Y = [dequantize(block) for block in izigzag_Y]


    # apply inverse dct 
    idct_Y = [idct2(block) for block in dequant_Y]  # stucture -> lists of 8x8 blocks


    # reassemble the blocks of 8x8 back into a 2D array
    reassembled_Y = reassemble(idct_Y, padded_h, padded_w)


    # remove the 0 paddings, crop to original dimensions 
    resize_Y = reassembled_Y[:h_original, :w_original]


    # convert 2D arrays back to PIL image
    Y_image = Image.fromarray(np.clip(resize_Y, 0, 255).astype(np.uint8))  # ← already correct # dct coefficients are floating point numbers
     #PIL needs them to be unsigned 8-bit int (0-255)

    # merge Y Cb and Cr channels
    merged = Image.merge("YCbCr", (Y_image, Cb, Cr))
    output_image = merged.convert("RGB")

    output_image.show()
    output_image.save(outputImgPath)



# large test image
image_path = r"C:\steganography\steganography-detector\tests\test_image.png"

messageFilePath = r"C:\steganography\steganography-detector\tests\secret_text.txt"

messageAsText ='Spoons is a very good kitty'

outputImgPath = r"C:\steganography\steganography-detector\tests\dct_stegno_image.png"

dct_encoder(image_path, messageAsText, messageFilePath, outputImgPath, message_is_file=False)