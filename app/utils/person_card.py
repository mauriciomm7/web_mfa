""" PERSON CARD """
import streamlit as st

# ROOT = Path("C:/gitprojects/mfa26pil/mfa26pil/web_mfa")

def person_card(p: dict, photo_width: int = 250) -> None:
    left, right = st.columns([1, 3], gap="medium")

    with left:
        photo = p.get("photo")  # URL, local path, or bytes
        if photo:
            st.image(photo, width=photo_width,)
        else:
            # placeholder if no photo is given
            st.markdown(
                f"<div style='width:{photo_width}px;height:{photo_width}px;"
                "border-radius:8px;background:#e5e7eb;display:flex;"
                "align-items:center;justify-content:center;font-size:2rem;"
                "color:#6b7280;'>"
                f"{''.join(w[0] for w in p['name'].split()[:2]).upper()}</div>",
                unsafe_allow_html=True,
            )

    with right:
        st.markdown(f"**{p['name']}** · {p.get('role', '')}")
        if p.get("bio"):
            st.caption(p["bio"])
        links = p.get("links") or {}
        if links:
            st.markdown(" · ".join(f"[{k}]({v})" for k, v in links.items()))