#!/usr/bin/env python
"""Minimal Flask test"""

from flask import Flask
import time
import threading
import sys

app = Flask(__name__)

@app.route('/test')
def test():
    return {'status': 'ok'}

def run_flask():
    """Run Flask in main thread"""
    print("Starting Flask...")
    sys.stdout.flush()
    try:
        app.run(host='127.0.0.1', port=5001, debug=False, use_reloader=False)
    except Exception as e:
        print(f"Flask error: {e}")
        import traceback
        traceback.print_exc()
    print("Flask stopped")
    sys.stdout.flush()

if __name__ == '__main__':
    print("Starting server...")
    sys.stdout.flush()
    run_flask()
