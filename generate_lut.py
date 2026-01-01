import numpy as np
from PIL import Image

lut_size = 32
hald_size = lut_size * lut_size

hald_image = np.zeros((hald_size, hald_size, 3), dtype=np.uint8)

for r in range(lut_size):
    for g in range(lut_size):
        for b in range(lut_size):
            block_size = lut_size
            
            block_row = b // block_size
            block_col = b % block_size
            
            x = block_col * block_size + r
            y = block_row * block_size + g
            
            hald_image[y, x, 0] = int(b / (lut_size - 1) * 255)  # R = B (交换红色和蓝色)
            hald_image[y, x, 1] = int(g / (lut_size - 1) * 255)  # G = G
            hald_image[y, x, 2] = int(r / (lut_size - 1) * 255)  # B = R

Image.fromarray(hald_image).save("test_swap_rb.png")
print("已创建 test_swap_rb.png - 这个LUT会交换红色和蓝色通道")
