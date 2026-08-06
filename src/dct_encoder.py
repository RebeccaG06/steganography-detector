# we only change the mid-frequency dct coefficients
# low frequencies: changes are way too visible
# high frequencies: coefficients are very small to begin with and will be quantized to 0, so we loose our message

# import block
import numpy as np
from PIL import Image
from scipy.fftpack import dct,  idct

from zigzag import zigzag, inverse_zigzag
from image_preparation import RGB2YCbCr, eightByeight


# 1. identify where the mid frequencies are

