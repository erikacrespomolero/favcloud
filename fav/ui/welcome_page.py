'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from pathlib import Path

import streamlit as st

from fav.accounts.auth_service import AuthError, AuthService
from fav.ui.navigation import SECTIONS


class WelcomePage:
    """Welcome screen with the log in and sign up forms."""

    def __init__(self, auth: AuthService, assets_directory: Path):
        """Initializes the page.

        Args:
            auth: Service that checks credentials and creates accounts.
            assets_directory: Folder that contains the "icons" folder.
        """
        self._auth = auth
        self._assets_directory = assets_directory

    def render(self) -> None:
        """Draws the welcome title, the animals and the account forms."""
        st.markdown("<h1 style='text-align:center'>Welcome to Fashion Victim</h1>"
                    "<p style='text-align:center'>Your smart digital wardrobe: scan your "
                    "clothes and get outfits for the weather and the occasion.</p>",
                    unsafe_allow_html=True)
        columns = st.columns(len(SECTIONS))
        for column, section in zip(columns, SECTIONS):
            column.image(str(self._assets_directory / "icons" / section.icon_file))
        login_tab, register_tab = st.tabs(["Log in", "Create account"])
        with login_tab:
            self._render_login()
        with register_tab:
            self._render_register()

    def _render_login(self) -> None:
        """Draws the log in form and handles its submission."""
        with st.form("login_form"):
            username = st.text_input("User name")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            self._finish(lambda: self._auth.login(username, password))

    def _render_register(self) -> None:
        """Draws the sign up form and handles its submission."""
        with st.form("register_form"):
            username = st.text_input("Choose a user name")
            password = st.text_input("Choose a password (8+ characters)", type="password")
            confirmation = st.text_input("Repeat the password", type="password")
            invite_code = st.text_input("Invitation code") if self._auth.requires_invite else ""
            submitted = st.form_submit_button("Create account")
        if submitted:
            self._finish(lambda: self._auth.register(username, password, confirmation, invite_code))

    def _finish(self, authenticate) -> None:
        """Runs an authentication action and opens the session if it succeeds.

        Args:
            authenticate: Function that returns the user name or raises AuthError.
        """
        try:
            st.session_state["username"] = authenticate()
        except AuthError as error:
            st.error(str(error))
        else:
            st.rerun()
