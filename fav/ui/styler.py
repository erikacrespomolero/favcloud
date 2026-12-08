'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import base64
from pathlib import Path

import streamlit as st

MIME_TYPES = {".jpg": "image/jpeg", ".png": "image/png"}
ACCENT_COLOR = "#8c5a3c"


class PageStyler:
    """Builds and applies the CSS that decorates the pages."""

    def __init__(self, assets_directory: Path):
        """Initializes the styler.

        Args:
            assets_directory: Folder that contains the "backgrounds" and "icons" folders.
        """
        self._assets_directory = assets_directory
        self._uri_cache = {}

    def apply(self, *css_blocks: str) -> None:
        """Injects CSS blocks into the page.

        Args:
            *css_blocks: CSS texts to apply together.
        """
        st.markdown(f"<style>{''.join(css_blocks)}</style>", unsafe_allow_html=True)

    def panel_css(self, max_width: int) -> str:
        """Styles the content area as a light panel over the background.

        Args:
            max_width: Maximum width of the panel in pixels.

        Returns:
            The CSS text.
        """
        return (
            'header[data-testid="stHeader"] {background: transparent;}'
            "#MainMenu, footer, [data-testid=\"stToolbar\"] {visibility: hidden;}"
            f".block-container {{max-width: {max_width}px; background: rgba(255,249,240,0.97);"
            "border-radius: 22px; padding: 1.5rem 2.5rem 2.5rem; margin-top: 1rem;"
            "box-shadow: 0 10px 40px rgba(0,0,0,0.3);}"
        )

    def background_css(self, file_name: str, cover: bool, tile_width: int = 400) -> str:
        """Sets the page background from an image of the backgrounds folder.

        Args:
            file_name: Image file name inside the backgrounds folder.
            cover: True to stretch one image over the page, False to repeat it as a tile.
            tile_width: Width in pixels of each tile when it is repeated.

        Returns:
            The CSS text.
        """
        uri = self._data_uri(f"backgrounds/{file_name}")
        if cover:
            layout = "background-size: cover; background-position: center; background-repeat: no-repeat;"
        else:
            layout = f"background-size: {tile_width}px auto; background-repeat: repeat;"
        return f".stApp {{background-image: url({uri}); background-attachment: fixed; {layout}}}"

    def navigation_css(self, sections: tuple, active_key: str) -> str:
        """Turns the navigation buttons into image buttons with an animal icon.

        Args:
            sections: Section objects with key and icon_file attributes.
            active_key: Key of the section currently shown.

        Returns:
            The CSS text.
        """
        blocks = []
        for section in sections:
            selector = f".st-key-nav_{section.key} button"
            border = ACCENT_COLOR if section.key == active_key else "rgba(140,90,60,0.25)"
            shadow = "0 6px 18px rgba(140,90,60,0.4)" if section.key == active_key else "none"
            icon = self._data_uri(f"icons/{section.icon_file}")
            blocks.append(
                f"{selector} {{background: rgba(255,249,240,0.95) url({icon}) no-repeat center 10px / auto 120px !important;"
                f"height: 195px; padding-top: 135px; border: 2px solid {border}; border-radius: 18px;"
                f"box-shadow: {shadow}; transition: transform 0.15s;}}"
                f"{selector}:hover {{transform: translateY(-4px); border-color: {ACCENT_COLOR};}}"
                f"{selector} p {{font-weight: 600;}}")
        return "".join(blocks)

    def _data_uri(self, relative_path: str) -> str:
        """Encodes an asset as a data URI, caching the result.

        Args:
            relative_path: Path of the file inside the assets folder.

        Returns:
            The data URI text.
        """
        if relative_path not in self._uri_cache:
            path = self._assets_directory / relative_path
            encoded = base64.b64encode(path.read_bytes()).decode()
            self._uri_cache[relative_path] = f"data:{MIME_TYPES[path.suffix]};base64,{encoded}"
        return self._uri_cache[relative_path]
