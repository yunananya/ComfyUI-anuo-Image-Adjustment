# LUT插件测试指南

## 测试步骤

### 1. 创建测试LUT文件

运行以下命令创建测试LUT文件：

```bash
python generate_lut.py
```

这将创建 `test_swap_rb.png` 文件，这个LUT会交换红色和蓝色通道。

### 2. 在ComfyUI中测试

1. 重启ComfyUI
2. 右键搜索 "LUT-anuo" 节点
3. 连接一个纯红色图片到输入端
4. 在 "LUT文件路径" 中输入测试LUT文件的完整路径，例如：
   ```
   h:/work/ComfyUI_LUT-anuo/test_swap_rb.png
   ```
5. 执行节点并查看输出

### 3. 预期结果

- 输入：纯红色图片 (R=255, G=0, B=0)
- 输出：纯蓝色图片 (R=0, G=0, B=255)

如果输出是蓝色，说明LUT正常工作。

### 4. 查看调试信息

在ComfyUI控制台中，你应该看到类似以下的日志：

```
[LUT-anuo] 开始处理 LUT 滤镜
[LUT-anuo] LUT文件路径: h:/work/ComfyUI_LUT-anuo/test_swap_rb.png
[LUTFilter] 原始路径: h:/work/ComfyUI_LUT-anuo/test_swap_rb.png
[LUTFilter] 绝对路径: h:/work/ComfyUI_LUT-anuo/test_swap_rb.png
[LUTFilter] 文件扩展名: .png
[LUTFilter] 检测到图片格式LUT
[LUTFilter] 开始加载图像LUT: h:/work/ComfyUI_LUT-anuo/test_swap_rb.png
[LUTFilter] LUT图片尺寸: (1024, 1024), 模式: RGB
[LUTFilter] LUT数据形状: (1024, 1024, 3), 范围: [0.000, 1.000]
[LUTFilter] 计算的LUT尺寸: 32, 图像尺寸: 1024x1024
[LUTFilter] LUT处理完成，形状: (32, 32, 32, 3)
[LUTFilter] LUT值范围: [0.000, 1.000]
[LUTFilter] 验证LUT: 采样几个点...
[LUTFilter]   LUT[0,0,0] = [0. 0. 0.]
[LUTFilter]   LUT[31,31,31] = [1. 1. 1.]
[LUTFilter]   LUT[16,16,16] = [0.5 0.5 0.5]
[LUTFilter] 开始应用LUT，输入图片形状: torch.Size([1, 512, 512, 3])
[LUTFilter] 图片numpy形状: (512, 512, 3), 范围: [0.0, 255.0]
[LUTFilter] 图片尺寸: 512x512, LUT尺寸: 32
[LUTFilter] LUT应用完成，输出形状: torch.Size([1, 3, 512, 512])
[LUTFilter] 输出范围: [0.000, 1.000]
[LUTFilter] 输入/输出差异: XX.XX
[LUT-anuo] LUT应用成功
```

### 5. 常见问题

#### 问题1: LUT路径为空
- 确保在 "LUT文件路径" 输入框中输入了完整的文件路径

#### 问题2: 文件不存在
- 检查文件路径是否正确
- 确保使用正斜杠 `/` 或双反斜杠 `\\`

#### 问题3: 差异很小，LUT没有生效
- 检查控制台日志中的 "输入/输出差异" 值
- 如果差异很小（<1.0），说明LUT可能没有正确应用
- 检查LUT文件是否是有效的Hald LUT格式

#### 问题4: 输出和输入完全一样
- 检查LUT文件是否正确加载
- 查看控制台日志中的LUT验证信息
- 确保LUT值范围在 [0.0, 1.0] 之间

### 6. 使用你自己的LUT文件

插件支持以下格式：
- **CUBE格式** (.cube) - 标准的3D LUT文本格式
- **图像格式** (.png, .jpg, .jpeg) - Hald LUT图像格式

只需将LUT文件的完整路径输入到 "LUT文件路径" 字段即可。
