# ComfyUI LUT-anuo 插件 - 存档点

## 项目状态

**日期**: 2025-12-27
**版本**: v1.0
**状态**: 已完成并使用colour-science库重写

## 文件结构

```
ComfyUI_LUT-anuo/
├── __init__.py              # 插件注册文件
├── nodes.py                 # ComfyUI节点定义
├── lut_filter.py            # LUT处理核心逻辑
├── requirements.txt         # Python依赖
├── README.md              # 使用说明
├── TESTING.md             # 测试指南
├── test_lut.py           # LUT加载测试工具
├── test_lut_effect.py     # LUT效果测试工具
├── test_simple.py         # 简单测试工具
├── create_test_luts.py    # 创建测试LUT
├── generate_lut.py       # 生成测试LUT
└── make_test_lut.py      # 制作测试LUT
```

## 核心功能

### 1. 支持的LUT格式
- **CUBE格式** (.cube) - 使用colour-science库解析
- **图像格式** (.png, .jpg, .jpeg) - Hald LUT格式

### 2. 节点参数

#### 必需参数
- `图片` - 输入图像（ComfyUI IMAGE类型）
- `LUT文件路径` - LUT文件的完整路径

#### 可选参数
- `伽马校正` (BOOLEAN, 默认: True) - 是否应用伽马校正
- `裁剪值` (BOOLEAN, 默认: True) - 是否裁剪超出范围的值
- `强度` (FLOAT, 默认: 1.0, 范围: 0.0-1.0) - LUT效果的强度

### 3. 技术实现

#### LUT加载
- CUBE格式：使用`colour.io.luts.iridas_cube.read_LUT_IridasCube`
- 图像格式：解析Hald LUT图像格式

#### LUT应用
- 支持gamma校正（2.2）
- 支持非默认域的LUT
- 支持强度混合

## 安装步骤

1. 将`ComfyUI_LUT-anuo`文件夹复制到ComfyUI的`custom_nodes`目录
2. 安装依赖：
   ```bash
   pip install colour-science
   ```
   或
   ```bash
   pip install -r custom_nodes/ComfyUI_LUT-anuo/requirements.txt
   ```
3. 重启ComfyUI

## 使用方法

1. 在ComfyUI中右键搜索"LUT-anuo"
2. 连接图像节点到"图片"输入端
3. 在"LUT文件路径"中输入LUT文件的完整路径
4. （可选）调整伽马校正、裁剪值和强度参数
5. 执行节点

## 调试信息

插件会输出详细的调试信息到ComfyUI控制台：

```
[LUT-anuo] 开始处理 LUT 滤镜
[LUT-anuo] LUT文件路径: /path/to/lut.cube
[LUT-anuo] 参数: gamma=True, clip=True, strength=1.0
[LUTFilter] 原始路径: /path/to/lut.cube
[LUTFilter] 绝对路径: /path/to/lut.cube
[LUTFilter] 文件扩展名: .cube
[LUTFilter] 检测到CUBE格式LUT
[LUTFilter] 开始解析CUBE文件
[LUTFilter] CUBE LUT加载成功
[LUTFilter] LUT名称: lut_name
[LUTFilter] LUT形状: (32, 32, 32, 3)
[LUTFilter] LUT域: [[0. 0. 0.] [1. 1. 1.]]
[LUTFilter] 开始应用LUT，输入图片形状: torch.Size([1, 512, 512, 3])
[LUTFilter] 参数: gamma=True, clip=True, strength=1.0
[LUTFilter] 使用colour库应用LUT
[LUTFilter] LUT应用完成，输出形状: torch.Size([1, 3, 512, 512])
[LUTFilter] 输出范围: [0.000, 1.000]
[LUT-anuo] LUT应用成功
```

## 已知问题

1. **依赖要求** - 需要安装colour-science库
2. **路径格式** - 建议使用正斜杠`/`或双反斜杠`\\`
3. **性能** - 大尺寸图像处理可能较慢

## 测试工具

插件包含多个测试工具：
- `test_lut.py` - 测试LUT文件加载
- `test_simple.py` - 简单的LUT逻辑测试
- `generate_lut.py` - 生成测试LUT文件

## 参考实现

本插件参考了comfyui_essentials的LUT实现：
- 使用colour-science库处理CUBE LUT
- 支持gamma校正
- 支持强度控制
- 支持非默认域的LUT

## 更新历史

### v1.0 (2025-12-27)
- 初始版本
- 支持CUBE和图像格式LUT
- 添加伽马校正、裁剪值和强度控制
- 使用colour-science库重写LUT处理逻辑
- 添加详细的调试信息

## 许可证

本插件参考了以下开源项目：
- comfyui_essentials (MIT License)
- pycubelut (MIT License)
- colour-science (BSD 3-Clause License)
