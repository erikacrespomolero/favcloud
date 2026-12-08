'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import streamlit as st

from fav.ui.container import ServiceContainer


class MetricsPage:
    """Page that shows how the user has reacted to the suggestions."""

    def __init__(self, container: ServiceContainer):
        """Initializes the page.

        Args:
            container: Shared application services.
        """
        self._feedback_repository = container.feedback_repository

    def render(self, user_id: str) -> None:
        """Draws the page.

        Args:
            user_id: User whose feedback is summarized.
        """
        st.header("Learning metrics")
        counts = self._feedback_repository.count_by_action(user_id)
        total = sum(counts.values())
        if total == 0:
            st.info("No feedback yet. Accept or reject some outfits first.")
            return
        useful = counts.get("accept", 0) + counts.get("modify", 0)
        st.metric("Accepted or modified", f"{useful / total:.0%}")
        st.metric("Feedback events", total)
        st.bar_chart(counts)
