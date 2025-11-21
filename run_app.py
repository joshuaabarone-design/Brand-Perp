"""
Deployment entry point for AI Tools Hub
This file exists to work with deployment configurations that expect a specific filename.
It simply runs the main app.py launcher.
"""
import subprocess
import sys

# Run the main app.py using streamlit
sys.exit(subprocess.call(['streamlit', 'run', 'app.py', '--server.port', '5000']))
