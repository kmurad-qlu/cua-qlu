# Edge Browser Automation Guide

This guide will help you use the Computer Use Agent to control your Edge browser and type text automatically.

## Prerequisites

✅ You already have the packages installed!

## Setup Steps

### Step 1: Set up your API key

Create a `.env` file in this directory with your AI model API key:

```bash
# For OpenAI (recommended - easiest to set up)
OPENAI_API_KEY=your_openai_api_key_here

# OR for Anthropic Claude (more powerful)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# OR for OpenRouter (supports many models)
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

**How to get API keys:**
- OpenAI: https://platform.openai.com/api-keys
- Anthropic: https://console.anthropic.com/settings/keys
- OpenRouter: https://openrouter.ai/keys

### Step 2: Start the Computer Server

The computer server allows the AI agent to control your desktop. Open a **new terminal** and run:

```bash
cd /home/khawajamurad/newssd/cua
python -m computer_server
```

Leave this terminal running - it will show you what actions the AI is performing on your desktop.

### Step 3: Prepare your browser

1. Open Microsoft Edge browser
2. Navigate to: https://people.qlu.ai/search/conversation/new
3. Make sure the page is fully loaded and visible on your screen

### Step 4: Run the automation script

Open a **new terminal** (keep the computer server running) and run:

```bash
cd /home/khawajamurad/newssd/cua
python edge_browser_automation.py
```

## What will happen?

The AI agent will:
1. Take a screenshot of your desktop
2. Identify the Edge browser and the text input field
3. Click on the text input field
4. Type: "Find me CEOs for a Generative AI company in US"
5. Confirm the text was entered correctly

## Customization

You can edit `edge_browser_automation.py` to:

### Change the text to type
Find this line in the script:
```python
4. Type exactly this: "Find me CEOs for a Generative AI company in US"
```

### Change the AI model
Uncomment different model options:
```python
# Option 1: OpenAI (faster, cheaper)
model="openai/computer-use-preview",

# Option 2: Anthropic Claude (more accurate)
# model="anthropic/claude-3-5-sonnet-20241022",

# Option 3: OpenRouter models
# model="openrouter/z-ai/glm-4.5v",
```

### Change the budget limit
Adjust this line to control how much you spend:
```python
max_trajectory_budget=2.0,  # Limit cost to $2
```

## Troubleshooting

### Error: "Connection refused"
- Make sure the computer server is running in another terminal:
  ```bash
  python -m computer_server
  ```

### Error: "API key not found"
- Check that you created the `.env` file with your API key
- Make sure there are no quotes around the API key value
- The `.env` file should be in the same directory as the script

### The AI can't find the browser
- Make sure Edge is open and visible on your screen
- The browser window shouldn't be minimized
- Try maximizing the browser window

### The AI is taking too long
- The AI analyzes screenshots, which takes time
- First runs are slower as models load
- You can reduce `max_trajectory_budget` for faster (but less thorough) execution

## Advanced Usage

### Control other applications

You can modify the script to control any application on your desktop:

```python
task = """
1. Open Firefox browser
2. Navigate to google.com
3. Type "Hello World" in the search box
4. Press Enter
"""
```

### Use without AI (direct control)

For simple tasks, you can control the computer directly without AI:

```python
from computer import Computer

async with Computer(use_host_computer_server=True) as computer:
    await computer.run()
    
    # Take screenshot
    screenshot = await computer.interface.screenshot()
    
    # Click at specific coordinates
    await computer.interface.left_click(500, 300)
    
    # Type text
    await computer.interface.type_text("Hello World")
    
    # Press keys
    await computer.interface.press_key("enter")
```

## Safety Warning

⚠️ **IMPORTANT**: The AI agent has full control of your desktop when running. It can:
- Click anywhere on your screen
- Type any text
- Open/close applications
- Access files

**Always:**
- Review the task before running
- Monitor what the AI is doing
- Use the `max_trajectory_budget` to limit spending
- Test with small budgets first ($0.50 - $1.00)

## Need Help?

- Check the [CUA documentation](https://docs.trycua.com/)
- Join the [Discord community](https://discord.com/invite/mVnXXpdE85)
- View examples in the `examples/` directory
- Read the README.md in this repository

## Quick Reference Commands

```bash
# Start computer server (Terminal 1)
python -m computer_server

# Run the automation (Terminal 2)
python edge_browser_automation.py

# Stop computer server (in Terminal 1)
Ctrl+C
```

