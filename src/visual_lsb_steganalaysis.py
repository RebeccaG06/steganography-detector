# lsb of altered image should look like a lot of noise

from PIL import Image
import matplotlib.pyplot as plt 
import numpy as np 
# modified 
image_path = r"C:\steganography\steganography-detector\src\stego_wow.png"
# original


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
def collect_lsb(px, w, h):
    R, G, B = [], [], []
    # y (height/rows) first, then x (width/cols)
    for y in range(h):
        for x in range(w):
            R.append(px[x, y][0] & 1)
            G.append(px[x, y][1] & 1)
            B.append(px[x, y][2] & 1)
            
    # Reshape lists to 2D matrices (height, width)
    R = np.array(R, dtype=np.uint8).reshape((h, w)) * 255
    G = np.array(G, dtype=np.uint8).reshape((h, w)) * 255
    B = np.array(B, dtype=np.uint8).reshape((h, w)) * 255
    return R, G, B

def plot_lsb(plot0, plot1, plot2, plot3, output_path):
    fig, axes = plt.subplots(1, 4, figsize=(15, 5))
    images = [plot0, plot1, plot2, plot3]
    titles = ["Original", "Red channel", "Green channel", "Blue channel"]

    # Loop through each subplot
    for i, (ax, img, title) in enumerate(zip(axes, images, titles)):
        
        # The first image is the original RGB, so it doesn't need a colormap
        if i == 0:
            ax.imshow(img)
        # The LSB channels are 2D arrays, so we force them to be grayscale
        else:
            ax.imshow(img, cmap="gray")
            
        ax.set_title(title)
        ax.set_xticks([])
        ax.set_yticks([])

        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_color("black")  
            spine.set_linewidth(1)  

    plt.suptitle("LSB plot of STEGO", fontweight="bold")
    plt.tight_layout()
    plt.savefig(output_path)
    plt.show()

original = np.array(image)
Rval, Gval, Bval = collect_lsb(px, w, h)
output_path = r"C:\steganography\steganography-detector\src\WOW_STEGO_lsb.png"
plot_lsb(original, Rval, Gval, Bval, output_path)