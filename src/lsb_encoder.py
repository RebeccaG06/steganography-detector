from PIL import Image 
import os 
import string 
import argparse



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
            pixel = update_pixel(px[x, y], string)
            string = trackString(string, 3)

            px[x, y] = update_pixel(px[x, y], string)
            if len(string) == 0:
                return 
    



def encode(image_path, message, output_path):
    image = Image.open(image_path).convert("RGB")
    bmessage = text2bin(message) +"00000000"
    px = image.load()
    w, h = image.size

    write_LSB(px, w, h, bmessage)
    image.save(output_path)
    print("Image saved to:", os.path.abspath(output_path))  # add this
    image.show()


if __name__ == "__main__":
    image_path = r"C:\steganography\steganography-detector\tests\test_image.png"
    output_path = r"C:\steganography\steganography-detector\tests\modified_image.png"
    encode(image_path, 'Hello', output_path)