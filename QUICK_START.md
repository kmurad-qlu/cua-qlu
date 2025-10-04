# 🚀 Quick Start: Edge Browser Automation

This guide will help you use the Computer Use Agent to automatically type into your Edge browser.

## 📝 What You Need

1. ✅ **Packages installed** (already done!)
2. 🔑 **Google Gemini API Key** - Get from https://aistudio.google.com/app/apikey (FREE!)
3. 🌐 **Edge Browser** - With https://people.qlu.ai/search/conversation/new open
4. ⏱️ **5 minutes** to set up

---

## 🎯 Simple 3-Step Process

### 1️⃣ Add Your API Key

Create a `.env` file:

```bash
cd /home/khawajamurad/newssd/cua
cat > .env << 'EOF'
GEMINI_API_KEY=AIzaSy-your-actual-key-here
EOF
```

Replace `AIzaSy-your-actual-key-here` with your real Gemini API key.

**Get your FREE Gemini API key:** https://aistudio.google.com/app/apikey

### 2️⃣ Start Computer Server (Terminal 1)

```bash
cd /home/khawajamurad/newssd/cua
python -m computer_server
```

**Leave this running!** You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:7777
```

### 3️⃣ Run Automation (Terminal 2)

Open a **NEW terminal** and run:

```bash
cd /home/khawajamurad/newssd/cua
python edge_browser_automation.py
```

**OR use the convenient script:**

```bash
cd /home/khawajamurad/newssd/cua
./run_edge_automation.sh
```

The script will automatically:
- ✅ Check if everything is set up correctly
- ✅ Test the connection
- ✅ Run the automation

---

## 🎬 What Happens?

The AI agent will:

1. 📸 **Take a screenshot** of your desktop
2. 🔍 **Analyze** the Edge browser window
3. 🎯 **Locate** the text input field on the page
4. 🖱️ **Click** on the input field
5. ⌨️ **Type**: "Find me CEOs for a Generative AI company in US"
6. ✅ **Verify** the text was entered

**Estimated time:** 20-40 seconds  
**Estimated cost:** $0.001 - $0.01 (or FREE with Gemini's free tier!)

---

## 📂 Files Created

- `edge_browser_automation.py` - Main automation script
- `test_connection.py` - Test if computer server is working
- `run_edge_automation.sh` - Automated setup & run script
- `GEMINI_SETUP.md` - **Google Gemini specific setup guide** ⭐
- `EDGE_AUTOMATION_GUIDE.md` - Detailed guide with troubleshooting
- `QUICK_START.md` - This file

---

## 🐛 Troubleshooting

### "Connection refused" or "Cannot connect to computer server"

**Solution:** Start the computer server in another terminal:
```bash
python -m computer_server
```

### "API key not found" or "Invalid API key"

**Solution:** Check your `.env` file:
```bash
cat .env
```

Make sure it contains:
```bash
GEMINI_API_KEY=AIzaSy-your-real-key
```

(No quotes, no spaces around the `=`)

**Note:** If using OpenAI or Anthropic instead, use:
```bash
OPENAI_API_KEY=sk-your-real-key
# or
ANTHROPIC_API_KEY=sk-ant-your-real-key
```

### "Could not find the input field"

**Solutions:**
- Make sure Edge browser is open and visible
- Navigate to https://people.qlu.ai/search/conversation/new
- Don't minimize the browser window
- Wait for the page to fully load before running the script

### The agent is clicking the wrong place

**Solutions:**
- Try maximizing the browser window
- Move the browser to the primary monitor
- Increase the budget in the script (line 48):
  ```python
  max_trajectory_budget=5.0,  # Give it more attempts
  ```

---

## 🎨 Customization

### Change what to type

Edit `edge_browser_automation.py`, find this section (around line 59):

```python
task = """
I need you to:
1. Look at the current screen - Edge browser should be open at https://people.qlu.ai/search/conversation/new
2. Find the text input field on this page
3. Click on it to focus
4. Type exactly this: "Find me CEOs for a Generative AI company in US"
5. Confirm it was typed correctly
"""
```

Change the text in step 4 to whatever you want to type.

### Use a different AI model

Edit `edge_browser_automation.py`, line 43-53:

```python
# Option 1: Google Gemini (current - FREE tier!)
model="gemini/gemini-2.0-flash-exp",

# Option 2: OpenAI (requires OPENAI_API_KEY)
# model="openai/computer-use-preview",

# Option 3: Anthropic Claude (more accurate, requires ANTHROPIC_API_KEY)
# model="anthropic/claude-3-5-sonnet-20241022",

# Option 4: Any other model
# model="openrouter/z-ai/glm-4.5v",
```

Uncomment the model you want to use. See `GEMINI_SETUP.md` for more Gemini models.

### Control spending

Edit `edge_browser_automation.py`, line 51:

```python
max_trajectory_budget=2.0,  # Change to $0.50 for testing, $10 for complex tasks
```

---

## 🔥 Advanced: Control Without AI

If you just want to type text without using AI (faster and free):

```python
import asyncio
from computer import Computer

async def simple_type():
    computer = Computer(use_host_computer_server=True)
    await computer.run()
    
    # Click at specific coordinates (adjust these!)
    await computer.interface.left_click(500, 400)
    
    # Type text
    await computer.interface.type_text("Find me CEOs for a Generative AI company in US")

asyncio.run(simple_type())
```

Save as `simple_type.py` and run it.

---

## 📚 Learn More

- **Gemini Setup Guide:** Read `GEMINI_SETUP.md` for Gemini-specific info
- **Detailed Guide:** Read `EDGE_AUTOMATION_GUIDE.md`
- **Examples:** Check the `examples/` folder
- **Documentation:** https://docs.trycua.com/
- **Discord:** https://discord.com/invite/mVnXXpdE85

---

## ⚠️ Safety Note

The AI agent can control your desktop. Always:
- ✅ Review the task before running
- ✅ Monitor what it's doing
- ✅ Use budget limits
- ✅ Test with small budgets first

---

## 🎉 Success!

If everything worked, you should see:
```
✅ Task completed!
```

And your Edge browser should have the text typed in!

**Next steps:**
- Modify the script to automate other tasks
- Try different AI models
- Explore more examples in the `examples/` folder

---

## 💬 Need Help?

1. Read `EDGE_AUTOMATION_GUIDE.md` for detailed troubleshooting
2. Check the logs from the computer server terminal
3. Test with `test_connection.py` to verify setup
4. Ask in the CUA Discord: https://discord.com/invite/mVnXXpdE85

