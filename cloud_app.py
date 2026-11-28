"""Community Cloud entry: same consumer UI, public policy locked on the server."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from visaguard import config  # noqa: E402
from visaguard.ui.app import main  # noqa: E402

# Root Streamlit secrets can populate environment variables. A public-entry lock
# must therefore live outside configuration that a copied secret could override.
config.PUBLIC_ENTRY_POINT = True
main()
