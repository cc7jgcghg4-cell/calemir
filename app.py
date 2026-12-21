"""Streamlit entry point. Run with:  streamlit run app.py"""

import streamlit as st

from calorie_counter import __version__
from calorie_counter.config import APP_TITLE


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🥗", layout="wide")
    st.title(f"🥗 {APP_TITLE}")
    st.caption(f"Sürüm {__version__}")
    st.info("Proje iskeleti hazır. Özellikler sonraki adımlarda eklenecek.")


if __name__ == "__main__":
    main()
