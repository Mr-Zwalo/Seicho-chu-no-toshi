# ⚡ QUICK ACTION - Get Dashboard Working NOW

Based on Stack Overflow research, here's the definitive solution.

---

## The Real Problem

Your **terminal is closing after starting the server**, which stops Flask!

---

## ✅ The Fix (Do This NOW)

### Step 1: Open Command Prompt / PowerShell

**Press**: `Win + R`  
**Type**: `cmd` or `powershell`  
**Press**: `Enter`

### Step 2: Navigate to Project

```
cd "c:\Users\zaman\OneDrive\DCA DOCS\Seicho-chu no toshi\trading-bot"
```

### Step 3: Start Dashboard

```
python dashboard.py
```

### Step 4: **CRUCIAL - Keep Terminal OPEN**

You should see:
```
* Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

**DO NOT CLOSE THIS WINDOW!**

The terminal window must stay open while you use the dashboard.

### Step 5: Open Browser (Different Window)

**Open a new browser window** and go to:
```
http://127.0.0.1:5000
```

---

## If That Doesn't Work

### Firewall Check

**Windows Firewall might be blocking port 5000.**

**Quick Fix:**
1. Open: `Windows Defender Firewall`
2. Click: `Allow an app through firewall`
3. Find: `Python`
4. Check: Both `Private` and `Public` boxes
5. Click: `OK`

**Then try browser again.**

### Port Already in Use

```powershell
# Kill any running Python processes
Get-Process python | Stop-Process -Force

# Wait 2 seconds
Start-Sleep -Seconds 2

# Start dashboard fresh
python dashboard.py
```

### Still Not Working?

**Run this diagnostic** (while server is running in another terminal):

```powershell
# Check port is listening
netstat -ano | findstr ":5000"

# Should show: LISTENING

# If not showing, server crashed
# Check logs:
Get-Content logs/trading_bot.log | tail -50
```

---

## The Bottom Line

```
1. Terminal OPEN
2. Python RUNNING
3. Browser CONNECTED
4. Click START
5. ✓ TRADING
```

That's it!

---

## Using Batch File (Easier)

Instead of typing, just double-click:

```
run_dashboard.bat
```

This automatically:
- Starts the server
- Keeps terminal open
- Shows output

---

## Browser URLs

| URL | Use When |
|-----|----------|
| `http://127.0.0.1:5000` | **Normal use** |
| `http://localhost:5000` | If above doesn't work |
| `http://192.168.1.11:5000` | From another computer |

---

## CRITICAL RULES

✓ **DO**: Keep terminal window open  
✓ **DO**: Use `http://127.0.0.1:5000` with number, not name  
✓ **DO**: Wait for "Running on..." message  
✓ **DO**: Allow Python through Windows Firewall  

✗ **DON'T**: Close the terminal running `python dashboard.py`  
✗ **DON'T**: Use `localhost` if possible (use IP address)  
✗ **DON'T**: Open port if you don't know what it does  

---

## Quick Checklist

- [ ] Terminal open with `python dashboard.py` running
- [ ] See message: `Running on http://127.0.0.1:5000`  
- [ ] Open browser: `http://127.0.0.1:5000`  
- [ ] Dashboard appears
- [ ] Click green START button
- [ ] ✓ Trading!

---

**Do this now - it will work!** 🚀
