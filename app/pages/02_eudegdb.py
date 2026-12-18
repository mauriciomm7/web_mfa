from urllib.parse import urlparse
import streamlit as st
import duckdb
import pandas as pd

st.set_page_config(layout='wide', page_title='EU DIMs DB', initial_sidebar_state='collapsed')
st.title("EU Delegated and Implementing Acts Database", text_alignment='left')

MFA_DB_PATH = "C:/gitprojects/mfa26pil/mfa26pil/web_mfa/db/mfa_db.duckdb"

SELECTED_COLS = ['pid', 'EEA', 'process_type', 'status_pct', 'start_date', 'pid_title',
                 'summary', 'responsible_authority', 'leading_service', 'leading_person',
                 'subjectmatter', 'procedure_url',
                 'eea_relevant', 'stage']

ACTORS = {
    "EP":   ("European Parliament", ":material/account_balance:"),
    "EC":   ("European Commission", ":material/gavel:"),
    "EUCO": ("European Council / Council", ":material/groups:"),
}


# ===== DATA (cached) =====
@st.cache_data
def load():
    with duckdb.connect(str(MFA_DB_PATH), read_only=True) as cnx:
        prod_ai_df = cnx.execute("SELECT * FROM prod_ai ORDER BY uid DESC").df()
        prods_df = cnx.execute("SELECT * FROM prods ORDER BY pid DESC").df()
        prod_files_df = cnx.execute("SELECT * FROM prod_files ORDER BY pid DESC").df()

    prods_df['leading_service'] = prods_df['leading_service'].str.replace("Directorate-General", "DG")
    prods_df["start_date"] = pd.to_datetime(prods_df["start_date"].astype(str), format="%Y%m%d")
    prods_df["EEA"] = prods_df["eea_relevant"].map({True: "Yes", False: "No"})
    prods_df["stage"] = prods_df["status_pct"].map(lambda x: "completed" if x == 100 else "ongoing")
    cols_present = [c for c in SELECTED_COLS if c in prods_df.columns or c in prod_ai_df.columns]
    eudb = pd.merge(prods_df, prod_ai_df, how='left', on='uid')[cols_present]
    eudb["has_docs"] = eudb["pid"].isin(prod_files_df["pid"])

    eea_pending_total = int((prods_df["eea_relevant"] & (prods_df["stage"] == "ongoing")).sum())
    laps_pending = int((prods_df['status_pct'] < 100).sum())
    return eudb, prod_files_df, eea_pending_total, laps_pending


eudb, prod_files_df, eea_pending_total, laps_pending = load()


# ===== SIDE PANEL =====
def file_label(url, n):
    host = urlparse(url).netloc.replace("www.", "")
    return f"Document {n} · {host}"


def section_files(pid):
    st.markdown("**Documents**")
    g = prod_files_df[prod_files_df["pid"] == pid]
    if g.empty:
        st.caption("No files.")
        return
    for code, (name, icon) in ACTORS.items():
        sub = g[g["actor"] == code]
        if sub.empty:
            continue
        st.caption(f"{icon} {name} ({code}) · {len(sub)}")
        for i, url in enumerate(sub["url"], start=1):
            st.link_button(file_label(url, i), url=url,
                           icon=":material/open_in_new:", key=f"{pid}-{code}-{i}")


@st.dialog("Proposal", position="right")
def render_panel(pid):
    c = eudb.loc[eudb["pid"] == pid].iloc[0]

    def clean(v, default="-"):
        return default if v is None or (isinstance(v, float) and pd.isna(v)) or v == "" else v

    st.subheader(c["pid_title"])

    with st.container(horizontal=True, gap="small"):
        st.badge("EEA relevant" if c["eea_relevant"] else "Not EEA",
                 icon=":material/flag:", color="primary" if c["eea_relevant"] else "gray")
        if c["status_pct"] < 100:
            st.badge("Ongoing", icon=":material/warning:", color="red")

    st.progress(int(c["status_pct"]))

    start = c["start_date"]
    start_txt = f"{start:%d %b %Y}" if pd.notna(start) else "-"
    st.caption(f"{pid} · {clean(c.get('leading_service'))}")
    st.caption(f":material/calendar_today: **{start_txt}**  ·  :material/person: {clean(c.get('leading_person'))}")

    subjects = c.get("subjectmatter")
    if subjects is None or isinstance(subjects, float):
        subjects = []
    elif isinstance(subjects, str):
        subjects = [s.strip() for s in subjects.split(",") if s.strip()]
    else:
        subjects = [str(s) for s in subjects]
    if subjects:
        st.markdown("**Subject matter**")
        st.markdown(" ".join(f":gray-badge[{s}]" for s in subjects))

    st.markdown("**AI summary**")
    st.write(clean(c.get("summary"), "No summary yet."))

    st.markdown("**Likely Norwegian ministry**")
    st.write(clean(c.get("responsible_authority")))

    section_files(pid)
    if c.get("procedure_url"):
        st.divider()
        st.link_button("Open on EUR-Lex", url=c["procedure_url"],
                       icon=":material/open_in_new:", type="primary", width="stretch")


# ===== CONTROLS =====
row1 = st.columns([1, 1, 2, 2], vertical_alignment="bottom", gap="xsmall")
with row1[0]:
    display_subset = st.segmented_control("Data Segmentation", ["All", "Ongoing", "Completed"],
                                          label_visibility='collapsed', default="All")
with row1[1]:
    filter_by = st.pills("Filter by category", label_visibility="collapsed",
                         options=["EEA"], selection_mode="multi")
with row1[2]:
    dg_options = sorted(eudb["leading_service"].dropna().unique())
    dgs = st.multiselect("Leading service", dg_options, placeholder="All DGs",
                         label_visibility="collapsed")
with row1[3]:
    search = st.text_input("Search", placeholder="Search in title, summary, people...",
                           type="search", live=True, icon=":material/search:", key="search",
                           label_visibility="collapsed")

row2 = st.columns([1, 1, 4], gap="small")
with row2[0]:
    recent_only = st.toggle("Last 12 months")
with row2[1]:
    docs_only = st.toggle("Has documents")


# ===== FILTERING =====
view = eudb.copy()

if display_subset in ("Ongoing", "Completed"):
    view = view[view["stage"] == display_subset.lower()]

if "EEA" in (filter_by or []):
    view = view[view["eea_relevant"] == True]

if dgs:
    view = view[view["leading_service"].isin(dgs)]

if recent_only:
    cutoff = pd.Timestamp.today().normalize() - pd.DateOffset(months=12)
    view = view[view["start_date"] >= cutoff]

if docs_only:
    view = view[view["has_docs"]]

if search:
    hay_cols = [c for c in ["process_type", "pid_title", "summary", "leading_person",
                            "responsible_authority", "subjectmatter"] if c in view.columns]
    mask = pd.Series(False, index=view.index)
    for c in hay_cols:
        mask |= view[c].fillna("").astype(str).str.contains(search, case=False, regex=False)
    view = view[mask]

view = view.reset_index(drop=True)
view.insert(0, "details", ":material/right_panel_open:")


# ===== METRICS (reflect current filters) =====
with st.container(horizontal=True):
    st.metric("Ongoing", laps_pending, icon=":material/inbox:", border=True, width=150)
    st.metric("EEA Relevant", eea_pending_total,
              delta_color="gray", delta_arrow="off", icon=":material/flag:",
              help="Number of EU Legal Act Proposals that are of EEA Relevance",
              border=True, width=200)
    st.metric("Matching filters", len(view), icon=":material/filter_alt:", border=True, width=180)
    st.metric("Avg. progress",
              f"{view['status_pct'].mean():.0f}%" if len(view) else "-",
              icon=":material/trending_up:", border=True, width=180)



def on_details():
    st.session_state.open_pid = view.iloc[st.session_state.details_click.row]["pid"]


# ===== TABLE =====
prods_config = {
    "details": st.column_config.ButtonColumn("", type="tertiary",
                                             on_click=on_details, key="details_click"),
    "pid": st.column_config.TextColumn(label="ID", width=None),
    "EEA": st.column_config.MarkdownColumn(label="EEA",
                                           help="Does the legal act proposal concern Norway?",
                                           width=None),
    "start_date": st.column_config.DateColumn("Start Date", format="DD MMM YYYY", width=None),
    "process_type": st.column_config.TextColumn(label="Procedure", max_chars=10,
                                                help="What kind of EU Legal Procedure is being used?"),
    "status_pct": st.column_config.ProgressColumn(label="Progress",
                                                  help="How close is this legal act to being completed?",
                                                  format="%.1f%%", min_value=0, max_value=100),
    "pid_title": st.column_config.TextColumn(label="Title", help="Lex Proposal Title", max_chars=20),
    "summary": st.column_config.TextColumn(label="AI Summary",
                                           help="Summary generated by GPT-5.4 mini", max_chars=20),
    "responsible_authority": st.column_config.TextColumn(
        label="Likely Norwegian Ministry",
        help="Most likely ministry or Norwegian public office responsible for implementation.",
        max_chars=20),
    "leading_service": st.column_config.TextColumn(label="Leading Service", max_chars=20, width=None),
    "leading_person": st.column_config.TextColumn(label="Lead DG", width=None),
    "subjectmatter": st.column_config.ListColumn(label="Subject Matter",
                                                 help="Subject matter classification areas.",
                                                 width="medium"),
    "procedure_url": st.column_config.LinkColumn(label="EUR-Lex",
                                                 help="Open the procedure on EUR-Lex",
                                                 display_text="EUR-Lex ↗"),
    "eea_relevant": None,
    "stage": None,
    "has_docs": None,
}

st.dataframe(view, column_config=prods_config, hide_index=True)
st.caption(f"Showing {len(view)} of {len(eudb)} proposals")

if pid := st.session_state.pop("open_pid", None):
    render_panel(pid)