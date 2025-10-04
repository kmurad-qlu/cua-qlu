# CUA-QLU: Edge Browser Automation Fork

This is a fork of [trycua/cua](https://github.com/trycua/cua) with added automation scripts for controlling Edge browser using Google Gemini AI.

## 🎯 What's Added

This fork includes ready-to-use automation scripts for:

- 🤖 **AI-powered browser automation** using Google Gemini (FREE tier!)
- 🌐 **Edge browser control** - Type text, click, navigate automatically
- 📝 **Complete setup guides** - Step-by-step instructions
- 🔧 **SSH display fixes** - Solutions for remote access issues
- 🚀 **One-command setup** - Automated scripts to get started quickly

## 📚 Quick Start

### 1. Get Your FREE Gemini API Key

Visit: https://aistudio.google.com/app/apikey

### 2. Setup

```bash
# Clone this repo
git clone https://github.com/kmurad-qlu/cua-qlu.git
cd cua-qlu

# Add your Gemini API key
echo 'GEMINI_API_KEY=AIzaSy-your-key-here' > .env

# Install dependencies
pip install cua-computer-server cua-agent[all] cua-computer[all]
```

### 3. Run

**Terminal 1** (on desktop):
```bash
./run_server_local.sh
```

**Terminal 2**:
```bash
./run_edge_automation.sh
```

## 📖 Documentation

| File | Description |
|------|-------------|
| **[START_HERE_GEMINI.txt](START_HERE_GEMINI.txt)** | 📋 Quick reference card |
| **[GEMINI_SETUP.md](GEMINI_SETUP.md)** | 🔧 Complete Gemini setup guide |
| **[QUICK_START.md](QUICK_START.md)** | 🚀 Quick start guide |
| **[EDGE_AUTOMATION_GUIDE.md](EDGE_AUTOMATION_GUIDE.md)** | 📚 Detailed automation guide |
| **[SSH_DISPLAY_FIX.md](SSH_DISPLAY_FIX.md)** | 🔌 Fix display issues (SSH) |
| [README_GEMINI.md](README_GEMINI.md) | ✅ Gemini-specific info |

## 🛠️ Scripts

| Script | Purpose |
|--------|---------|
| `edge_browser_automation.py` | Main automation script |
| `run_edge_automation.sh` | Automated setup & run |
| `run_server_local.sh` | Start server with display config |
| `fix_display.sh` | Auto-detect display settings |
| `test_connection.py` | Test computer server connection |

## 🎬 What It Does

The automation will:
1. 📸 Take a screenshot of your desktop
2. 🔍 Identify the Edge browser window
3. 🎯 Locate text input fields
4. 🖱️ Click on the field
5. ⌨️ Type your text automatically
6. ✅ Verify success

## 💰 Cost

**FREE!** Using Google Gemini's free tier:
- 1,500 requests per day
- Each automation run uses 3-5 requests
- ~$0.001-0.01 if you exceed free tier

## 🎯 Example Use Case

Automatically type "Find me CEOs for a Generative AI company in US" into the search box at https://people.qlu.ai/search/conversation/new

## 🔄 Supported Models

- ✅ **Google Gemini** (default, FREE!)
- ✅ OpenAI Computer-Use Preview
- ✅ Anthropic Claude 3.5/4
- ✅ OpenRouter models
- ✅ Any liteLLM-compatible model

## 🔧 Customization

### Change what to type

Edit `edge_browser_automation.py`, line ~64:
```python
4. Type exactly this: "YOUR CUSTOM TEXT HERE"
```

### Switch AI models

Edit `edge_browser_automation.py`, line 44:
```python
model="gemini/gemini-2.0-flash-exp",  # Current
# model="openai/computer-use-preview",  # OpenAI
# model="anthropic/claude-3-5-sonnet-20241022",  # Claude
```

## 🐛 Troubleshooting

### "Connection refused"
→ Start computer server: `./run_server_local.sh`

### "API key not found"
→ Create `.env` file with `GEMINI_API_KEY=your-key`

### "Display not found"
→ Read [SSH_DISPLAY_FIX.md](SSH_DISPLAY_FIX.md)

## 📦 What's Different from Upstream?

This fork adds:
- ✅ Google Gemini integration (free tier!)
- ✅ Edge browser automation scripts
- ✅ Complete setup documentation
- ✅ SSH/display troubleshooting guides
- ✅ One-command automation scripts
- ✅ Example use case for QLU search

## 🌟 Features from Upstream CUA

All the original CUA features are included:
- Computer control API (mouse, keyboard, screenshot)
- Multiple OS support (macOS, Linux, Windows)
- VM management (local, cloud)
- Agent SDK for AI automation
- Benchmark integration
- Model Zoo support

## 📚 Original Documentation

For the full CUA documentation, see:
- [Original README](README.md)
- [CUA Documentation](https://docs.trycua.com/)
- [CUA GitHub](https://github.com/trycua/cua)

## 🤝 Contributing

This is a personal fork for QLU use cases. For general CUA contributions, please contribute to the upstream repository: https://github.com/trycua/cua

## 📄 License

Same as upstream: MIT License (see [LICENSE.md](LICENSE.md))

## 🙏 Credits

- **Original CUA Project:** [trycua/cua](https://github.com/trycua/cua)
- **This Fork:** Edge browser automation with Gemini integration

## 🔗 Links

- **Get Gemini API Key:** https://aistudio.google.com/app/apikey
- **CUA Docs:** https://docs.trycua.com/
- **CUA Discord:** https://discord.com/invite/mVnXXpdE85
- **Upstream Repo:** https://github.com/trycua/cua

---

## 🚀 TL;DR

```bash
# 1. Get Gemini API key from https://aistudio.google.com/app/apikey
# 2. Create .env file
echo 'GEMINI_API_KEY=your-key' > .env

# 3. Install packages
pip install cua-computer-server cua-agent[all] cua-computer[all]

# 4. Run (Terminal 1 - on desktop)
./run_server_local.sh

# 5. Run (Terminal 2)
./run_edge_automation.sh
```

**Done!** 🎉 The AI will control your Edge browser.

---

**Questions?** Read [GEMINI_SETUP.md](GEMINI_SETUP.md) or [QUICK_START.md](QUICK_START.md)

