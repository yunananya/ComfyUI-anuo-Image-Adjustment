import torch
import numpy as np
from PIL import Image

WEB_DIRECTORY = "js"

from .nodes import LUTFilterNode, ColorAdjustmentNode, GrainNode
from . import server

NODE_CLASS_MAPPINGS = {
    "LUTFilter": LUTFilterNode,
    "ColorAdjustment": ColorAdjustmentNode,
    "Grain": GrainNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "LUTFilter": "LUT滤镜-anuo",
    "ColorAdjustment": "图像调色-anuo",
    "Grain": "增加噪点-anuo",
}

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']


