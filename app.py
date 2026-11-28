"""Streamlit entry point. Run with: python -m streamlit run app.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from visaguard.ui.app import main  # noqa: E402

main()
