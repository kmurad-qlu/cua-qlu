# 🚀 Google Gemini Setup Guide

This guide will help you set up the Computer Use Agent with **Google Gemini** as your AI model.

## Why Gemini?

✅ **Free tier available** - 1,500 requests per day for free  
✅ **Fast responses** - Gemini 2.0 Flash is very quick  
✅ **Good vision capabilities** - Excellent for screenshot analysis  
✅ **Cost-effective** - Very affordable paid tier if you exceed free limits  

---

## 🎯 Quick Setup (3 Steps)

### 1️⃣ Get Your Gemini API Key

1. Go to: **https://aistudio.google.com/app/apikey**
2. Sign in with your Google account
3. Click "**Create API Key**"
4. Copy the key (it looks like: `AIzaSy...`)

### 2️⃣ Create Your .env File

```bash
cd /home/khawajamurad/newssd/cua
cat > .env << 'EOF'
GEMINI_API_KEY=AIzaSy-your-actual-key-here
EOF
```

Replace `AIzaSy-your-actual-key-here` with your actual Gemini API key.

### 3️⃣ Run the Automation

**Terminal 1** - Start the computer server:
```bash
python -m computer_server
```

**Terminal 2** - Run the automation:
```bash
./run_edge_automation.sh
```

---

## 📊 Gemini Models Available

The script is configured to use **Gemini 2.0 Flash Exp** by default, but you can change it:

### Recommended Models:

| Model | Speed | Quality | Cost | Best For |
|-------|-------|---------|------|----------|
| `gemini/gemini-2.0-flash-exp` | ⚡ Very Fast | ⭐⭐⭐⭐ | 💰 Free/Cheap | **Recommended** - Best balance |
| `gemini/gemini-1.5-pro` | ⚡ Fast | ⭐⭐⭐⭐⭐ | 💰💰 Moderate | Complex tasks |
| `gemini/gemini-1.5-flash` | ⚡⚡ Ultra Fast | ⭐⭐⭐ | 💰 Very Cheap | Simple tasks |
| `gemini/gemini-2.0-flash-thinking-exp` | ⚡ Medium | ⭐⭐⭐⭐⭐ | 💰💰 Moderate | Complex reasoning |

### To Change the Model:

Edit `edge_browser_automation.py`, line 44:

```python
# Current (default)
model="gemini/gemini-2.0-flash-exp",

# Or change to:
# model="gemini/gemini-1.5-pro",
# model="gemini/gemini-1.5-flash",
# model="gemini/gemini-2.0-flash-thinking-exp",
```

---

## 💰 Pricing & Free Tier

### Free Tier:
- **1,500 requests per day** (more than enough for testing!)
- Resets daily
- No credit card required

### Paid Tier (if you exceed free tier):
- Gemini 2.0 Flash: ~$0.10-0.30 per 1M tokens
- Gemini 1.5 Pro: ~$1.25-2.50 per 1M tokens
- Gemini 1.5 Flash: ~$0.075-0.15 per 1M tokens

**For this automation:**
- Each run uses ~3-5 screenshots
- Each screenshot is ~1,000-2,000 tokens
- **Estimated cost per run:** $0.001-0.01 (basically free!)

---

## 🎬 Complete Example

Here's the full workflow:

```bash
# Step 1: Create .env file with your Gemini API key
echo 'GEMINI_API_KEY=AIzaSy-your-key-here' > .env

# Step 2: Open a terminal and start computer server
python -m computer_server
# Leave this running!

# Step 3: Open another terminal and run automation
./run_edge_automation.sh
```

That's it! The AI will control your browser using Google Gemini.

---

## 🔧 Troubleshooting

### "Invalid API key" or "Authentication failed"

**Check your API key:**
```bash
cat .env
```

Should show:
```
GEMINI_API_KEY=AIzaSy...your_actual_key
```

**Common issues:**
- Extra spaces around the `=` sign (remove them)
- Quotes around the key (remove them)
- Wrong key format (Gemini keys start with `AIzaSy`)

**Get a new key:**
https://aistudio.google.com/app/apikey

### "Rate limit exceeded"

You've hit the free tier limit (1,500 requests/day).

**Solutions:**
- Wait until tomorrow (limit resets daily)
- Upgrade to paid tier (very cheap)
- Use a different model (OpenAI, Anthropic)

### "Model not found" or "Invalid model"

Make sure you're using the correct model name format:

```python
# Correct ✓
model="gemini/gemini-2.0-flash-exp",

# Wrong ✗
model="gemini-2.0-flash-exp",  # Missing "gemini/" prefix
model="google/gemini-2.0-flash-exp",  # Wrong prefix
```

### Gemini is slower than expected

Some Gemini models are slower on first run. Try:

1. Use `gemini-2.0-flash-exp` (fastest)
2. Reduce images: `only_n_most_recent_images=1`
3. Add streaming: `stream=True` in agent.run()

---

## 🎨 Advanced Configuration

### Use Multiple Models (Fallback)

Edit `edge_browser_automation.py`:

```python
try:
    # Try Gemini first
    agent = ComputerAgent(
        model="gemini/gemini-2.0-flash-exp",
        tools=[computer],
        verbosity=logging.INFO,
        only_n_most_recent_images=2,
        max_trajectory_budget=2.0,
    )
except Exception as e:
    print("Gemini failed, falling back to OpenAI...")
    agent = ComputerAgent(
        model="openai/computer-use-preview",
        tools=[computer],
        verbosity=logging.INFO,
        only_n_most_recent_images=2,
        max_trajectory_budget=2.0,
    )
```

### Optimize for Speed

```python
agent = ComputerAgent(
    model="gemini/gemini-2.0-flash-exp",  # Fastest model
    tools=[computer],
    verbosity=logging.INFO,
    only_n_most_recent_images=1,  # Reduce image context
    max_trajectory_budget=1.0,  # Fewer retries
)
```

### Optimize for Accuracy

```python
agent = ComputerAgent(
    model="gemini/gemini-2.0-flash-thinking-exp",  # Most accurate
    tools=[computer],
    verbosity=logging.INFO,
    only_n_most_recent_images=5,  # More context
    max_trajectory_budget=5.0,  # More retries allowed
)
```

---

## 🆚 Gemini vs Other Models

| Feature | Gemini 2.0 Flash | OpenAI CU | Anthropic Claude |
|---------|------------------|-----------|------------------|
| **Speed** | ⚡⚡⚡ Very Fast | ⚡⚡ Fast | ⚡ Medium |
| **Accuracy** | ⭐⭐⭐⭐ Good | ⭐⭐⭐⭐⭐ Excellent | ⭐⭐⭐⭐⭐ Excellent |
| **Free Tier** | ✅ 1,500/day | ❌ No | ❌ No |
| **Cost (paid)** | 💰 Very Cheap | 💰💰 Moderate | 💰💰💰 Expensive |
| **Setup** | ✅ Easy | ✅ Easy | ✅ Easy |

**Recommendation:** Start with Gemini (free!), upgrade to Claude if you need better accuracy.

---

## 📝 Environment Variables Reference

```bash
# Required for Gemini
GEMINI_API_KEY=your_gemini_api_key_here

# Optional - if you want to use other models
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
OPENROUTER_API_KEY=your_openrouter_key_here
```

---

## 🔗 Useful Links

- **Get Gemini API Key:** https://aistudio.google.com/app/apikey
- **Gemini Pricing:** https://ai.google.dev/pricing
- **Gemini Models Documentation:** https://ai.google.dev/gemini-api/docs/models
- **CUA Documentation:** https://docs.trycua.com/
- **CUA Discord:** https://discord.com/invite/mVnXXpdE85

---

## ✅ Quick Checklist

Before running, make sure:

- [ ] Got Gemini API key from https://aistudio.google.com/app/apikey
- [ ] Created `.env` file with `GEMINI_API_KEY=...`
- [ ] Computer server is running (`python -m computer_server`)
- [ ] Edge browser is open at https://people.qlu.ai/search/conversation/new
- [ ] Browser window is visible (not minimized)

Then run: `./run_edge_automation.sh`

---

## 🎉 Success!

If everything works, you should see:

```
✓ Connected to your desktop
⚙️  Computer Action: screenshot
⚙️  Computer Action: left_click
   Clicking at: (500, 300)
⚙️  Computer Action: type
   Typing: Find me CEOs for a Generative AI company in US
🤖 Agent: Successfully typed the search query!
✅ Task completed!
```

**Congratulations!** You're now using Google Gemini to control your browser with AI! 🚀

---

## 💡 Next Steps

1. **Customize the task** - Edit what text to type
2. **Try different models** - Experiment with different Gemini versions
3. **Automate other tasks** - Control other applications
4. **Read the main guide** - Check out `EDGE_AUTOMATION_GUIDE.md`

---

Need help? Check `QUICK_START.md` or join the Discord: https://discord.com/invite/mVnXXpdE85

