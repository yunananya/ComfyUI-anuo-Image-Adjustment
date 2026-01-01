import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lut_filter import LUTFilter

def test_lut_loading(lut_path):
    print(f"\n{'='*60}")
    print(f"测试LUT文件加载")
    print(f"{'='*60}")
    print(f"文件路径: {lut_path}")
    print(f"文件存在: {os.path.exists(lut_path)}")
    
    if os.path.exists(lut_path):
        print(f"文件大小: {os.path.getsize(lut_path)} 字节")
        print(f"文件扩展名: {os.path.splitext(lut_path)[1]}")
        
        try:
            lut = LUTFilter.load_lut(lut_path)
            print(f"\n✓ LUT加载成功!")
            print(f"  形状: {lut.shape}")
            print(f"  范围: [{lut.min():.3f}, {lut.max():.3f}]")
            return True
        except Exception as e:
            print(f"\n✗ LUT加载失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    else:
        print(f"\n✗ 文件不存在!")
        return False

if __name__ == "__main__":
    print("LUT文件加载测试工具")
    print("="*60)
    
    if len(sys.argv) > 1:
        lut_path = sys.argv[1]
    else:
        lut_path = input("\n请输入LUT文件路径: ")
    
    test_lut_loading(lut_path)
