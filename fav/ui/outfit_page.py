'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import time

import streamlit as st

from fav.config import STYLES
from fav.models import Outfit
from fav.ui.container import ServiceContainer


class OutfitPage:
    """Page where the user requests outfits and gives feedback on them."""

    def __init__(self, container: ServiceContainer):
        """Initializes the page.

        Args:
            container: Shared application services.
        """
        self._container = container

    def render(self, user_id: str) -> None:
        """Draws the page.

        Args:
            user_id: User requesting outfits.
        """
        st.header("Outfit suggestions")
        message = st.session_state.pop("feedback_message", None)
        if message:
            st.success(message)
        occasion_text = st.text_input("What are you doing today?",
                                      placeholder="e.g. job interview, coffee with friends")
        style = st.selectbox("Style", STYLES, index=1)
        manual_temperature = st.number_input("Temperature in °C (empty = use weather)",
                                             value=None, placeholder="Automatic")
        if st.button("Suggest outfits"):
            self._generate(user_id, occasion_text, style, manual_temperature)
        self._show_suggestions(user_id)

    def _generate(self, user_id: str, text: str, style: str, manual_temperature) -> None:
        """Builds the context, requests the outfits and stores them in the session.

        Args:
            user_id: User requesting outfits.
            text: Free text describing the occasion.
            style: Desired style.
            manual_temperature: Temperature typed by the user, or None.
        """
        start_time = time.perf_counter()
        reading = self._container.weather.get_current()
        temperature = reading.temperature if manual_temperature is None else manual_temperature
        context = self._container.context_parser.parse(text, style, temperature)
        garments = self._container.wardrobe.list_by_user(user_id)
        outfits = self._container.recommender.recommend(garments, context, user_id)
        st.session_state["suggestions"] = {
            "outfits": outfits, "context": context, "garments": garments,
            "source": reading.source, "latency": time.perf_counter() - start_time}

    def _show_suggestions(self, user_id: str) -> None:
        """Displays the stored suggestions, if any.

        Args:
            user_id: User who will give feedback.
        """
        suggestions = st.session_state.get("suggestions")
        if not suggestions:
            return
        context = suggestions["context"]
        st.caption(f"{context.occasion} | {context.temperature:.0f}°C "
                   f"({suggestions['source']}) | {suggestions['latency']:.2f} s")
        if not suggestions["outfits"]:
            st.warning("You need at least one top and one bottom in your wardrobe.")
        for index, outfit in enumerate(suggestions["outfits"]):
            self._render_outfit(user_id, index, outfit, suggestions)

    def _render_outfit(self, user_id: str, index: int, outfit: Outfit,
                       suggestions: dict) -> None:
        """Shows one outfit with its explanation and feedback controls.

        Args:
            user_id: User who gives feedback.
            index: Position of the outfit, used for unique widget keys.
            outfit: Outfit to display.
            suggestions: Stored suggestion data of the session.
        """
        st.subheader(f"Option {index + 1}")
        columns = st.columns(len(outfit.garments))
        for column, garment in zip(columns, outfit.garments):
            column.image(self._container.images.load(garment.image_path), caption=f"{garment.color} {garment.garment_type}")
        st.write(outfit.explanation)
        context, feedback = suggestions["context"], self._container.feedback
        accept_column, reject_column = st.columns(2)
        if accept_column.button("Accept", key=f"accept_{index}"):
            feedback.accept(user_id, outfit, context)
            self._finish("Outfit accepted. Thanks!")
        if reject_column.button("Reject", key=f"reject_{index}"):
            feedback.reject(user_id, outfit, context)
            self._finish("Outfit rejected. I will avoid similar ones.")
        with st.expander("Modify"):
            final_garments = st.multiselect(
                "Final garments", suggestions["garments"], default=outfit.garments,
                format_func=lambda garment: f"{garment.category}: {garment.color} {garment.garment_type}",
                key=f"modify_{index}")
            if st.button("Save changes", key=f"save_{index}") and final_garments:
                feedback.modify(user_id, outfit, final_garments, context)
                self._finish("Changes saved. Thanks!")

    def _finish(self, message: str) -> None:
        """Clears the suggestions after feedback and refreshes the page.

        Args:
            message: Confirmation message shown after the refresh.
        """
        st.session_state["feedback_message"] = message
        st.session_state["suggestions"] = None
        st.rerun()
