# aim: show that for a stego, the pixel value historgraph is not 
# random and ferq of adj values tend to the same value 

# import 
import numpy as np
from PIL import Image 
import matplotlib.pyplot as plt

# load image
image_path = r"C:\steganography\steganography-detector\src\cover_wow.png"

# want a big list of all pixel values from all three channels 
def get_px(image_path):
    img = Image.open(image_path).convert("RGB")
    px = img.load() # get 2D pixel map
    width, height = img.size

   
    pixel = []
    for w in range(width):
        for h in range(height):
            for c in range(3):
                pixel.append(px[w,h][c])
    return np.array(pixel)

# check 
# print(get_px(image_path)[100:130]) 

# use matplotlib to plot historgram of pixel (np array)
data = get_px(image_path)
plt.hist(data)
plt.xlabel('pixel values')
plt.ylabel('frequency')
plt.title('Histogram of COVER pixel values')
plt.tight_layout()
plt.savefig(r"C:\steganography\steganography-detector\src\COVER_hist.png")
plt.show()