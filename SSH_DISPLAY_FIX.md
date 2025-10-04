# 🔧 Fixing X Display Issue (SSH Session)

You're getting the display error because you're SSH'd into the machine, and the computer server needs access to the graphical desktop.

## 🎯 Your Situation

- **You are:** SSH'd in as `khawajamurad` from `172.17.0.2`
- **X Server is running as:** `shoaibmustafa` on display `:1`
- **Issue:** No DISPLAY variable set, no X access

---

## ✅ Solution 1: Run on Desktop Directly (RECOMMENDED)

**Best option:** Open a terminal on the actual desktop (not SSH) and run:

```bash
cd /home/khawajamurad/newssd/cua
./run_server_local.sh
```

This script will automatically set up the display environment and start the server.

**How to open a terminal on the desktop:**
- Press `Ctrl+Alt+T` (Ubuntu/GNOME)
- Or search for "Terminal" in your application menu
- Or right-click desktop → "Open Terminal"

---

## ✅ Solution 2: SSH with X11 Forwarding

**If you need to stay in SSH**, reconnect with X11 forwarding enabled:

```bash
# From your client machine
ssh -X khawajamurad@your-server-ip

# Then run
cd /home/khawajamurad/newssd/cua
python -m computer_server
```

**Note:** This forwards the X display over SSH, so it will be slow.

---

## ✅ Solution 3: Access Existing Display (Advanced)

**If you're trying to control shoaibmustafa's desktop**, you need permission:

### Step 1: Get X authority access (run as shoaibmustafa or with sudo)

```bash
# Allow your user to access the display
xhost +SI:localuser:khawajamurad
```

### Step 2: Set environment variables

```bash
export DISPLAY=:1
export XAUTHORITY=/run/user/1010/gdm/Xauthority

# Then run the server
python -m computer_server
```

---

## ✅ Solution 4: Use a Different User

**If shoaibmustafa is your account too**, switch to it:

```bash
# Switch user
su - shoaibmustafa

# Or use sudo
sudo -u shoaibmustafa bash

# Then navigate and run
cd /home/khawajamurad/newssd/cua
export DISPLAY=:1
python -m computer_server
```

---

## 🧪 Quick Test: Check if Display Works

Try this command to test X display access:

```bash
export DISPLAY=:1
xdpyinfo >/dev/null 2>&1 && echo "✓ Display accessible" || echo "✗ Display not accessible"
```

If it says "✗ Display not accessible", you need Solution 1 or 3.

---

## 🎯 Recommended Workflow

**For your use case (controlling Edge browser):**

1. **On the desktop** (where Edge is open):
   - Open Terminal (`Ctrl+Alt+T`)
   - Run: `cd /home/khawajamurad/newssd/cua && ./run_server_local.sh`
   - Keep this terminal open

2. **From your SSH session** (where you are now):
   - Run: `./run_edge_automation.sh`
   - This connects to the server running on the desktop

This way:
- ✅ Computer server has access to the desktop
- ✅ You can control it remotely via SSH
- ✅ Best of both worlds!

---

## 📋 What Each Command Does

```bash
# Set which display to use
export DISPLAY=:1

# Tell X where to find authentication
export XAUTHORITY=/run/user/1010/gdm/Xauthority

# Test if display is accessible
xdpyinfo

# Grant access to another user (requires desktop user)
xhost +SI:localuser:khawajamurad

# Start computer server
python -m computer_server
```

---

## 🆘 Still Not Working?

### Check if you're on the right machine

```bash
hostname
```

Make sure this matches the machine where Edge browser is open.

### Check desktop is running

```bash
ps aux | grep -i "gnome-shell\|kde\|xfce"
```

Should show desktop environment processes.

### Check your user ID

```bash
id
```

Note your UID, you'll need it for the XAUTHORITY path: `/run/user/YOUR_UID/...`

---

## 💡 Best Practice

**For development:**
- Run computer server on the desktop where the GUI is
- Connect to it from SSH to send commands
- This is the most reliable setup

**For production:**
- Use a VM or container with its own display
- Or use the cloud provider option (CUA Cloud)

---

## 📚 More Help

- Run on desktop: Use `./run_server_local.sh`
- SSH issue: Reconnect with `ssh -X`
- Permission issue: Get `shoaibmustafa` to run `xhost +SI:localuser:khawajamurad`

---

**Quick Start (if you're on the desktop):**

```bash
./run_server_local.sh
```

That's it! The script handles everything automatically.

