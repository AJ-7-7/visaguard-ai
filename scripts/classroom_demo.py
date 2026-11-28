"""Explicit classroom launcher. No automatic profile or dates; use fictional entries."""

import os
import sys
from pathlib import Path

os.environ["VISAGUARD_CLASSROOM_DEMO"] = "true"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from visaguard.ui.app import main  # noqa: E402

main()
