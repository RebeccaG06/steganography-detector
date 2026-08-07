# split image into 8x8 pixel blocks
# convert RGB to YCbCr

from PIL import Image
import numpy as np 
import math
image_path = r"C:\steganography\steganography-detector\tests\test_image.png"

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
    padded_h = math.ceil(h/8)
    padded_w = math.ceil(w/8)

    return h_original, w_original, Cb_array, Cr_array, padded_Cb, padded_Cr, padded_h, padded_w

# print("padded shape: ", padded_Cb.shape)
# print((h+2), (w+6))
# print(Cb_array.size)
h_original, w_original, Cb_array, Cr_array, padded_Cb, padded_Cr = RGB2YCbCr(image_path)

# split the image into 8x8 blocks 
def eightByeight(array):
    h, w = array.shape  # rows, columns

    block = []
    for width in range(0, w, 8):
        for height in range(0, h, 8):
            block.append(array[height:height+8, width:width+8])
    return block 

Cb_block = eightByeight(padded_Cb)
Cr_block = eightByeight(padded_Cr)

# make sure everything works!
# print('Number of Cb blocks', len(Cb_block))
# print(275 * 168)
# print(Cb_block[0:1])