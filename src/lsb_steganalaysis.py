# iterate through all the pixels of the image
# collect the lsb and plot them

# lsb of altered image should look like a lot of noise?


from PIL import Image
import numpy as np 
# modified 
# image_path = r"C:\steganography\steganography-detector\tests\modified_image.png"

# original
image_path = r"C:\steganography\steganography-detector\tests\test_image.png"
image = Image.open(image_path).convert("RGB")


# creating a small test image
# Image.new(mode, size(width, height), color)
# image = Image.new("RGB",(10,10), (255, 255, 255) )


px = image.load()
w, h = image.size
# n = size of array 
n = w*h*3  
# image.show()



# collect [R, G, B]
# where R, G, B are the lsb of pixel values 
# so then we need to plot 3 separate plots, one for each colour channel 
def collect_lsb(px, w, h, n):
    R = []
    G = []
    B = []
    lsb_val = np.zeros(n) # initiate where we'll be storing the lsb
    for x in range(w):
        for y in range(h):
            for _ in range(3):
                if _ == 0:
                    R.append(px[x, y][0] & 1)
                if _ == 1:
                    G.append(px[x, y][0] & 1)
                if _ == 2:
                    B.append(px[x, y][0] & 1)
    return R, G, B

Rval, Gval, Bval = collect_lsb(px, w, h, n)

bitmap_path = r"C:\steganography\steganography-detector\tests\original_G.png"

lsb_map = Image.new("RGB", (w, h), (255, 255, 255) )
new_px = lsb_map.load()

def update_pixel(new_px, Rval, w, h):
    # new_px = list(new_px)
    i = 0
    for x in range(w):
        for y in range(h):
            if Rval[i] == 1:
                new_px[x,y] = (255, 255, 255)
            else:
                new_px[x,y] = (0, 0, 0)
            i +=1
    lsb_map.save(bitmap_path)
    lsb_map.show()


update_pixel(new_px, Gval, w, h)