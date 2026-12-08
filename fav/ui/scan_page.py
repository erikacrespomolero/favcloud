'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

import streamlit as st
from PIL import Image
from pi_heif import register_heif_opener

from fav.config import CATEGORIES, COLOR_PALETTE, MATERIALS
from fav.models import Garment, ScanResult
from fav.ui.container import ServiceContainer

register_heif_opener()  # Lets Pillow open iPhone HEIC/HEIF photos.


class ScanPage:
    """Page where the user photographs garments and saves them to the wardrobe."""

    PATTERNS = ("plain", "patterned")

    def __init__(self, container: ServiceContainer):
        """Initializes the page.

        Args:
            container: Shared application services.
        """
        self._scanner = container.scanner
        self._wardrobe = container.wardrobe
        self._images = container.images

    def render(self, user_id: str) -> None:
        """Draws the page.

        Args:
            user_id: User who owns the wardrobe.
        """
        st.header("Scan garments")
        if not self._scanner.has_detector():
            st.info("No detector weights found: the whole photo is treated as one "
                    "garment. Choose its category manually.")
        image_file = self._read_image()
        if image_file is not None and st.button("Analyze photo"):
            with st.spinner("Analyzing (the first run downloads a model and can take a few minutes)..."):
                image = Image.open(image_file).convert("RGB")
                st.session_state["scan_results"] = self._scanner.scan(image)
        for index, result in enumerate(st.session_state.get("scan_results", [])):
            self._render_result_form(user_id, index, result)

    def _read_image(self):
        """Offers photo upload and camera capture.

        Returns:
            The uploaded or captured file, or None.
        """
        upload_tab, camera_tab = st.tabs(["Upload photo", "Use camera"])
        with upload_tab:
            uploaded = st.file_uploader("Garment photo", type=["jpg", "jpeg", "png", "heic", "heif"])
        with camera_tab:
            captured = st.camera_input("Take a photo")
        return uploaded if uploaded is not None else captured

    def _render_result_form(self, user_id: str, index: int, result: ScanResult) -> None:
        """Shows one detected garment and a form to confirm its attributes.

        Args:
            user_id: User who owns the wardrobe.
            index: Position of the result, used for unique widget keys.
            result: Detected garment.
        """
        columns = st.columns([1, 2])
        columns[0].image(result.cutout, caption=f"{result.label} ({result.confidence:.0%})")
        colors = list(COLOR_PALETTE) + ["unknown"]
        with columns[1].form(f"garment_form_{index}"):
            category = st.selectbox("Category", CATEGORIES,
                                    index=CATEGORIES.index(result.category))
            color = st.selectbox("Main colour", colors, index=colors.index(result.color))
            pattern = st.selectbox("Pattern", self.PATTERNS,
                                   index=self.PATTERNS.index(result.pattern))
            material = st.selectbox("Material (suggested, please check)", MATERIALS,
                                    index=MATERIALS.index(result.material))
            warmth = st.slider("Warmth (1 light - 5 warm)", 1, 5, result.warmth)
            formality = st.slider("Formality (1 sporty - 5 formal)", 1, 5, result.formality)
            if st.form_submit_button("Save to wardrobe"):
                garment = Garment(user_id, category, result.label, color, pattern,
                                  material, warmth, formality,
                                  self._images.save(result.cutout))
                self._wardrobe.add(garment)
                st.success("Garment saved")
