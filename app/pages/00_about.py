# type: ignore
import streamlit as st

from utils.paths import ASSETS_DIR
from utils.person_card import person_card

st.set_page_config(page_title="Team",layout="centered", page_icon=":material/people:")
st.header("Team")
st.space() 

PEOPLE = [
    {
        "photo": ASSETS_DIR / "mmm_img.png",
        "name": "Mauricio Mandujano Manriquez",
        "role": "Researcher and Data Architect",
        "bio": "Ph.D. Fellow at University of Oslo",
    },
    {
        "photo": ASSETS_DIR / "erlend_img.png",
        "name": "Erlend Jørgensen",
        "role": "Researcher and Coordinator",
        "bio": "Master in Political Science at University of Oslo",
    },
    {
        "photo": ASSETS_DIR / "rieker_img.png",
        "name": "Pernille Rieker",
        "role": "Principal Investigator",
        "bio": "Centre Director and Research Professor - ARENA Centre for European Studies",
    },
]

for p in PEOPLE:
    person_card(p)
    st.divider()



# st.badge("Badge", icon=":material/star:", color="primary")
# st.badge("Beware", icon=":material/warning:", color="red")
# st.link_button("EUR-Lex", url="https://eur-lex.europa.eu/homepage.html", icon=":material/open_in_new:")
