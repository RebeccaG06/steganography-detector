"""
make a small test image
encode data and then compare lsb stegananlysis plots

each character is 8 bits
each pixel takes 3 lsb 

make a 70x70 pixel all white image and save it 
"""

from PIL import Image  
image = Image.new("RGB", (70,70), (255, 255, 255))

image.show()


imageSaveTo = r"C:\steganography\steganography-detector\src\smallTestImg.png"

image.save(imageSaveTo)


