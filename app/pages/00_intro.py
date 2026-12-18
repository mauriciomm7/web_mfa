# type: ignore
import streamlit as st

st.set_page_config("Intro")

st.title("Introduction to EU Legal Processes", text_alignment="left") 

st.header("EUR-Lex Legal Informatics", anchor="eur-lex-legal-informatics")

st.text("What information do CELEX numbers tell us?")

st.markdown("""
There are five types of legal procedures:

- Non-legislative procedure (NLE)
- Ordinary legislative procedure (COD)
- Consultation procedure (CNS)
- Budgetary procedure (BUD)
- Special legislative procedure, EP consent required (APP)
"""
)


st.header("EU LAPs Legal Informatics")
st.markdown(""" 
``LIP`` - Legal Act Proposal
CELEX 52001PC0002 has the internal UID LAP20010002_00.

``PID`` - Process Identifier
"2021/0205(COD)" is preserved from the shared vocabulary used by the EP and the EUR-Lex.
""")



st.header("European Legislative Process", anchor="european-legislative-process")
st.markdown(
    """
| Type               | Binding? | To Whom?                                              | What it does                                                   |
| ------------------ | -------- | ----------------------------------------------------- | -------------------------------------------------------------- |
| **Regulation**     | Yes      | All Member States and individuals                     | Automatically applies everywhere without national laws needed. |
| **Directive**      | Yes      | Member States                                         | Sets goals that countries must achieve, but they decide how.   |
| **Decision**       | Yes      | Specific entities (countries, companies, individuals) | Binding only to those addressed.                               |
| **Recommendation** | No       | Specific entities (countries)                         | Suggests a course of action.                                   |
| **Opinion**        | No       | Specific entities (countries)                         | Expresses a view on a topic.                                   |
"""
)

st.header("European Parliament Procedures", anchor="european-parliament-procedures")
st.markdown(
    """
| Code | Procedure                              |
| ---- | -------------------------------------- |
| RSP  | Resolutions on topical subjects        |
| INI  | Own-initiative procedure               |
| COD  | Ordinary legislative procedure         |
| CNS  | Consultation procedure                 |
| RPS  | Implementing acts                      |
| DEA  | Delegated acts procedure               |
| GBD  | Transfer of appropriations             |
| NLE  | Non-legislative enactments             |
| DEC  | Discharge procedure                    |
| COS  | Procedure on a strategy paper (legacy) |
| BUD  | Budgetary procedure                    |
| IMM  | Members' immunity                      |
| RSO  | Internal organisation decisions        |
| AVC  | Assent procedure (legacy)              |
| REG  | Parliament's Rules of Procedure        |
| SYN  | Cooperation procedure (legacy)         |
| INL  | Legislative initiative procedure       |
| ACI  | Interinstitutional agreement procedure |
| DCE  | Written declaration (legacy)           |
| INS  | Institutional procedure                |
| APP  | Consent procedure                      |
| BUI  | Budgetary initiative                   |
"""
)


st.header("Cellar")

st.markdown(
""" 
- `EulexQuery("draft_delegated_implementing_acts").run()`

The preset selects Cellar works across all sectors by matching `cdm:work_has_resource-type` 
to one of the eight authority codes below. It reads the work’s CDM class through `rdf:type` 
and returns its date, CELEX number, sector, and English title when available. It also looks for a `pi_com:` value in `cdm:work_id_document` and returns it in EUR-Lex format, such as `PI_COM:Ares(2016)6600428`.

| Draft document | Delegated authority code | Implementing authority code |
|---|---|---|
| Act | `ACT_DEL_DRAFT` | `ACT_IMPL_DRAFT` |
| Decision | `DEC_DEL_DRAFT` | `DEC_IMPL_DRAFT` |
| Directive | `DIR_DEL_DRAFT` | `DIR_IMPL_DRAFT` |
| Regulation | `REG_DEL_DRAFT` | `REG_IMPL_DRAFT` |
""" )