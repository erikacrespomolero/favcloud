'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import os

import streamlit as st

from fav.config import Settings
from fav.ui.container import ServiceContainer
from fav.ui.metrics_page import MetricsPage
from fav.ui.navigation import SECTIONS, NavigationBar
from fav.ui.outfit_page import OutfitPage
from fav.ui.scan_page import ScanPage
from fav.ui.wardrobe_page import WardrobePage
from fav.ui.welcome_page import WelcomePage


def read_secrets() -> dict:
    """Reads the Streamlit secrets, which may not exist when running locally.

    Returns:
        The top-level secrets, or an empty dictionary if there are none.
    """
    try:
        return dict(st.secrets)
    except FileNotFoundError:
        return {}


@st.cache_resource
def load_container() -> ServiceContainer:
    """Creates the service container once per Streamlit server process.

    Returns:
        The shared ServiceContainer.
    """
    return ServiceContainer(Settings.from_mappings(os.environ, read_secrets()))


class FashionVictimApp:
    """Main window: welcome screen, account bar, animal navigation and pages."""

    def __init__(self):
        """Builds the pages from the shared services."""
        st.set_page_config(page_title="Fashion Victim", page_icon="👗", layout="wide",
                           initial_sidebar_state="collapsed")
        container = load_container()
        self._styler = container.styler
        self._navigation = NavigationBar()
        self._welcome_page = WelcomePage(container.auth, container.settings.assets_directory)
        self._pages = {
            "scan": ScanPage(container),
            "wardrobe": WardrobePage(container),
            "outfits": OutfitPage(container),
            "metrics": MetricsPage(container),
        }

    def run(self) -> None:
        """Shows the welcome screen or, once logged in, the selected section."""
        username = st.session_state.get("username")
        if username is None:
            self._styler.apply(self._styler.panel_css(640),
                               self._styler.background_css("welcome.jpg", cover=True))
            self._welcome_page.render()
            return
        self._render_account_bar(username)
        section = self._navigation.render()
        self._styler.apply(self._styler.panel_css(1100),
                           self._styler.background_css(section.background_file, cover=False),
                           self._styler.navigation_css(SECTIONS, section.key))
        self._pages[section.key].render(username)

    def _render_account_bar(self, username: str) -> None:
        """Shows the title, the signed in user and the log out button.

        Args:
            username: User who is signed in.
        """
        title_column, user_column, logout_column = st.columns([5, 3, 1])
        title_column.markdown("### Fashion Victim")
        user_column.markdown(f"Signed in as **{username}**")
        if logout_column.button("Log out"):
            st.session_state.clear()
            st.rerun()
