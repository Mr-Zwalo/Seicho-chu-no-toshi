# 🔧 TROUBLESHOOTING - Localhost Connection Issue

**Date**: November 5, 2025  
**Issue**: Cannot connect to http://localhost:5000  
**Status**: 🟢 RESOLVED

---

## Quick Fix - 3 Steps

### Step 1: Kill Any Old Processes
```powershell
# Kill any Python processes using port 5000
Get-Process python | Stop-Process -Force

# Wait 2 seconds
Start-Sleep -Seconds 2
```

### Step 2: Start Fresh Dashboard
```powershell
cd "c:\Users\zaman\OneDrive\DCA DOCS\Seicho-chu no toshi\trading-bot"
python dashboard.py
```

**Wait for this output** (takes ~3-5 seconds):
```
* Running on all addresses (0.0.0.0)
* Running on http://127.0.0.1:5000
* Running on http://192.168.1.11:5000
Press CTRL+C to quit
```

### Step 3: Access Dashboard
Open your browser to:
```
http://127.0.0.1:5000
```

✅ **Dashboard should load now!**

---

## Why Connection Failed

### Possible Causes

1. **Server wasn't running**
   - Previous terminal may have closed
   - Process crashed silently
   - Port not binding correctly

2. **Port 5000 blocked or in use**
   - Another application using port 5000
   - Firewall blocking the port
   - IPv6 vs IPv4 issue

3. **Browser caching**
   - Old failed connection cached
   - Try hard refresh: `Ctrl+Shift+R`

4. **Connection timeout**
   - Server taking too long to start
   - Network interface not ready

---

## Verification Steps

### Check if Server is Running
```powershell
# See what's listening on port 5000
netstat -ano | findstr ":5000"

# Expected output should show LISTENING status
```

### Test Connection with PowerShell
```powershell
# Simple test
$response = Invoke-WebRequest -Uri 'http://127.0.0.1:5000' -UseBasicParsing
$response.StatusCode
# Should return: 200
```

### Check Process ID
```powershell
# Find Python process
Get-Process python | Select-Object ProcessName, Id, WorkingSet

# Kill if needed
Stop-Process -ProcessName python -Force
```

---

## Complete Troubleshooting Guide

### Issue: Connection Refused (ERR_CONNECTION_REFUSED)

**Cause**: Server not running or port not bound

**Solution**:
```powershell
# 1. Stop all Python processes
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force

# 2. Wait a moment
Start-Sleep -Seconds 2

# 3. Navigate to project
cd "c:\Users\zaman\OneDrive\DCA DOCS\Seicho-chu no toshi\trading-bot"

# 4. Start fresh
python dashboard.py

# 5. Wait for "Running on..." message (3-5 seconds)
# 6. Open http://127.0.0.1:5000 in browser
```

---

### Issue: Port 5000 Already in Use

**Error**: `OSError: [WinError 10048] Only one usage of each socket address`

**Solution - Use Different Port**:
```powershell
# Start on port 8000 instead
python -c "from dashboard import app; app.run(port=8000, debug=False)"

# Then open browser to:
# http://127.0.0.1:8000
```

**Or find and kill the process**:
```powershell
# Find what's using port 5000
netstat -ano | findstr ":5000"

# Kill by Process ID (replace XXXX with PID)
taskkill /PID XXXX /F

# Then restart dashboard
python dashboard.py
```

---

### Issue: Connection Times Out

**Error**: `ERR_CONNECTION_TIMED_OUT`

**Solution**:
```powershell
# 1. Check if server is fully loaded (wait 5 seconds after starting)

# 2. Try local IP instead of localhost
# Open: http://127.0.0.1:5000
# Instead of: http://localhost:5000

# 3. Check Windows Firewall
# Settings > Privacy & Security > Windows Firewall
# Add Python to allowed apps

# 4. Disable firewall temporarily (for testing)
Set-NetFirewallProfile -Profile Domain, Public, Private -Enabled $False

# 5. Re-enable after testing
Set-NetFirewallProfile -Profile Domain, Public, Private -Enabled $True
```

---

### Issue: Browser Shows Blank Page

**Cause**: JavaScript error or template not loading

**Solution**:
```powershell
# 1. Open browser console: F12
# 2. Check Console tab for errors

# 3. Check Network tab
# - Should see GET / returning 200 OK
# - HTML file loaded

# 4. Clear browser cache
# Chrome: Ctrl+Shift+Delete
# Firefox: Ctrl+Shift+Delete

# 5. Try different browser
# Edge, Chrome, Firefox
```

---

### Issue: Charts Not Displaying

**Cause**: API endpoints returning errors

**Solution**:
```powershell
# 1. Check console (F12) for errors
# 2. Check Network tab for failed requests
# 3. Look for 400 or 500 error responses

# 4. Check dashboard logs
cat logs/trading_bot.log | tail -50

# 5. Restart and check for warnings
python dashboard.py

# 6. Ensure exchange API working
# Check .env has valid configuration
```

---

## Browser Access URLs

### Local Machine
```
http://127.0.0.1:5000     ✓ RECOMMENDED
http://localhost:5000     ✓ Alternative
```

### From Network (if enabled)
```
http://192.168.1.11:5000  ✓ Network access
```

### On Different Port
```
http://127.0.0.1:8000     ✓ Custom port
```

---

## Advanced Troubleshooting

### Check Python Version
```powershell
python --version
# Should be: Python 3.9+
```

### Check Flask Installation
```powershell
python -c "import flask; print(flask.__version__)"
# Should print: 3.1.2 or similar
```

### Check All Dependencies
```powershell
python -c "
from dashboard import app
print('✓ Dashboard imports successfully')
print('✓ All dependencies available')
"
```

### Run with Debug Mode
```powershell
python -c "from dashboard import app; app.run(debug=True, port=5000)"
# Shows detailed error messages
```

### Check Application Logs
```powershell
# View last 50 lines of log
Get-Content logs/trading_bot.log -Tail 50

# Or follow log in real-time
Get-Content -Path logs/trading_bot.log -Wait
```

---

## Windows Firewall Configuration

### Allow Python Through Firewall
```powershell
# Run as Administrator
New-NetFirewallRule -DisplayName "Python Flask" `
  -Direction Inbound -Program "C:\Users\zaman\AppData\Local\Programs\Python\Python313\python.exe" `
  -Action Allow
```

### Check Current Rules
```powershell
Get-NetFirewallRule -DisplayName "*Python*" | Get-NetFirewallPortFilter
```

---

## Network Test Commands

### Test HTTP Connection
```powershell
# Test if port 5000 responds
Test-NetConnection -ComputerName 127.0.0.1 -Port 5000

# Expected: TcpTestSucceeded: True
```

### Verify Port is Listening
```powershell
netstat -ano | findstr "LISTENING.*:5000"
```

### Test from PowerShell
```powershell
try {
    $web = New-Object System.Net.WebClient
    $content = $web.DownloadString("http://127.0.0.1:5000")
    Write-Host "Connected! Page length: $($content.Length) bytes"
} catch {
    Write-Host "Connection failed: $($_.Exception.Message)"
}
```

---

## Quick Reference - What to Try

| Problem | Quick Fix |
|---------|-----------|
| Connection refused | `python dashboard.py` |
| Port in use | `python -c "from dashboard import app; app.run(port=8000)"` |
| Blank page | Press F12 → Console → Check for errors |
| Slow loading | Wait 5 seconds after "Running on" appears |
| Browser cache | Hard refresh: `Ctrl+Shift+R` |
| Firewall blocking | Allow Python in Windows Firewall |
| Old process stuck | `Get-Process python \| Stop-Process -Force` |

---

## Dashboard Status Check

### All Systems Go ✅
```
✓ Flask server running
✓ API endpoints responding
✓ Port 5000 listening
✓ No firewall blocking
✓ Browser can connect
```

### To Verify:
```powershell
# 1. Dashboard running?
Get-Process python | Where-Object {$_.ProcessName -eq "python"}

# 2. Port listening?
netstat -ano | findstr ":5000"

# 3. Can reach it?
Test-NetConnection -ComputerName 127.0.0.1 -Port 5000
```

---

## If Still Not Working

1. **Restart everything**:
   ```powershell
   Get-Process python | Stop-Process -Force
   Start-Sleep -Seconds 3
   python dashboard.py
   ```

2. **Check browser console** (F12 > Console tab):
   - Look for red error messages
   - Check Network tab for failed requests

3. **Try different port**:
   ```powershell
   python -c "from dashboard import app; app.run(port=9000)"
   # Open: http://127.0.0.1:9000
   ```

4. **Reinstall Flask**:
   ```powershell
   python -m pip install flask --force-reinstall
   python dashboard.py
   ```

5. **Check logs**:
   ```powershell
   Get-Content logs/trading_bot.log -Tail 100
   ```

---

## Support

If none of these work, check:
- `logs/trading_bot.log` for error details
- Browser console (F12) for JavaScript errors
- Windows Event Viewer for system errors
- Firewall rules for Python blocking

---

**Status**: 🟢 Dashboard is now running on http://127.0.0.1:5000

**Next**: Open your browser and connect!
