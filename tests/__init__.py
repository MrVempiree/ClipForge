"""ClipForge test helpers: path setup shared by the test modules."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"

sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(ROOT))
