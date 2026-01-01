import torch
import numpy as np
from PIL import Image, ImageEnhance, ImageChops


class ColorAdjustment:
    @staticmethod
    def balance_to_gamma(balance: int) -> float:
        if balance >= 0:
            return 1.0 - balance / 200.0
        else:
            return 1.0 - balance / 100.0
    
    @staticmethod
    def tensor2pil(t_image: torch.Tensor) -> Image:
        return Image.fromarray(np.clip(255.0 * t_image.cpu().numpy().squeeze(), 0, 255).astype(np.uint8))
    
    @staticmethod
    def pil2tensor(image: Image) -> torch.Tensor:
        return torch.from_numpy(np.array(image).astype(np.float32) / 255.0).unsqueeze(0)
    
    @staticmethod
    def gamma_trans(image, gamma):
        array = np.array(image).astype(np.float32) / 255.0
        array = np.power(array, gamma)
        array = (array * 255).astype(np.uint8)
        return Image.fromarray(array, mode='L')
    
    @staticmethod
    def blend_images(orig_image, new_image, opacity):
        if opacity >= 100:
            return new_image
        if opacity <= 0:
            return orig_image
        
        orig_array = np.array(orig_image).astype(np.float32) / 255.0
        new_array = np.array(new_image).astype(np.float32) / 255.0
        
        alpha = opacity / 100.0
        blended = new_array * alpha + orig_array * (1 - alpha)
        blended = (blended * 255).astype(np.uint8)
        return Image.fromarray(blended)
    
    @staticmethod
    def adjust_color(image_tensor, 强度=100, 亮度=0, 对比度=0, 饱和度=0, 红色=0, 绿色=0, 蓝色=0, mode="RGB", mask=None):
        print(f"[ColorAdjustment] 开始调整颜色")
        print(f"[ColorAdjustment] 强度={强度}, 亮度={亮度}, 对比度={对比度}, 饱和度={饱和度}, 红色={红色}, 绿色={绿色}, 蓝色={蓝色}, mode={mode}")
        
        if 亮度 < 0:
            brightness_offset = 亮度 / 100 + 1
        else:
            brightness_offset = 亮度 / 50 + 1
        
        if 对比度 < 0:
            contrast_offset = 对比度 / 100 + 1
        else:
            contrast_offset = 对比度 / 50 + 1
        
        if 饱和度 < 0:
            saturation_offset = 饱和度 / 100 + 1
        else:
            saturation_offset = 饱和度 / 50 + 1
        
        l_images = []
        l_masks = []
        ret_images = []
        
        for l in image_tensor:
            l_images.append(torch.unsqueeze(l, 0))
        
        if mask is None:
            for m in l_images:
                l_masks.append(ColorAdjustment.tensor2pil(m).convert('L'))
        else:
            if mask.dim() == 2:
                mask = torch.unsqueeze(mask, 0)
            for m in mask:
                l_masks.append(ColorAdjustment.tensor2pil(torch.unsqueeze(m, 0)).convert('L'))
        
        max_batch = max(len(l_images), len(l_masks))
        for i in range(max_batch):
            _image = l_images[i] if i < len(l_images) else l_images[-1]
            _mask = l_masks[i] if i < len(l_masks) else l_masks[-1]
            orig_image = ColorAdjustment.tensor2pil(_image)
            
            ret_image = orig_image.copy()
            
            if (红色 != 0 or 绿色 != 0 or 蓝色 != 0) and mode != "mono":
                r, g, b = ret_image.split()
                if 红色 != 0:
                    gamma = ColorAdjustment.balance_to_gamma(红色)
                    r = ColorAdjustment.gamma_trans(r, gamma)
                if 绿色 != 0:
                    gamma = ColorAdjustment.balance_to_gamma(绿色)
                    g = ColorAdjustment.gamma_trans(g, gamma)
                if 蓝色 != 0:
                    gamma = ColorAdjustment.balance_to_gamma(蓝色)
                    b = ColorAdjustment.gamma_trans(b, gamma)
                ret_image = Image.merge('RGB', (r, g, b))
            
            if 亮度 != 0:
                brightness_enhancer = ImageEnhance.Brightness(ret_image)
                ret_image = brightness_enhancer.enhance(factor=brightness_offset)
            
            if 对比度 != 0:
                contrast_enhancer = ImageEnhance.Contrast(ret_image)
                ret_image = contrast_enhancer.enhance(factor=contrast_offset)
            
            if 饱和度 != 0:
                color_enhancer = ImageEnhance.Color(ret_image)
                ret_image = color_enhancer.enhance(factor=saturation_offset)
            
            ret_image = ColorAdjustment.blend_images(orig_image, ret_image, 强度)
            ret_image.paste(orig_image, mask=ImageChops.invert(_mask))
            
            if orig_image.mode == 'RGBA':
                ret_image = ret_image.convert('RGBA')
            
            ret_images.append(ColorAdjustment.pil2tensor(ret_image))
        
        result = torch.cat(ret_images, dim=0)
        
        print(f"[ColorAdjustment] 输出形状: {result.shape}, 范围: [{result.min():.3f}, {result.max():.3f}]")
        print(f"[ColorAdjustment] 颜色调整完成")
        
        return result
