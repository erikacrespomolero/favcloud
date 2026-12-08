'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import streamlit as st

from fav.config import CATEGORIES
from fav.models import Garment
from fav.ui.container import ServiceContainer


class WardrobePage:
    """Page that lists and manages the garments of the wardrobe."""

    COLUMN_COUNT = 4

    def __init__(self, container: ServiceContainer):
        """Initializes the page.

        Args:
            container: Shared application services.
        """
        self._wardrobe = container.wardrobe
        self._images = container.images

    def render(self, user_id: str) -> None:
        """Draws the page.

        Args:
            user_id: User who owns the wardrobe.
        """
        st.header("My wardrobe")
        category = st.selectbox("Filter by category", ["all", *CATEGORIES])
        garments = [garment for garment in self._wardrobe.list_by_user(user_id)
                    if category in ("all", garment.category)]
        if not garments:
            st.info("Nothing here yet. Scan some garments first.")
            return
        columns = st.columns(self.COLUMN_COUNT)
        for position, garment in enumerate(garments):
            with columns[position % self.COLUMN_COUNT]:
                self._render_garment(garment)

    def _render_garment(self, garment: Garment) -> None:
        """Shows one garment with a delete button.

        Args:
            garment: Garment to display.
        """
        st.image(self._images.load(garment.image_path),
                 caption=f"{garment.color} {garment.garment_type} ({garment.pattern})")
        if st.button("Delete", key=f"delete_{garment.garment_id}"):
            self._wardrobe.delete(garment.garment_id)
            self._images.delete(garment.image_path)
            st.rerun()
