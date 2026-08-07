from PIL import Image 
import os 

# converts characters into binary
def text2bin(text):
    bintext = ''
    for char in text:
       bintext += format(ord(char), '08b')
    return bintext


#converts int dct coefficient to binary 
def int2bin(i):
    return format(i, '08b')

# aim: encode message into lsb of dct coefficient for Cb and Cr channel 