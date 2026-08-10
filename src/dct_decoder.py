
# import block
import numpy as np
from PIL import Image
from scipy.fftpack import dct
import os

from zigzag import zigzag
from image_preparation import splitRGB, eightByeight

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

# test Even/Odd and add 1 or 0 to the bit string 
# remeber you only used coefficients 5-49 
def testEvenOdd(zigzaged_coefficients):
    bitString = ''
    for block in zigzaged_coefficients:        # loop through blocks
        for i in range(5, 55):                 # same positions as embed!
            c = block[i]
            if abs(int(c)) % 2 == 0:
                bitString += '0'
            else:
                bitString += '1'
    return bitString


# zigzaged_coefficients = [11, 3, 5, 2]
# print(testEvenOdd(zigzaged_coefficients))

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
    G, h_original, w_original, padded_R, padded_B, padded_h, padded_w = splitRGB(image_path) 

    # spliting the Cb abd Cr layers to 8x8 pixel blocks
    R_block = eightByeight(padded_R)
    B_block = eightByeight(padded_B)

    # carrying out dct 
    dct_R = [dct2(block) for block in R_block]  
    dct_B = [dct2(block) for block in B_block]  


    # ordering the coefficients from low to high frequencies 
    # we get a 2D array 
    zigzag_R = order_coefficients(dct_R)
    zigzag_B = order_coefficients(dct_B)

    # test Even/Odd and form a bit string
    R_string = testEvenOdd(zigzag_R)


# test 
    print("First 16 decoded bits:", R_string[:16])

    # decode binary to characters
    R_decoded, found_terminator = bin2char(R_string)
    if found_terminator == True:
        decoded_text = R_decoded
        
    else:
        B_string = testEvenOdd(zigzag_B)
        B_decoded, _ = bin2char(B_string)
        decoded_text = R_decoded + B_decoded # join message from both channels
    
    saveDecoded(outputPath, decoded_text)

        

# Test 
stegnoImagePath = r"C:\steganography\steganography-detector\tests\dct_stegno_image.png"

stegno_decoded = r"C:\steganography\steganography-detector\tests\dct_decoded.txt"

dct_decoder(stegnoImagePath, stegno_decoded)