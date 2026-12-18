import streamlit as st

from utils.paths import ASSETS_DIR

st.set_page_config(
    page_title="Guidelines",
    page_icon=":material/info:",
    layout="wide",
)


MD_PATH = ASSETS_DIR / "kap5_eos_schengen.md"
SOURCE_URL = "https://www.dfo.no/veileder-til-utredningsinstruksen/kap-5-eos-og-schengen-saker"
OTHER_URL = "https://www.regjeringen.no/contentassets/fb9f8af4b54844f2821589b3d73b821e/utredningsinstruksen.pdf"

col_title, col_link1, col_link2 = st.columns([4, 1, 1], vertical_alignment="center")

with col_title:
    st.title("Guidelines for Norwegian Officials")

with col_link1:
    st.link_button("Les originalen hos DFØ", SOURCE_URL,
                   icon=":material/open_in_new:", width="stretch")

with col_link2:
    st.link_button("Utredningsinstruksen", OTHER_URL,
                   icon=":material/picture_as_pdf:", width="stretch")

st.caption("Kilde: DFØ, Veileder til utredningsinstruksen")

st.markdown(MD_PATH.read_text(encoding="utf-8"), unsafe_allow_html=True)
