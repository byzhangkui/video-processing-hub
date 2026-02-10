# Video Processing Hub - 实施方案

## 1. 核心目标

实现一个 **"屏幕截图 → OCR → 文章"** 处理工作流。

- **输入**：屏幕上播放的视频内容
- **输出**：一篇经过总结的 Markdown 文章

## 2. 项目结构

```
video-processing-hub/
├── CLAUDE.md              # 教 Claude 怎么用
├── PLAN.MD                # 本文件
├── screenlog/             # ScreenLog 代码（屏幕区域定时截图）
│   ├── capture.py         # 截图引擎
│   └── main.py            # PyQt6 GUI 入口
├── subtitle_grabber/      # SubtitleGrabber 代码（OCR 提取文字）
│   └── extract_text.py    # OCR 处理
├── pipeline.py            # 统一入口，串联截图和 OCR
├── requirements.txt       # 统一依赖
└── output/                # 输出目录
    ├── captures/          # 截图文件
    └── extracted_text.txt # OCR 结果
```

## 3. Pipeline 三步流程

| 步骤 | 命令 | 说明 |
|------|------|------|
| 1. 截图 | `python pipeline.py capture` | 打开 GUI，选择屏幕区域，定时截图 |
| 2. OCR | `python pipeline.py ocr` | 对截图运行 OCR，提取文字并去重 |
| 3. 总结 | Claude 直接完成 | 读取 OCR 文本，整理成 Markdown 文章 |

步骤 1 是交互式的（需要用户操作 GUI 选区），步骤 2、3 可自动执行。

## 4. 代码来源

- **ScreenLog**：`git@github.com:byzhangkui/ScreenLog.git`
- **SubtitleGrabber**：`git@github.com:byzhangkui/SubtitleGrabber.git`

直接将代码拷贝到本项目（monorepo 方式），不使用 git submodule。

## 5. 依赖管理

使用 venv + `requirements.txt`，本地 `pip install -r requirements.txt` 安装。

## 6. 实施进度

- [x] Clone ScreenLog 和 SubtitleGrabber，将代码集成到本项目
- [x] 分析两个项目的依赖，合并为统一的 `requirements.txt`
- [x] 参数化 SubtitleGrabber（支持自定义输入目录和输出文件）
- [x] 编写 `pipeline.py` 统一入口
- [ ] 编写 `CLAUDE.md` 定义 Skill
- [ ] 端到端测试
