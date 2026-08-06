# we only change the mid-frequency dct coefficients
# low frequencies: changes are way too visible
# high frequencies: coefficients are very small to begin with and will be quantized to 0, so we loose our message

from zigzag import zigzag, inverse_zigzag
from image_preparation import eightByeight
from scipy.fftpack import dct,  idct

