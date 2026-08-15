
# import block
import numpy as np
from PIL import Image
from scipy.fftpack import dct
import os

from zigzag import zigzag
from image_preparation import RGB2YCbCr, eightByeight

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


# loop through colour_block and apply dct on each of the 8x8 arrays individually
def dct2(block):
    return dct(dct(block.T, norm='ortho').T, norm='ortho') # orthonormal normalization 


def quantize(block):
    return np.round(np.divide(block, QUANT_TABLE)) 


# apply zigzag to each 8x8 block, this returns a 64x1 array
def order_coefficients(colour_block):
    colour_block = np.array(colour_block)

    ordered_coefficients = []
    for block in colour_block:
        ordered = zigzag(block, 8, 8)
        ordered_coefficients.append(ordered)
    return ordered_coefficients

# test Even/Odd and add 1 or 0 to the bit string 
# remeber you only used coefficients 5-49 
def extract_bits(zigzag_coefficients):
    bitString = ''
    for block in zigzag_coefficients:
        for i in range(1, len(block)):      
            c = block[i]

            if round(abs(c)) <= 1:            
                continue

            # read LSB — even = 0, odd = 1
            if round(abs(c)) % 2 == 0:
                bitString += '0'
            else:
                bitString += '1'
    return bitString

def bin2char(bitString):
    byte = ''
    decoded = ''
    found_terminator = False

    for bit in bitString:
        byte += bit
        if len(byte) == 8:
            if byte == '00000000':
                found_terminator = True
                return decoded, found_terminator
            decoded += chr(int(byte, 2)) 
            byte = ''
    return decoded, found_terminator

# save the decoded text
def saveDecoded(filename, content):
    with open(filename, "w", encoding ="utf-8") as f:
        f.write(content)
    print("Saved to:", os.path.abspath(filename))


def dct_decoder(image_path, outputPath):

    # turning RBG to YCbCr
    # only using the Chrominance components
    padded_Y, Cb, Cr, h_original, w_original, padded_h, padded_w = RGB2YCbCr(image_path) 

    # spliting the Cb abd Cr layers to 8x8 pixel blocks
    Y_block = eightByeight(padded_Y)

    # carrying out dct 
    dct_Y = [dct2(block) for block in Y_block]  

    quant_Y = [quantize(block) for block in dct_Y]
    print(f"[DECODER] Non-zero coefficients: {sum(np.count_nonzero(b) for b in quant_Y)}")
    # ordering the coefficients from low to high frequencies 
    # we get a 2D array 
    zigzag_Y = order_coefficients(quant_Y)

    # test Even/Odd and form a bit string
    Y_bitstring = extract_bits(zigzag_Y)

    # decode binary to characters
    decoded_text, found_terminator = bin2char(Y_bitstring)

    if found_terminator:
        print(f" Null terminator found — message fully recovered!")
    else:
        print(f" No null terminator found — message may be incomplete or image has no hidden data")

    print("dct decoder has finished running.")
    print(f"message is:", decoded_text)

    saveDecoded(outputPath, decoded_text)

# Test 
stegnoImagePath = r"C:\steganography\steganography-detector\tests\dct_stegno_image.png"

stegno_decoded = r"C:\steganography\steganography-detector\tests\dct_decoded.txt"

dct_decoder(stegnoImagePath, stegno_decoded)