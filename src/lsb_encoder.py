from PIL import Image 
import os 
import string 
import argparse

# you can probably like the code more concise using | and & logic 

# Unicode character -> intergers -> 8-bit binary with 0 paddings
def text2bin(text):
    bintext = ''
    for char in text:
       bintext += format(ord(char), '08b')
    return bintext


# integers -> binary
# format() outputs a str 
def int2bin(i):
    return format(i, '08b')


# modify LSB of the pixel val
def channelVal_LSB(channel_val, bit):
    return int(int2bin(channel_val)[:-1] + bit, 2)


# use suffix to keep track of where we are at
def trackString(string, n):
    return string[n:]


# modify each individual RGB pixel 
def update_pixel(pixel, string):
    pixel = list(pixel) # convert immutable tuple to list

    for n in range(3): # iterate over RGB channels
        if len(string) == 0:
            break

        else:
            pixel[n] = channelVal_LSB(pixel[n], string[0])
            string = trackString(string, 1)

    return tuple(pixel) 


# iterate over all the pixels in the image 
def write_LSB(px, w, h, bintext):

    string = bintext

    for x in range(w):
        for y in range(h):
            px[x, y] = update_pixel(px[x, y], string)
            string = trackString(string, 3)
            if len(string) == 0:
                return 
    

def encode(image_path, message, output_path, message_is_file=False):
    
    image = Image.open(image_path).convert("RGB")

    if message_is_file:
        with open(message, "r", encoding="utf-8") as f:
            message = f.read()

    bmessage = text2bin(message) +"00000000"
    px = image.load()
    w, h = image.size
    write_LSB(px, w, h, bmessage)
    image.save(output_path)
    print("Image saved to:", os.path.abspath(output_path))  # add this
    image.show()

# decoder

# collect all the lsb from the pixels
def read_LSB(w, h, px):
    bin_output = ''
    for x in range(w):
        for y in range(h):
            for n in range(3):
                bin_output += str(px[x,y][n] & 1) 
    return bin_output 

# binary -> characters 
def bin_char(bin_input):
    byte = ''
    decoded = ''
    for bit in bin_input:
        byte += bit
        if len(byte) == 8:
            if byte == '00000000':
                return decoded 
            decoded += chr(int(byte, 2)) 
            byte = ''
    return decoded 


# save the decoded text
def saveDecoded(filename, content):
    with open(filename, "w", encoding ="utf-8") as f:
        f.write(content)
    print("Saved to:", os.path.abspath(filename))


def decode(image_path, decoded_path):
    image = Image.open(image_path).convert("RGB")
    px = image.load()
    w, h = image.size

    bin_input = read_LSB(w, h, px)
    decoded_text = bin_char(bin_input)
    # print("Decoded message:", decoded_text)
    saveDecoded(decoded_path, decoded_text)

if __name__ == "__main__":
    file_path = r"C:\steganography\steganography-detector\tests\secret_text.txt" # message to encode
    image_path = r"C:\steganography\steganography-detector\src\smallTestImg.png" # carrier img
    output_path = r"C:\steganography\steganography-detector\tests\modified_image_small.png" # modified image
    decoded_path = r"C:\steganography\steganography-detector\tests\decoded_from_small.txt" # decoded message 

    # encode message 
    encode(image_path, 'Hello', output_path)

    # encode message from file
    encode(image_path, file_path, output_path, message_is_file=True)

    # decode
    decode(output_path, decoded_path)
