"""Launcher: `python main.py` starts the Streamlit app (same as `streamlit run app.py`).

Useful on machines where the `streamlit` command is not on PATH (common on Windows).
Extra arguments are passed on, e.g. `python main.py --server.port 8600`.
"""

import sys
from pathlib import Path

from streamlit.web import cli as streamlit_cli

APP_FILE = Path(__file__).resolve().with_name("app.py")


def main() -> None:
    # Streamlit reads .streamlit/config.toml from the *current* folder, so the
    # privacy setting is also passed here in case main.py is run from elsewhere.
    sys.argv = ["streamlit", "run", str(APP_FILE), "--browser.gatherUsageStats=false", *sys.argv[1:]]
    sys.exit(streamlit_cli.main())


if __name__ == "__main__":
    main()
