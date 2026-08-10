# split image into 8x8 pixel blocks
# convert RGB to YCbCr

from PIL import Image
import numpy as np 
import math

def RGB2YCbCr(image_path):
    image = Image.open(image_path).convert("YCbCr")
    w, h = image.size # width, height 
    px = np.array(image) 
    # print('px:', px)
    # print(h, w) # h = 1342 w = 2194

    Y, Cb, Cr = image.split()

    Cb_array = np.array(Cb)
    Cr_array = np.array(Cr)
    h_original , w_original = Cb_array.shape # save for later when we need to remove 0s after decoding
# padded_Cb = np.pad(Cb_array, ((0, 2),(0,6)), 'constant')

    padded_Cb = np.pad(Cb_array, ((0, math.ceil(h/8) * 8-h ),(0,math.ceil(w/8) * 8-w )), 'constant')
    padded_Cr = np.pad(Cr_array, ((0, math.ceil(h/8) * 8-h ),(0,math.ceil(w/8) * 8-w )), 'constant')
    padded_h = math.ceil(h/8)*8
    padded_w = math.ceil(w/8)*8

    return Y, h_original, w_original, padded_Cb, padded_Cr, padded_h, padded_w

# print("padded shape: ", padded_Cb.shape)
# print((h+2), (w+6))
# print(Cb_array.size)
# Y, h_original, w_original, padded_Cb, padded_Cr, padded_h, padded_w = RGB2YCbCr(image_path)

def splitRGB(image_path):
    image = Image.open(image_path).convert("RGB")
    w, h = image.size # width, height 
    px = np.array(image) 
    # print('px:', px)
    # print(h, w) # h = 1342 w = 2194

    R, G, B = image.split()

    R_array = np.array(R)
    B_array = np.array(B)
    h_original , w_original = R_array.shape # save for later when we need to remove 0s after decoding

    padded_R = np.pad(R_array, ((0, math.ceil(h/8) * 8-h ),(0,math.ceil(w/8) * 8-w )), 'constant')
    padded_B = np.pad(B_array, ((0, math.ceil(h/8) * 8-h ),(0,math.ceil(w/8) * 8-w )), 'constant')
    padded_h = math.ceil(h/8)*8
    padded_w = math.ceil(w/8)*8

    return G, h_original, w_original, padded_R, padded_B, padded_h, padded_w


# split the image into 8x8 blocks 
def eightByeight(array):
    h, w = array.shape  # rows, columns

    block = []
    for width in range(0, w, 8):
        for height in range(0, h, 8):
            block.append(array[height:height+8, width:width+8])
    return block 

# Cb_block = eightByeight(padded_Cb)
# Cr_block = eightByeight(padded_Cr)

# make sure everything works!
# print('Number of Cb blocks', len(Cb_block))
# print(275 * 168)
# print(Cb_block[0:1])