# 🎙️ VoiceForge Studio

> 轻量级本地语音合成工作室 | Lightweight Local Text-to-Speech Studio

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

---

## 简体中文

### 🎉 项目介绍

**VoiceForge Studio** 是一款轻量级本地语音合成工作室，提供多引擎 TTS（文本转语音）能力，支持 CLI 命令行和 Web UI 双模式操作。灵感来源于 GitHub Trending 热门项目 Voicebox 的产品理念，但采用纯 Python 独立自研实现，零外部依赖即可使用核心功能。

**解决的用户痛点：**
- 🔇 现有 TTS 工具要么依赖大型框架（如 Tauri/Electron），安装复杂
- 🔇 云端 TTS 服务需要 API Key，存在隐私风险和费用问题
- 🔇 缺少统一的跨平台本地 TTS 解决方案

**自研差异化亮点：**
- ✅ **纯 Python 实现**，pip install 即用，无需编译
- ✅ **三引擎支持**：Edge TTS（400+语音）、pyttsx3（离线）、系统原生 TTS
- ✅ **双模式操作**：CLI 命令行 + Web UI 网页界面
- ✅ **SSML 标记支持**：精细控制语速、音调、音量
- ✅ **智能文本分段**：长文本自动按句子/段落分割
- ✅ **批量合成**：支持 JSON 文件批量处理
- ✅ **音频格式转换**：MP3/WAV/OGG 自由切换

### ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🌐 **Edge TTS 引擎** | 400+ 高质量神经网络语音，100+ 语言，免费无需 API Key |
| 💻 **离线 TTS** | 基于 pyttsx3，支持 Windows/macOS/Linux 系统原生语音 |
| ⚙️ **系统 TTS** | 零依赖回退方案，使用 macOS say / Linux espeak / Windows SAPI |
| 🎛️ **精细控制** | 语速（-50%~+100%）、音调（±20Hz）、音量（0-100%）无级调节 |
| 📝 **SSML 支持** | 支持 `<prosody>`、`<voice>`、`<break>`、`<emphasis>` 等标记 |
| ✂️ **智能分段** | 自动识别句子边界、段落分隔，长文本无忧合成 |
| 📦 **批量处理** | JSON 文件驱动，支持并发控制 |
| 🔄 **格式转换** | 支持 MP3、WAV、OGG 输出格式 |
| 🖥️ **Web UI** | 现代化网页界面，实时预览、历史记录、语音选择 |
| 🔧 **CLI 工具** | 完整的命令行工具，支持管道操作和脚本集成 |

### 🚀 快速开始

#### 环境要求

- Python 3.8+
- pip（Python 包管理器）

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/VoiceForge-Studio.git
cd VoiceForge-Studio

# 安装依赖
pip install -r requirements.txt
```

#### CLI 使用

```bash
# 基础合成
python -m src.cli speak "你好世界" -o hello.mp3

# 指定语音和参数
python -m src.cli speak "Hello World" -o output.mp3 \
  --engine edge \
  --voice en-US-JennyNeural \
  --rate +20% \
  --pitch +5Hz

# 查看可用语音
python -m src.cli voices --engine edge --lang zh

# 从文件读取文本
python -m src.cli speak -f input.txt -o output.wav --format wav

# 使用 SSML 控制
python -m src.cli speak '<speak><prosody rate="fast">快速朗读</prosody></speak>' -o fast.mp3 --ssml

# 批量合成
python -m src.cli batch -f texts.json -o ./output/

# 启动 Web UI
python -m src.cli serve --port 8080

# 查看系统信息
python -m src.cli info
```

#### Web UI 使用

```bash
# 启动 Web 服务器
python -m src.cli serve

# 打开浏览器访问
# http://127.0.0.1:5678
```

### 📖 详细使用指南

#### Edge TTS 语音选择

Edge TTS 提供 400+ 高质量语音，推荐语音：

| 语言 | 语音名称 | 特点 |
|------|----------|------|
| 🇨🇳 中文（女） | `zh-CN-XiaoxiaoNeural` | 温柔自然，通用场景 |
| 🇨🇳 中文（男） | `zh-CN-YunxiNeural` | 阳光活力 |
| 🇨🇳 中文（男） | `zh-CN-YunjianNeural` | 成熟稳重 |
| 🇺🇸 英语（女） | `en-US-JennyNeural` | 自然流畅 |
| 🇺🇸 英语（男） | `en-US-GuyNeural` | 专业播音 |
| 🇯🇵 日语（女） | `ja-JP-NanamiNeural` | 清晰甜美 |

#### SSML 高级用法

```xml
<speak>
  <voice name="zh-CN-XiaoxiaoNeural">
    欢迎使用 VoiceForge Studio。
    <break time="500ms"/>
    <prosody rate="+20%" pitch="+5Hz">
      这段话会更快、音调更高。
    </prosody>
    <break time="300ms"/>
    <emphasis level="strong">重点内容会加强语气。</emphasis>
  </voice>
</speak>
```

#### 批量合成 JSON 格式

```json
{
  "texts": [
    {"text": "第一段文本", "name": "part1"},
    {"text": "第二段文本", "name": "part2"},
    "简写格式也支持"
  ]
}
```

### 💡 设计思路与迭代规划

**设计理念：** 以"零门槛、高灵活"为核心，让每个开发者都能轻松集成语音合成能力。

**技术选型原因：**
- Python：最广泛的编程语言，生态丰富
- Edge TTS：免费高质量，400+语音，无需 API Key
- Flask：轻量级 Web 框架，部署简单
- 异步架构：基于 asyncio，支持高并发批量处理

**后续迭代计划：**
- [ ] 🎵 添加音频拼接、混音功能
- [ ] 📊 实时音频波形可视化
- [ ] 🔌 插件系统：支持自定义 TTS 引擎
- [ ] 📱 RESTful API：方便第三方集成
- [ ] 🌍 更多语言 README（日语、韩语、西班牙语）
- [ ] 🐳 Docker 一键部署

### 📦 打包与部署

#### 作为库使用

```bash
pip install -e .
voiceforge speak "Hello" -o output.mp3
```

#### Docker 部署（规划中）

```bash
docker build -t voiceforge-studio .
docker run -p 5678:5678 voiceforge-studio
```

### 🤝 贡献指南

欢迎贡献代码！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 发起 Pull Request

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

## 繁體中文

### 🎉 專案介紹

**VoiceForge Studio** 是一款輕量級本地語音合成工作室，提供多引擎 TTS（文字轉語音）能力，支援 CLI 命令列和 Web UI 雙模式操作。靈感來自 GitHub Trending 熱門專案 Voicebox 的產品理念，但採用純 Python 獨立自研實現，零外部依賴即可使用核心功能。

**解決的用戶痛點：**
- 🔇 現有 TTS 工具依賴大型框架（如 Tauri/Electron），安裝複雜
- 🔇 雲端 TTS 服務需要 API Key，存在隱私風險和費用問題
- 🔇 缺少統一的跨平台本地 TTS 解決方案

**自研差異化亮點：**
- ✅ **純 Python 實現**，pip install 即用，無需編譯
- ✅ **三引擎支援**：Edge TTS（400+語音）、pyttsx3（離線）、系統原生 TTS
- ✅ **雙模式操作**：CLI 命令列 + Web UI 網頁介面
- ✅ **SSML 標記支援**：精細控制語速、音調、音量
- ✅ **智慧文本分段**：長文本自動按句子/段落分割
- ✅ **批量合成**：支援 JSON 檔案批量處理
- ✅ **音訊格式轉換**：MP3/WAV/OGG 自由切換

### ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🌐 **Edge TTS 引擎** | 400+ 高品質神經網路語音，100+ 語言，免費無需 API Key |
| 💻 **離線 TTS** | 基於 pyttsx3，支援 Windows/macOS/Linux 系統原生語音 |
| ⚙️ **系統 TTS** | 零依賴回退方案，使用 macOS say / Linux espeak / Windows SAPI |
| 🎛️ **精細控制** | 語速（-50%~+100%）、音調（±20Hz）、音量（0-100%）無級調節 |
| 📝 **SSML 支援** | 支援 `<prosody>`、`<voice>`、`<break>`、`<emphasis>` 等標記 |
| ✂️ **智慧分段** | 自動識別句子邊界、段落分隔，長文本無憂合成 |
| 📦 **批量處理** | JSON 檔案驅動，支援並發控制 |
| 🔄 **格式轉換** | 支援 MP3、WAV、OGG 輸出格式 |
| 🖥️ **Web UI** | 現代化網頁介面，即時預覽、歷史記錄、語音選擇 |
| 🔧 **CLI 工具** | 完整的命令列工具，支援管道操作和腳本整合 |

### 🚀 快速開始

#### 環境要求

- Python 3.8+
- pip（Python 套件管理器）

#### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/VoiceForge-Studio.git
cd VoiceForge-Studio

# 安裝依賴
pip install -r requirements.txt
```

#### CLI 使用

```bash
# 基礎合成
python -m src.cli speak "你好世界" -o hello.mp3

# 指定語音和參數
python -m src.cli speak "Hello World" -o output.mp3 \
  --engine edge \
  --voice en-US-JennyNeural \
  --rate +20% \
  --pitch +5Hz

# 查看可用語音
python -m src.cli voices --engine edge --lang zh

# 啟動 Web UI
python -m src.cli serve --port 8080
```

### 📖 詳細使用指南

#### Edge TTS 語音選擇

| 語言 | 語音名稱 | 特點 |
|------|----------|------|
| 🇨🇳 中文（女） | `zh-CN-XiaoxiaoNeural` | 溫柔自然，通用場景 |
| 🇨🇳 中文（男） | `zh-CN-YunxiNeural` | 陽光活力 |
| 🇺🇸 英語（女） | `en-US-JennyNeural` | 自然流暢 |
| 🇯🇵 日語（女） | `ja-JP-NanamiNeural` | 清晰甜美 |

#### SSML 進階用法

```xml
<speak>
  <voice name="zh-CN-XiaoxiaoNeural">
    歡迎使用 VoiceForge Studio。
    <break time="500ms"/>
    <prosody rate="+20%" pitch="+5Hz">
      這段話會更快、音調更高。
    </prosody>
  </voice>
</speak>
```

### 💡 設計思路與迭代規劃

**設計理念：** 以「零門檻、高靈活」為核心，讓每個開發者都能輕鬆整合語音合成能力。

**後續迭代計畫：**
- [ ] 🎵 新增音訊拼接、混音功能
- [ ] 📊 即時音訊波形視覺化
- [ ] 🔌 外掛系統：支援自訂 TTS 引擎
- [ ] 📱 RESTful API：方便第三方整合
- [ ] 🐳 Docker 一鍵部署

### 🤝 貢獻指南

歡迎貢獻程式碼！請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

## English

### 🎉 Introduction

**VoiceForge Studio** is a lightweight local text-to-speech studio that provides multi-engine TTS capabilities with both CLI and Web UI modes. Inspired by the product concept of Voicebox (a trending GitHub project), it is independently developed in pure Python with zero external dependencies for core functionality.

**Pain Points Solved:**
- 🔇 Existing TTS tools depend on heavy frameworks (Tauri/Electron), complex to install
- 🔇 Cloud TTS services require API keys, raising privacy and cost concerns
- 🔇 Lack of a unified cross-platform local TTS solution

**Differentiated Highlights:**
- ✅ **Pure Python** — pip install and go, no compilation needed
- ✅ **Triple Engine Support** — Edge TTS (400+ voices), pyttsx3 (offline), System native TTS
- ✅ **Dual Mode** — CLI command line + Web UI interface
- ✅ **SSML Support** — Fine-grained control over rate, pitch, and volume
- ✅ **Smart Text Splitting** — Auto-segment long text by sentence/paragraph boundaries
- ✅ **Batch Processing** — JSON file-driven with concurrency control
- ✅ **Audio Format Conversion** — MP3/WAV/OGG output formats

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🌐 **Edge TTS Engine** | 400+ high-quality neural voices, 100+ languages, free, no API key |
| 💻 **Offline TTS** | Based on pyttsx3, uses native system speech on Windows/macOS/Linux |
| ⚙️ **System TTS** | Zero-dependency fallback using macOS say / Linux espeak / Windows SAPI |
| 🎛️ **Fine Control** | Rate (-50%~+100%), pitch (±20Hz), volume (0-100%) adjustment |
| 📝 **SSML Support** | `<prosody>`, `<voice>`, `<break>`, `<emphasis>` tags |
| ✂️ **Smart Splitting** | Auto-detect sentence boundaries and paragraph breaks |
| 📦 **Batch Processing** | JSON-driven with concurrency control |
| 🔄 **Format Conversion** | MP3, WAV, OGG output formats |
| 🖥️ **Web UI** | Modern web interface with preview, history, voice selection |
| 🔧 **CLI Tool** | Full-featured command-line tool with pipe support |

### 🚀 Quick Start

#### Requirements

- Python 3.8+
- pip

#### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/VoiceForge-Studio.git
cd VoiceForge-Studio

# Install dependencies
pip install -r requirements.txt
```

#### CLI Usage

```bash
# Basic synthesis
python -m src.cli speak "Hello World" -o hello.mp3

# With voice and parameters
python -m src.cli speak "Hello World" -o output.mp3 \
  --engine edge \
  --voice en-US-JennyNeural \
  --rate +20% \
  --pitch +5Hz

# List available voices
python -m src.cli voices --engine edge --lang en

# Read text from file
python -m src.cli speak -f input.txt -o output.wav --format wav

# Use SSML
python -m src.cli speak '<speak><prosody rate="fast">Speed up</prosody></speak>' -o fast.mp3 --ssml

# Batch synthesis
python -m src.cli batch -f texts.json -o ./output/

# Start Web UI
python -m src.cli serve --port 8080

# System info
python -m src.cli info
```

#### Web UI

```bash
# Start the web server
python -m src.cli serve

# Open in browser
# http://127.0.0.1:5678
```

### 📖 Detailed Guide

#### Recommended Voices

| Language | Voice Name | Characteristics |
|----------|-----------|-----------------|
| 🇨🇳 Chinese (F) | `zh-CN-XiaoxiaoNeural` | Warm and natural |
| 🇨🇳 Chinese (M) | `zh-CN-YunxiNeural` | Energetic |
| 🇺🇸 English (F) | `en-US-JennyNeural` | Natural and fluent |
| 🇺🇸 English (M) | `en-US-GuyNeural` | Professional |
| 🇯🇵 Japanese (F) | `ja-JP-NanamiNeural` | Clear and sweet |

#### SSML Advanced Usage

```xml
<speak>
  <voice name="en-US-JennyNeural">
    Welcome to VoiceForge Studio.
    <break time="500ms"/>
    <prosody rate="+20%" pitch="+5Hz">
      This part will be faster and higher in pitch.
    </prosody>
    <break time="300ms"/>
    <emphasis level="strong">Important content gets emphasized.</emphasis>
  </voice>
</speak>
```

#### Batch JSON Format

```json
{
  "texts": [
    {"text": "First paragraph", "name": "part1"},
    {"text": "Second paragraph", "name": "part2"},
    "Plain string format is also supported"
  ]
}
```

### 💡 Design Philosophy & Roadmap

**Design Philosophy:** "Zero barrier, high flexibility" — making TTS accessible to every developer.

**Technology Choices:**
- Python: Most widely used language, rich ecosystem
- Edge TTS: Free, high quality, 400+ voices, no API key needed
- Flask: Lightweight web framework, easy deployment
- Async architecture: Based on asyncio for high-concurrency batch processing

**Roadmap:**
- [ ] 🎵 Audio concatenation and mixing
- [ ] 📊 Real-time audio waveform visualization
- [ ] 🔌 Plugin system for custom TTS engines
- [ ] 📱 RESTful API for third-party integration
- [ ] 🐳 Docker one-click deployment

### 📦 Packaging & Deployment

#### Install as a library

```bash
pip install -e .
voiceforge speak "Hello" -o output.mp3
```

### 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Built with ❤️ by VoiceForge Team | Inspired by <a href="https://github.com/jamiepine/voicebox">Voicebox</a>
</p>
