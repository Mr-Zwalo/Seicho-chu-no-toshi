"""
Dashboard Launcher - Start the web interface
Usage: python launch_dashboard.py
Then open browser to http://localhost:5000
"""

import os
import sys
import webbrowser
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 70)
print("🚀 Ichimoku Trading Bot - Dashboard Launcher")
print("=" * 70)
print()

# Check if dashboard.py exists
if not Path("dashboard.py").exists():
    print("ERROR: dashboard.py not found!")
    sys.exit(1)

print("Starting dashboard server...")
print()
print("📊 Dashboard will be available at: http://localhost:5000")
print()
print("Features:")
print("  • Real-time price charts with Ichimoku Cloud")
print("  • Live trading signals and analysis")
print("  • Sentiment analysis display")
print("  • Trade history and statistics")
print("  • Support/resistance levels")
print("  • Start/Stop bot controls")
print()
print("Press CTRL+C to stop the server")
print()
print("=" * 70)
print()

# Wait a moment then open browser
time.sleep(2)

try:
    webbrowser.open("http://localhost:5000")
    print("✓ Opening browser...")
except Exception as e:
    print(f"Could not open browser automatically: {e}")
    print("Please navigate to http://localhost:5000 manually")

# Import and run dashboard
try:
    from dashboard import app
    app.run(debug=False, host="0.0.0.0", port=5000, threaded=True)
except KeyboardInterrupt:
    print("\n\nDashboard stopped by user")
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
