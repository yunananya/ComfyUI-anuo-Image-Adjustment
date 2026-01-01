import torch
import numpy as np
from PIL import Image
import time
import os
from .color_adjustment import ColorAdjustment
from .grain import GrainFilter

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

TEMP_LUT_DIR = os.path.join(os.path.dirname(__file__), "LUT")
current_temp_lut_file = None


class LUTFilterNode:
    @classmethod
    def INPUT_TYPES(cls):
        lut_files = []
        if os.path.exists(TEMP_LUT_DIR):
            lut_files = sorted([f for f in os.listdir(TEMP_LUT_DIR) if f.lower().endswith('.cube')])
        
        return {
            "required": {
                "图片": ("IMAGE",),
            },
            "optional": {
                "LUT文件": (lut_files,),
                "伽马校正": ("BOOLEAN", {"default": True}),
                "裁剪值": ("BOOLEAN", {"default": True}),
                "强度": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 1.0, "step": 0.01}),
            },
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("图片",)
    FUNCTION = "apply_lut_filter"
    CATEGORY = "图像调整-anuo"
    
    def apply_lut_filter(self, 图片, LUT文件=None, 伽马校正=True, 裁剪值=True, 强度=1.0):
        global current_temp_lut_file
        
        print(f"[LUT滤镜-anuo] 开始处理 LUT 滤镜")
        print(f"[LUT滤镜-anuo] LUT文件: {LUT文件 if LUT文件 else '无'}")
        print(f"[LUT滤镜-anuo] 参数: gamma={伽马校正}, clip={裁剪值}, strength={强度}")
        
        if not LUT文件:
            print(f"[LUT滤镜-anuo] LUT文件为空，返回原图")
            return (图片,)
        
        try:
            from colour.io.luts.iridas_cube import read_LUT_IridasCube
            
            lut_path = os.path.join(TEMP_LUT_DIR, LUT文件)
            
            if not os.path.exists(lut_path):
                print(f"[LUT滤镜-anuo] 错误: LUT文件不存在: {lut_path}")
                return (图片,)
            
            lut = read_LUT_IridasCube(lut_path)
            lut.name = LUT文件
            
            if 裁剪值:
                if lut.domain[0].max() == lut.domain[0].min() and lut.domain[1].max() == lut.domain[1].min():
                    lut.table = np.clip(lut.table, lut.domain[0, 0], lut.domain[1, 0])
                else:
                    if len(lut.table.shape) == 2:
                        for dim in range(3):
                            lut.table[:, dim] = np.clip(lut.table[:, dim], lut.domain[0, dim], lut.domain[1, dim])
                    else:
                        for dim in range(3):
                            lut.table[:, :, :, dim] = np.clip(lut.table[:, :, :, dim], lut.domain[0, dim], lut.domain[1, dim])
            
            print(f"[LUT滤镜-anuo] LUT形状: {lut.table.shape}")
            print(f"[LUT滤镜-anuo] LUT域: {lut.domain}")
            
            device = 图片.device
            out = []
            
            for img in 图片:
                lut_img = img.cpu().numpy().copy()
                
                is_non_default_domain = not np.array_equal(lut.domain, np.array([[0., 0., 0.], [1., 1., 1.]]))
                dom_scale = None
                if is_non_default_domain:
                    dom_scale = lut.domain[1] - lut.domain[0]
                    lut_img = lut_img * dom_scale + lut.domain[0]
                if 伽马校正:
                    lut_img = lut_img ** (1/2.2)
                lut_img = lut.apply(lut_img)
                if 伽马校正:
                    lut_img = lut_img ** (2.2)
                if is_non_default_domain:
                    lut_img = (lut_img - lut.domain[0]) / dom_scale
                
                lut_img = torch.from_numpy(lut_img).to(device)
                if 强度 < 1.0:
                    lut_img = 强度 * lut_img + (1 - 强度) * img
                out.append(lut_img)
            
            result = torch.stack(out)
            print(f"[LUT滤镜-anuo] 输出形状: {result.shape}, 范围: [{result.min():.3f}, {result.max():.3f}]")
            return (result,)
        except Exception as e:
            print(f"[LUT滤镜-anuo] 错误: {e}")
            import traceback
            traceback.print_exc()
            return (图片,)


class ColorAdjustmentNode:
    @classmethod
    def INPUT_TYPES(cls):
        mode_list = ["RGB", "lum + sat", "mono", "luminance", "saturation"]
        return {
            "required": {
                "图片": ("IMAGE",),
            },
            "optional": {
                "强度": ("INT", {"default": 100, "min": 0, "max": 100, "step": 1}),
                "亮度": ("INT", {"default": 0, "min": -100, "max": 100, "step": 1}),
                "对比度": ("INT", {"default": 0, "min": -100, "max": 100, "step": 1}),
                "饱和度": ("INT", {"default": 0, "min": -100, "max": 100, "step": 1}),
                "红色": ("INT", {"default": 0, "min": -100, "max": 100, "step": 1}),
                "绿色": ("INT", {"default": 0, "min": -100, "max": 100, "step": 1}),
                "蓝色": ("INT", {"default": 0, "min": -100, "max": 100, "step": 1}),
                "模式": (mode_list,),
                "遮罩": ("MASK",),
            },
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("图片",)
    FUNCTION = "apply_color_adjustment"
    CATEGORY = "图像调整-anuo"
    
    def apply_color_adjustment(self, 图片, 强度=100, 亮度=0, 对比度=0, 饱和度=0, 红色=0, 绿色=0, 蓝色=0, 模式="RGB", 遮罩=None):
        print(f"[ColorAdjustment-anuo] 开始调整颜色")
        print(f"[ColorAdjustment-anuo] 参数: 强度={强度}, 亮度={亮度}, 对比度={对比度}, 饱和度={饱和度}, 红色={红色}, 绿色={绿色}, 蓝色={蓝色}, 模式={模式}")
        
        try:
            result = ColorAdjustment.adjust_color(图片, 强度=强度, 亮度=亮度, 对比度=对比度, 饱和度=饱和度, 红色=红色, 绿色=绿色, 蓝色=蓝色, mode=模式, mask=遮罩)
            print(f"[ColorAdjustment-anuo] 颜色调整成功")
            return (result,)
        except Exception as e:
            print(f"[ColorAdjustment-anuo] 错误: {e}")
            import traceback
            traceback.print_exc()
            return (图片,)


class GrainNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "图片": ("IMAGE",),
                "噪点强度": ("FLOAT", {"default": 0.5, "min": 0, "max": 1, "step": 0.01}),
                "噪点缩放": ("FLOAT", {"default": 1, "min": 0.1, "max": 10, "step": 0.1}),
                "噪点饱和度": ("FLOAT", {"default": 1, "min": 0, "max": 1, "step": 0.01}),
            },
            "optional": {},
        }
    
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("图片",)
    FUNCTION = "add_grain"
    CATEGORY = "图像调整-anuo"
    
    def add_grain(self, 图片, 噪点强度=0.5, 噪点缩放=1, 噪点饱和度=1):
        print(f"[Grain-anuo] 开始添加噪点")
        print(f"[Grain-anuo] 参数: 强度={噪点强度}, 缩放={噪点缩放}, 饱和度={噪点饱和度}")
        
        ret_images = []
        
        try:
            for i in range(len(图片)):
                _canvas = GrainFilter.tensor2pil(torch.unsqueeze(图片[i], 0)).convert('RGB')
                _canvas = GrainFilter.add_grain(_canvas, 噪点缩放, 噪点强度, 噪点饱和度, toe=0, seed=int(time.time()) + i)
                ret_images.append(GrainFilter.pil2tensor(_canvas))
            
            result = torch.cat(ret_images, dim=0)
            print(f"[Grain-anuo] 噪点添加成功，处理了 {len(ret_images)} 张图片")
            return (result,)
        except Exception as e:
            print(f"[Grain-anuo] 错误: {e}")
            import traceback
            traceback.print_exc()
            return (图片,)
