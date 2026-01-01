import torch
import numpy as np
from PIL import Image
import os

def create_test_lut():
    """创建一个简单的测试LUT，将红色变成蓝色"""
    lut_size = 32
    lut = np.zeros((lut_size, lut_size, lut_size, 3), dtype=np.float32)
    
    for r in range(lut_size):
        for g in range(lut_size):
            for b in range(lut_size):
                lut[r, g, b, 0] = b / (lut_size - 1)  # R = B
                lut[r, g, b, 1] = g / (lut_size - 1)  # G = G
                lut[r, g, b, 2] = r / (lut_size - 1)  # B = R
    
    return lut

def apply_lut(image_np, lut):
    """应用LUT到图像"""
    h, w = image_np.shape[:2]
    lut_size = lut.shape[0]
    result = np.zeros_like(image_np, dtype=np.float32)
    
    for i in range(h):
        for j in range(w):
            r, g, b = image_np[i, j]
            
            r_idx = min(int(r / 255.0 * (lut_size - 1)), lut_size - 1)
            g_idx = min(int(g / 255.0 * (lut_size - 1)), lut_size - 1)
            b_idx = min(int(b / 255.0 * (lut_size - 1)), lut_size - 1)
            
            result[i, j] = lut[r_idx, g_idx, b_idx] * 255
    
    return np.clip(result, 0, 255).astype(np.uint8)

def test_lut_effect():
    """测试LUT效果"""
    print("创建测试LUT...")
    lut = create_test_lut()
    print(f"LUT形状: {lut.shape}")
    print(f"LUT范围: [{lut.min():.3f}, {lut.max():.3f}]")
    
    print("\n创建测试图像（纯红色）...")
    test_image = np.zeros((100, 100, 3), dtype=np.uint8)
    test_image[:, :, 0] = 255  # 红色通道
    
    print(f"原始图像: R={test_image[50, 50, 0]}, G={test_image[50, 50, 1]}, B={test_image[50, 50, 2]}")
    
    print("\n应用LUT...")
    result = apply_lut(test_image, lut)
    
    print(f"处理后图像: R={result[50, 50, 0]}, G={result[50, 50, 1]}, B={result[50, 50, 2]}")
    
    if result[50, 50, 2] > 200 and result[50, 50, 0] < 50:
        print("\n✓ LUT应用成功！红色变成了蓝色")
    else:
        print("\n✗ LUT应用失败！")
    
    return result

if __name__ == "__main__":
    test_lut_effect()
