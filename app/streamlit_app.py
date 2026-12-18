import streamlit as st

login_page =  st.Page("pages/00_login.py", title="Login", icon=":material/login:")

db_page =     st.Page("pages/02_eudb.py", title="EU LAPs DB", icon=":material/database_search:")

db_2nd =      st.Page("pages/02_eudegdb.py",title="EU DIMs DB", icon=":material/database_search:")

memos_page = st.Page("pages/00_memos.py", title="Memos", url_path='workspace',  icon=":material/work:")

intro_page =   st.Page("pages/00_intro.py", title="Intro", icon=":material/menu_book:")


about_page = st.Page("pages/00_about.py", title="About", url_path='about',  icon=":material/info:")
maintain_page = st.Page("pages/04_maintain.py", title="Maintenance", url_path='maintain', icon=":material/construction:")

guide_page = st.Page("pages/04_guide.py", title="Guidelines", url_path='guide', icon=":material/info:")

pages_dict = {"Account": [login_page],
              "Databases":[db_page,db_2nd], 
              "Workspace":[memos_page],
              "Knowledge Base":[intro_page,guide_page, maintain_page,],
              "Credits": [about_page,]}

st.set_page_config(page_title="EU Legal Acts Proposals", page_icon=":material/database:",)
pg = st.navigation(pages_dict)
pg.run()