import { app } from "../../scripts/app.js";

let currentLutFile = null;

app.registerExtension({
    name: "ComfyUI-anuo-ImageAdjustment.LUTFilter",
    
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name === "LUTFilter") {
            const onNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function() {
                const r = onNodeCreated ? onNodeCreated.apply(this, arguments) : undefined;
                
                const lutWidget = this.widgets.find(w => w.name === "LUT文件");
                
                if (lutWidget) {
                    const fileInput = document.createElement("input");
                    
                    async function doUpload(file) {
                        const reader = new FileReader();
                        reader.onload = async (e) => {
                            const content = e.target.result;
                            const filename = file.name;
                            
                            try {
                                const response = await fetch("/upload_lut", {
                                    method: "POST",
                                    headers: {
                                        "Content-Type": "application/json",
                                    },
                                    body: JSON.stringify({
                                        filename: filename,
                                        content: content
                                    })
                                });
                                
                                const text = await response.text();
                                console.log("服务器响应:", text);
                                
                                let result;
                                try {
                                    result = JSON.parse(text);
                                } catch (jsonError) {
                                    console.error("JSON解析失败:", jsonError);
                                    alert("服务器返回了无效的响应: " + text);
                                    return false;
                                }
                                
                                if (result.success) {
                                    currentLutFile = filename;
                                    
                                    if (!lutWidget.options.values.includes(filename)) {
                                        lutWidget.options.values.push(filename);
                                    }
                                    lutWidget.value = filename;
                                    if (lutWidget.callback) {
                                        lutWidget.callback(filename);
                                    }
                                    return true;
                                } else {
                                    alert("上传失败: " + (result.error || "未知错误"));
                                    return false;
                                }
                            } catch (error) {
                                console.error("上传错误:", error);
                                alert("上传失败: " + error.message);
                                return false;
                            }
                        };
                        reader.readAsText(file);
                    }
                    
                    Object.assign(fileInput, {
                        type: "file",
                        accept: ".cube",
                        style: "display: none",
                        onchange: async () => {
                            if (fileInput.files.length) {
                                return await doUpload(fileInput.files[0]);
                            }
                        },
                    });
                    
                    this.onDragOver = (e) => !!e?.dataTransfer?.types?.includes?.('Files');
                    this.onDragDrop = async function(e) {
                        if (!e?.dataTransfer?.types?.includes?.('Files')) {
                            return false;
                        }
                        const item = e.dataTransfer?.files?.[0];
                        if (item && item.name.toLowerCase().endsWith('.cube')) {
                            return await doUpload(item);
                        }
                        return false;
                    };
                    
                    document.body.append(fileInput);
                    
                    let uploadWidget = this.addWidget("button", "choose LUT to upload", "image", () => {
                        app.canvas.node_widget = null;
                        fileInput.click();
                    });
                    uploadWidget.options.serialize = false;
                }
                
                return r;
            };
        }
    }
});
