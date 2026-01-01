import torch
import numpy as np
from PIL import Image
import os


class LUTFilter:
    @staticmethod
    def load_lut(lut_path):
        print(f"[LUTFilter] 原始路径: {lut_path}")
        
        lut_path = os.path.abspath(lut_path)
        print(f"[LUTFilter] 绝对路径: {lut_path}")
        
        if not os.path.exists(lut_path):
            raise FileNotFoundError(f"LUT file not found: {lut_path}")
        
        file_ext = os.path.splitext(lut_path)[1].lower()
        print(f"[LUTFilter] 文件扩展名: {file_ext}")
        
        if file_ext == '.cube':
            print(f"[LUTFilter] 检测到CUBE格式LUT")
            return LUTFilter._load_cube_lut(lut_path)
        else:
            print(f"[LUTFilter] 检测到图片格式LUT")
            return LUTFilter._load_image_lut(lut_path)
    
    @staticmethod
    def load_cube_lut_from_content(content):
        try:
            lines = content.split('\n')

            lut_data = []
            size = 0
            domain_min = [0.0, 0.0, 0.0]
            domain_max = [1.0, 1.0, 1.0]

            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                if line.lower().startswith('lut_3d_size'):
                    size = int(line.split()[1])
                    continue

                if line.lower().startswith('title'):
                    continue

                if line.lower().startswith('domain_min'):
                    parts = line.split()
                    if len(parts) >= 4:
                        domain_min = [float(parts[1]), float(parts[2]), float(parts[3])]
                    continue

                if line.lower().startswith('domain_max'):
                    parts = line.split()
                    if len(parts) >= 4:
                        domain_max = [float(parts[1]), float(parts[2]), float(parts[3])]
                    continue

                parts = line.split()
                if len(parts) >= 3:
                    try:
                        r = float(parts[0])
                        g = float(parts[1])
                        b = float(parts[2])
                        lut_data.append([r, g, b])
                    except ValueError:
                        continue

            if len(lut_data) != size ** 3:
                print(f"[LUTFilter] LUT数据不匹配: 期望 {size**3} 个点，实际 {len(lut_data)} 个点")
                return None

            lut_array = np.array(lut_data).reshape(size, size, size, 3)
            
            print(f"[LUTFilter] LUT尺寸: {size}")
            print(f"[LUTFilter] LUT域: [{domain_min}, {domain_max}]")
            print(f"[LUTFilter] LUT值范围: [{lut_array.min():.3f}, {lut_array.max():.3f}]")

            return lut_array, domain_min, domain_max

        except Exception as e:
            print(f"[LUTFilter] 解析LUT失败: {e}")
            return None
    
    @staticmethod
    def _load_cube_lut(lut_path):
        print(f"[LUTFilter] 开始解析CUBE文件")
        
        try:
            from colour.io.luts.iridas_cube import read_LUT_IridasCube
            lut = read_LUT_IridasCube(lut_path)
            print(f"[LUTFilter] CUBE LUT加载成功")
            print(f"[LUTFilter] LUT名称: {lut.name}")
            print(f"[LUTFilter] LUT形状: {lut.table.shape}")
            print(f"[LUTFilter] LUT域: {lut.domain}")
            return lut
        except ImportError:
            print(f"[LUTFilter] 错误: colour-science库未安装")
            print(f"[LUTFilter] 请运行: pip install colour-science")
            raise
        except Exception as e:
            print(f"[LUTFilter] 错误: 无法解析CUBE文件 - {e}")
            import traceback
            traceback.print_exc()
            raise
    
    @staticmethod
    def _load_image_lut(lut_path):
        print(f"[LUTFilter] 开始加载图像LUT: {lut_path}")
        
        try:
            lut_image = Image.open(lut_path)
            print(f"[LUTFilter] LUT图片尺寸: {lut_image.size}, 模式: {lut_image.mode}")
        except Exception as e:
            print(f"[LUTFilter] 错误: 无法打开图像文件 - {e}")
            raise
        
        try:
            if lut_image.mode != 'RGB':
                print(f"[LUTFilter] 转换图像模式: {lut_image.mode} -> RGB")
                lut_image = lut_image.convert('RGB')
            
            lut_data = np.array(lut_image, dtype=np.float32) / 255.0
            print(f"[LUTFilter] LUT数据形状: {lut_data.shape}, 范围: [{lut_data.min():.3f}, {lut_data.max():.3f}]")
        except Exception as e:
            print(f"[LUTFilter] 错误: 无法转换图像数据 - {e}")
            raise
        
        if lut_data.ndim == 2:
            lut_data = lut_data[:, :, np.newaxis]
        
        h, w = lut_data.shape[:2]
        
        lut_size = int(round(h ** 0.5))
        print(f"[LUTFilter] 计算的LUT尺寸: {lut_size}, 图像尺寸: {h}x{w}")
        
        if lut_size < 2:
            lut_size = 64
        
        lut = np.zeros((lut_size, lut_size, lut_size, 3), dtype=np.float32)
        
        for r in range(lut_size):
            for g in range(lut_size):
                for b in range(lut_size):
                    block_size = lut_size
                    
                    block_row = b // block_size
                    block_col = b % block_size
                    
                    x = block_col * block_size + r
                    y = block_row * block_size + g
                    
                    if y < h and x < w:
                        lut[r, g, b] = lut_data[y, x]
        
        print(f"[LUTFilter] LUT处理完成，形状: {lut.shape}")
        print(f"[LUTFilter] LUT值范围: [{lut.min():.3f}, {lut.max():.3f}]")
        
        print(f"[LUTFilter] 验证LUT: 采样几个点...")
        print(f"  LUT[0,0,0] = {lut[0,0,0]}")
        print(f"  LUT[{lut_size-1},{lut_size-1},{lut_size-1}] = {lut[lut_size-1,lut_size-1,lut_size-1]}")
        print(f"  LUT[{lut_size//2},{lut_size//2},{lut_size//2}] = {lut[lut_size//2,lut_size//2,lut_size//2]}")
        
        return lut
    
    @staticmethod
    def apply_lut(image_tensor, lut, gamma_correction=True, clip_values=True, strength=1.0):
        print(f"[LUTFilter] 开始应用LUT，输入图片形状: {image_tensor.shape}")
        print(f"[LUTFilter] 参数: gamma={gamma_correction}, clip={clip_values}, strength={strength}")
        
        device = image_tensor.device
        
        if image_tensor.dim() == 4:
            image_tensor = image_tensor.squeeze(0)
        
        if image_tensor.shape[0] == 1:
            image_tensor = image_tensor.repeat(3, 1, 1)
        elif image_tensor.shape[0] == 4:
            image_tensor = image_tensor[:3]
        
        out = []
        
        for img in image_tensor:
            lut_img = img.cpu().numpy().copy()
            print(f"[LUTFilter] 处理图像，形状: {lut_img.shape}, 范围: [{lut_img.min():.3f}, {lut_img.max():.3f}]")
            
            if hasattr(lut, 'apply'):
                print(f"[LUTFilter] 使用colour库应用LUT")
                
                is_non_default_domain = not np.array_equal(lut.domain, np.array([[0., 0., 0.], [1., 1., 1.]]))
                dom_scale = None
                if is_non_default_domain:
                    dom_scale = lut.domain[1] - lut.domain[0]
                    lut_img = lut_img * dom_scale + lut.domain[0]
                
                if gamma_correction:
                    lut_img = lut_img ** (1/2.2)
                
                lut_img = lut.apply(lut_img)
                
                if gamma_correction:
                    lut_img = lut_img ** (2.2)
                
                if is_non_default_domain:
                    lut_img = (lut_img - lut.domain[0]) / dom_scale
            else:
                print(f"[LUTFilter] 使用自定义LUT应用")
                h, w = lut_img.shape[:2]
                lut_size = lut.shape[0]
                
                result = np.zeros_like(lut_img, dtype=np.float32)
                
                for i in range(h):
                    for j in range(w):
                        r, g, b = lut_img[i, j]
                        
                        r_idx = min(int(r / 255.0 * (lut_size - 1)), lut_size - 1)
                        g_idx = min(int(g / 255.0 * (lut_size - 1)), lut_size - 1)
                        b_idx = min(int(b / 255.0 * (lut_size - 1)), lut_size - 1)
                        
                        result[i, j] = lut[r_idx, g_idx, b_idx] * 255
                
                lut_img = np.clip(result, 0, 255).astype(np.uint8) / 255.0
            
            if clip_values and not hasattr(lut, 'apply'):
                lut_img = np.clip(lut_img, 0.0, 1.0)
            
            lut_img = torch.from_numpy(lut_img).to(device)
            
            if strength < 1.0:
                lut_img = strength * lut_img + (1 - strength) * img
            
            out.append(lut_img)
        
        out = torch.stack(out)
        
        print(f"[LUTFilter] LUT应用完成，输出形状: {out.shape}")
        print(f"[LUTFilter] 输出范围: [{out.min():.3f}, {out.max():.3f}]")
        
        return out.unsqueeze(0)
