import server as comfy_server
import os
from aiohttp import web

TEMP_LUT_DIR = os.path.join(os.path.dirname(__file__), "LUT")

@comfy_server.PromptServer.instance.routes.post("/upload_lut")
async def upload_lut(request):
    try:
        print(f"[LUT滤镜-anuo] 收到上传请求")
        data = await request.json()
        filename = data.get("filename")
        content = data.get("content")
        
        print(f"[LUT滤镜-anuo] 文件名: {filename}, 内容长度: {len(content) if content else 0}")
        
        if not filename or not content:
            print(f"[LUT滤镜-anuo] 错误: 缺少文件名或内容")
            return web.json_response({"error": "Missing filename or content"}, status=400)
        
        if not filename.lower().endswith('.cube'):
            print(f"[LUT滤镜-anuo] 错误: 文件格式不正确")
            return web.json_response({"error": "Only .cube files are allowed"}, status=400)
        
        if not os.path.exists(TEMP_LUT_DIR):
            os.makedirs(TEMP_LUT_DIR)
            print(f"[LUT滤镜-anuo] 创建临时LUT目录: {TEMP_LUT_DIR}")
        
        existing_files = [f for f in os.listdir(TEMP_LUT_DIR) if f.lower().endswith('.cube')]
        if len(existing_files) >= 20:
            existing_files_with_time = [(f, os.path.getctime(os.path.join(TEMP_LUT_DIR, f))) for f in existing_files]
            existing_files_with_time.sort(key=lambda x: x[1])
            oldest_file = existing_files_with_time[0][0]
            oldest_file_path = os.path.join(TEMP_LUT_DIR, oldest_file)
            os.remove(oldest_file_path)
            print(f"[LUT滤镜-anuo] 超过20个文件，删除最早文件: {oldest_file}")
        
        temp_file_path = os.path.join(TEMP_LUT_DIR, filename)
        
        with open(temp_file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"[LUT滤镜-anuo] LUT文件保存成功: {temp_file_path}")
        return web.json_response({"success": True, "filename": filename, "path": temp_file_path})
    except Exception as e:
        print(f"[LUT滤镜-anuo] 保存错误: {e}")
        import traceback
        traceback.print_exc()
        return web.json_response({"error": str(e)}, status=500)


@comfy_server.PromptServer.instance.routes.post("/clear_lut")
async def clear_lut(request):
    try:
        print(f"[LUT滤镜-anuo] 收到清除LUT请求")
        data = await request.json()
        filename = data.get("filename")
        
        if not filename:
            print(f"[LUT滤镜-anuo] 错误: 缺少文件名")
            return web.json_response({"error": "Missing filename"}, status=400)
        
        temp_file_path = os.path.join(TEMP_LUT_DIR, filename)
        
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
            print(f"[LUT滤镜-anuo] LUT文件已删除: {temp_file_path}")
            return web.json_response({"success": True, "filename": filename})
        else:
            print(f"[LUT滤镜-anuo] 文件不存在: {temp_file_path}")
            return web.json_response({"success": True, "filename": filename, "message": "File not found"})
    except Exception as e:
        print(f"[LUT滤镜-anuo] 清除错误: {e}")
        import traceback
        traceback.print_exc()
        return web.json_response({"error": str(e)}, status=500)
