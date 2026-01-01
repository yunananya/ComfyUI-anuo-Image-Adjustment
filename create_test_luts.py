import numpy as np
from PIL import Image

def create_identity_lut():
    """创建一个identity LUT（不改变颜色）"""
    lut_size = 32
    lut = np.zeros((lut_size, lut_size, lut_size, 3), dtype=np.float32)
    
    for r in range(lut_size):
        for g in range(lut_size):
            for b in range(lut_size):
                lut[r, g, b, 0] = r / (lut_size - 1)
                lut[r, g, b, 1] = g / (lut_size - 1)
                lut[r, g, b, 2] = b / (lut_size - 1)
    
    return lut

def create_swap_rb_lut():
    """创建一个交换红色和蓝色的LUT"""
    lut_size = 32
    lut = np.zeros((lut_size, lut_size, lut_size, 3), dtype=np.float32)
    
    for r in range(lut_size):
        for g in range(lut_size):
            for b in range(lut_size):
                lut[r, g, b, 0] = b / (lut_size - 1)  # R = B
                lut[r, g, b, 1] = g / (lut_size - 1)  # G = G
                lut[r, g, b, 2] = r / (lut_size - 1)  # B = R
    
    return lut

def lut_to_hald_image(lut):
    """将3D LUT转换为Hald图像格式"""
    lut_size = lut.shape[0]
    hald_size = lut_size * lut_size
    
    hald_image = np.zeros((hald_size, hald_size, 3), dtype=np.float32)
    
    for r in range(lut_size):
        for g in range(lut_size):
            for b in range(lut_size):
                block_size = lut_size
                
                block_row = b // block_size
                block_col = b % block_size
                
                x = block_col * block_size + r
                y = block_row * block_size + g
                
                hald_image[y, x] = lut[r, g, b]
    
    return (hald_image * 255).astype(np.uint8)

def create_test_luts():
    """创建测试LUT文件"""
    print("创建identity LUT...")
    identity_lut = create_identity_lut()
    identity_image = lut_to_hald_image(identity_lut)
    Image.fromarray(identity_image).save("identity_lut.png")
    print("已保存: identity_lut.png")
    
    print("\n创建交换RB的LUT...")
    swap_lut = create_swap_rb_lut()
    swap_image = lut_to_hald_image(swap_lut)
    Image.fromarray(swap_image).save("swap_rb_lut.png")
    print("已保存: swap_rb_lut.png")
    
    print("\n测试LUT文件已创建！")
    print("请在ComfyUI中使用这些LUT文件测试：")
    print("1. identity_lut.png - 应该不改变图像")
    print("2. swap_rb_lut.png - 应该交换红色和蓝色")

if __name__ == "__main__":
    create_test_luts()
