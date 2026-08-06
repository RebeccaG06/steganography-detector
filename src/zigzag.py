# scan the dct coefficient matrix and organise it in to a
# 1D array in increasing order of frequency 
import numpy as np

# testing 
"""
input = np.array([  [16, 11, 10, 16,  24, 40,   51,  61],
                    [12, 12, 14, 19,  26, 58,   60,  55],
                    [14, 13, 16, 24,  40, 57,   69,  56],
                    [14, 17, 22, 29,  51, 87,   80,  62],
                    [18, 22, 37, 56,  68, 109, 103,  77],
                    [24, 36, 55, 64,  81, 104, 113,  92],
                    [49, 64, 78, 87, 103, 121, 120, 101],
                    [72, 92, 95, 98, 112, 100, 103,  99]])

test_input  = np.array([[1, 2, 3],
                        [4, 5, 6],
                        [7, 8, 9]])
"""


# input = matrix containing the dct coefficients 

def zigzag(input, vmax, hmax):
    h = 0
    v = 0

    vmin = 0
    hmin = 0 

    output = np.zeros((vmax * hmax))

    i = 0
        
    while (v < vmax) and (h < hmax):
            if v == vmax-1 and h == hmax-1:
                output[i] = input[v,h]
                break


            if (v+h) % 2 == 0:
                if v == vmin and h != hmax-1:
                    output[i] = input[v,h]
                    i += 1
                    v, h = v , h+1 # go right

                elif v == vmin and h== hmax-1:
                    output[i] = input[v,h]
                    i += 1
                    v, h = v+1 , h # go down 

                elif h == hmax -1:
                    output[i] = input[v, h]
                    i += 1
                    v, h = v+1, h # go down

                else:
                    output[i] = input[v,h]
                    i += 1
                    v, h = v-1 , h+1 # go diagonally up-right

            elif (v+h) % 2 == 1:
                if v == vmax -1:
                    output[i] = input[v,h]
                    i += 1
                    v, h = v, h+1 # go right

                elif h == hmin and v != vmax -1:
                    output[i] = input[v,h]
                    i += 1
                    v, h = v+1, h # go down

                else:
                    output[i] = input[v,h]
                    i += 1
                    v, h = v+1, h-1 # go diagonally down-left

    return output
                      

# output= zigzag(input, *input.shape )
# test_output = zigzag(test_input, *test_input.shape)

def inverse_zigzag(output, vmax, hmax):
    h = 0
    v = 0

    vmin = 0
    hmin = 0 

    matrix = np.zeros((vmax,  hmax))

    i = 0
        
    while (v < vmax) and (h < hmax):
            if v == vmax-1 and h == hmax-1:
                matrix[v, h] = output[i]
                break


            if (v+h) % 2 == 0:
                if v == vmin and h != hmax-1:
                    matrix[v,h] = output[i]
                    i += 1
                    v, h = v , h+1 # go right

                elif v == vmin and h== hmax-1:
                    matrix[v,h] = output[i]
                    i += 1
                    v, h = v+1 , h # go down 

                elif h == hmax -1:
                    matrix[v,h] = output[i]
                    i += 1
                    v, h = v+1, h # go down

                else:
                    matrix[v,h] = output[i]
                    i += 1
                    v, h = v-1 , h+1 # go diagonally up-right

            elif (v+h) % 2 == 1:
                if v == vmax -1:
                    matrix[v,h] = output[i]
                    i += 1
                    v, h = v, h+1 # go right

                elif h == hmin and v != vmax -1:
                    matrix[v,h] = output[i]
                    i += 1
                    v, h = v+1, h # go down

                else:
                    matrix[v,h] = output[i]
                    i += 1
                    v, h = v+1, h-1 # go diagonally down-left

    return matrix 

    
# print(inverse_zigzag(output,*input.shape))
# print(input ==inverse_zigzag(output,*input.shape))