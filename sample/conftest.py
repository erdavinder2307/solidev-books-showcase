"""Lets `python -m pytest sample` import gst_split from this folder."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
