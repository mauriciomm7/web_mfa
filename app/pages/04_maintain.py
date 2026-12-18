import streamlit as st
import pandas as pd
st.set_page_config(page_title='Project Maintenance',
                   page_icon=":material/construction:",
                   layout="centered",)




st.title("Project Maintenance")

st.markdown("""
This page provides detailed information into how to upkeep this project. 
It provides the conceptual basis, shared vocabualary and minimal technical 
specifications for understading the project architecture.
            """)


c1, c2, c3 = st.columns(3)
c1.badge("Phase 1: Data Acquisition", icon=":material/sync:", color="green")
c2.badge("Phase 2: Database Creation", icon=":material/database:", color="blue")
c3.badge("Phase 3: App Deployment", icon=":material/web_asset:", color="gray")

# st.badge("Phase 1: Data Acquisition", icon=":material/sync:", color="green")

st.text(""" 
        """)

st.header("Concepts")

st.markdown("""
            `celex` --  Unique identifiers used on EUR-Lex.
            
            `lid` -- Legal act proposal Identifier
            
            `pid` -- Process identifier
            """)

st.header("Tables")

st.markdown("""Tables follow a three layer separation of concerns 1) universe definition, 2) entry maker , 
            and 3) action performer. This allows for flexibility becuase the quering universe can change""" )


st.subheader("Should not be modified")
st.text("There are some columns that should not be modified.")
col_notes_df = pd.DataFrame(
    [{"Name": "**celex**",
      "Table": "LAP",
      "Reason": "Typos are part of the path that works, that's why the naturalization into **lid** is performed",},
     { "Name": "**lid**",
      "Table": "LAP",
      "Reason": "This is done programticallly with function `celex_to_lid()`.",
      },
     ])

st.table(col_notes_df)


st.header("Parameters")
st.markdown("""
- `insert`   - parameter reserved for appending new entries based on PK.
- `coalesce` - parameter reserved for setting null values and inserting new entries based on PK.
- `upsert`   - parameter reserved for replacing all existing values and inserting new entries based on  PK.
"""
)

