# Video Processing Hub

屏幕截图 → OCR 提取文字 → 生成文章 的处理工具。

## 环境

- Python venv 位于 `.venv/`，执行命令前需要 `source .venv/bin/activate`
- 依赖通过 `pip install -r requirements.txt` 安装
- 输出目录为 `output/`（截图在 `output/captures/`，OCR 结果在 `output/extracted_text.txt`）

## 可用 Skills

- `/capture` - 启动屏幕截图工具
- `/ocr` - 对截图运行 OCR 提取文字
- `/process-video` - 完整流程：截图 → OCR → 生成文章
