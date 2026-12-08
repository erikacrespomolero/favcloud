'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from dataclasses import dataclass

import streamlit as st


@dataclass(frozen=True)
class Section:
    """A section of the application with its animal icon and background."""

    key: str
    title: str
    icon_file: str
    background_file: str


SECTIONS = (
    Section("scan", "Scan garments", "scan.png", "scan.jpg"),
    Section("wardrobe", "My wardrobe", "wardrobe.png", "wardrobe.jpg"),
    Section("outfits", "Outfit suggestions", "outfits.png", "outfits.jpg"),
    Section("metrics", "Learning metrics", "metrics.png", "metrics.jpg"),
)


class NavigationBar:
    """Row of image buttons (one animal per section) that changes the section."""

    def render(self) -> Section:
        """Draws the buttons and returns the section that must be shown.

        Returns:
            The active Section.
        """
        columns = st.columns(len(SECTIONS))
        for column, section in zip(columns, SECTIONS):
            if column.button(section.title, key=f"nav_{section.key}", use_container_width=True):
                st.session_state["section_key"] = section.key
        active_key = st.session_state.get("section_key", SECTIONS[0].key)
        return next(section for section in SECTIONS if section.key == active_key)
