import streamlit as st

st.set_page_config("Login",layout="centered")

if not st.session_state.get("authed"):
    st.title("EU Legal Act Proposals Database")
    with st.form("login"):
        user = st.text_input("Username")
        pw = st.text_input("Password", type="password")
        if st.form_submit_button("Log in", type="primary"):
            st.session_state.authed = True
            st.session_state.user = user or "guest"
            st.rerun()
    st.stop()

# everything below only runs when logged in
with st.sidebar:
    st.caption(f"Signed in as {st.session_state.user}")
    if st.button("Log out"):
        st.session_state.clear()
        st.rerun()