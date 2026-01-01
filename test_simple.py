import numpy as np

def test_lut_logic():
    """测试LUT应用逻辑"""
    print("测试LUT应用逻辑")
    print("="*60)
    
    lut_size = 32
    lut = np.zeros((lut_size, lut_size, lut_size, 3), dtype=np.float32)
    
    for r in range(lut_size):
        for g in range(lut_size):
            for b in range(lut_size):
                lut[r, g, b, 0] = b / (lut_size - 1)  # R = B (交换红色和蓝色)
                lut[r, g, b, 1] = g / (lut_size - 1)  # G = G
                lut[r, g, b, 2] = r / (lut_size - 1)  # B = R
    
    print(f"LUT形状: {lut.shape}")
    print(f"LUT范围: [{lut.min():.3f}, {lut.max():.3f}]")
    
    test_pixel = np.array([255.0, 0.0, 0.0])  # 纯红色
    
    r_idx = min(int(test_pixel[0] / 255.0 * (lut_size - 1)), lut_size - 1)
    g_idx = min(int(test_pixel[1] / 255.0 * (lut_size - 1)), lut_size - 1)
    b_idx = min(int(test_pixel[2] / 255.0 * (lut_size - 1)), lut_size - 1)
    
    result = lut[r_idx, g_idx, b_idx] * 255
    
    print(f"\n输入像素: R={test_pixel[0]:.0f}, G={test_pixel[1]:.0f}, B={test_pixel[2]:.0f}")
    print(f"索引: R={r_idx}, G={g_idx}, B={b_idx}")
    print(f"输出像素: R={result[0]:.0f}, G={result[1]:.0f}, B={result[2]:.0f}")
    
    if result[2] > 200 and result[0] < 50:
        print("\n✓ LUT逻辑正确！红色变成了蓝色")
        return True
    else:
        print("\n✗ LUT逻辑错误！")
        return False

if __name__ == "__main__":
    test_lut_logic()
