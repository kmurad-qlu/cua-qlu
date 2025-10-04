# ✅ Ready to Use with Google Gemini!

Your Computer Use Agent is now configured to use **Google Gemini** by default.

---

## 🚀 Quick Start (3 Commands)

```bash
# 1. Add your FREE Gemini API key
echo 'GEMINI_API_KEY=AIzaSy-your-key-here' > .env

# 2. Start computer server (Terminal 1)
python -m computer_server

# 3. Run automation (Terminal 2)
./run_edge_automation.sh
```

**Get your FREE Gemini API key:** https://aistudio.google.com/app/apikey

---

## 📖 Documentation Files

| File | Description |
|------|-------------|
| **`GEMINI_SETUP.md`** | ⭐ **Start here!** Complete Gemini setup guide |
| `QUICK_START.md` | General quick start guide |
| `EDGE_AUTOMATION_GUIDE.md` | Detailed troubleshooting guide |
| `edge_browser_automation.py` | Main automation script |
| `run_edge_automation.sh` | Automated setup script |

---

## 🎯 What Changed?

1. ✅ **Default model:** Changed to `gemini/gemini-2.0-flash-exp`
2. ✅ **API Key:** Now uses `GEMINI_API_KEY` instead of `OPENAI_API_KEY`
3. ✅ **Setup script:** Updated to check for Gemini API key
4. ✅ **Documentation:** Added comprehensive Gemini guide

---

## 💰 Why Gemini?

- ✅ **FREE tier** - 1,500 requests/day
- ✅ **Very fast** - Gemini 2.0 Flash is quick
- ✅ **Good quality** - Excellent for screenshot analysis
- ✅ **Cheap** - Even if you exceed free tier

**Cost per run:** ~$0.001-0.01 (or FREE!)

---

## 🔄 Switch to Other Models

To use OpenAI or Anthropic instead:

1. Add their API key to `.env`:
   ```bash
   OPENAI_API_KEY=sk-your-key
   # or
   ANTHROPIC_API_KEY=sk-ant-your-key
   ```

2. Edit `edge_browser_automation.py` line 44:
   ```python
   model="openai/computer-use-preview",
   # or
   model="anthropic/claude-3-5-sonnet-20241022",
   ```

---

## ✨ Features

Your automation can now:

- 🖱️ Control mouse (click, move, drag)
- ⌨️ Type text and press keys
- 📸 Take and analyze screenshots
- 🔍 Find UI elements automatically
- 🤖 Use AI to make decisions

---

## 📋 Before You Run

Make sure:
- [ ] Created `.env` with `GEMINI_API_KEY`
- [ ] Computer server is running (`python -m computer_server`)
- [ ] Edge browser is open at https://people.qlu.ai/search/conversation/new
- [ ] Browser window is visible (not minimized)

---

## 🎉 Success Looks Like

```
✅ Setup Complete!
✓ Found .env file with API key
✓ Computer server is running
✓ Successfully connected to computer server!
✓ Screenshot saved to: /tmp/test_screenshot.png

Starting automation...
✓ Connected to your desktop
⚙️  Computer Action: screenshot
⚙️  Computer Action: left_click
   Clicking at: (500, 300)
⚙️  Computer Action: type
   Typing: Find me CEOs for a Generative AI company in US
🤖 Agent: Successfully typed the search query!
✅ Task completed!
```

---

## 🆘 Need Help?

1. **Read `GEMINI_SETUP.md`** - Comprehensive Gemini guide
2. **Check troubleshooting** in `QUICK_START.md`
3. **Test connection** with `python test_connection.py`
4. **Join Discord:** https://discord.com/invite/mVnXXpdE85

---

## 🎓 Next Steps

1. ✅ Get your automation working
2. 🎨 Customize what text to type
3. 🔄 Try different Gemini models
4. 🚀 Automate other tasks
5. 📚 Read `EDGE_AUTOMATION_GUIDE.md` for advanced features

---

**Enjoy automating with Google Gemini!** 🚀

*Questions? Read `GEMINI_SETUP.md` or ask in Discord!*

