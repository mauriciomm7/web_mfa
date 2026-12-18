# app/pages/00_memos.py
# app/pages/00_memos.py
import sqlite3
import zlib
from pathlib import Path
from urllib.parse import urlparse
import duckdb
import pandas as pd
import streamlit as st


st.set_page_config(layout="wide")
st.title("Memos workspace", text_alignment="left")


# ===== PATHS =====
DB_DIR = Path(__file__).resolve().parents[2] / "db"   # web_mfa/db
MFA_DB_PATH = DB_DIR / "mfa_db.duckdb"
MEMO_DB_PATH = DB_DIR / "memos.sqlite"

PRIORITY_OPTIONS = ["Yes", "No"]

ACTORS = {
    "EP":   ("European Parliament", ":material/account_balance:"),
    "EC":   ("European Commission", ":material/gavel:"),
    "EUCO": ("European Council / Council", ":material/groups:"),
}

PALETTE = ["blue", "green", "orange", "red", "violet", "#0891b2", "#ca8a04", "#db2777", "gray"]

def color_list(options: list[str]) -> list[str]:
    return [PALETTE[i % len(PALETTE)] for i in range(len(options))]


# ===== HELPERS =====
def user_color(name: str) -> str:
    # stable: depends on the name only, not its position in the list
    return PALETTE[zlib.crc32(name.encode()) % len(PALETTE)]


def to_list(v) -> list[str]:
    return [v] if v else []


def to_str(v) -> str:
    # multiselect returns a list; keep one person (the most recently added)
    if isinstance(v, (list, tuple)):
        return v[-1] if len(v) else ""
    return v or ""


# ===== MEMO STORE (SQLite) =====
def memo_conn():
    cnx = sqlite3.connect(MEMO_DB_PATH)
    cnx.execute("""CREATE TABLE IF NOT EXISTS memos(
        pid TEXT PRIMARY KEY, in_charge TEXT, notes TEXT, priority TEXT,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    cnx.execute("CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY)")
    return cnx


def read_memos() -> pd.DataFrame:
    with memo_conn() as cnx:
        df = pd.read_sql("SELECT pid, in_charge, notes, priority FROM memos", cnx)
    df["pid"] = df["pid"].astype(str)
    return df


def read_users() -> list[str]:
    with memo_conn() as cnx:
        return [r[0] for r in cnx.execute("SELECT name FROM users ORDER BY name")]


def add_user(name: str):
    with memo_conn() as cnx:
        cnx.execute("INSERT OR IGNORE INTO users(name) VALUES (?)", (name.strip(),))


def save_rows(rows: list[tuple]):
    with memo_conn() as cnx:
        cnx.executemany(
            """INSERT INTO memos(pid, in_charge, notes, priority) VALUES (?,?,?,?)
               ON CONFLICT(pid) DO UPDATE SET in_charge=excluded.in_charge,
               notes=excluded.notes, priority=excluded.priority,
               updated_at=CURRENT_TIMESTAMP""",
            rows,
        )


# ===== PROPOSALS (cached, read-only) =====
@st.cache_data
def load_proposals():
    with duckdb.connect(str(MFA_DB_PATH), read_only=True) as cnx:
        prods = cnx.execute("SELECT * FROM prods ORDER BY pid DESC").df()
        ai = cnx.execute("SELECT * FROM prod_ai ORDER BY uid DESC").df()
        files = cnx.execute("SELECT * FROM prod_files ORDER BY pid DESC").df()

    prods["leading_service"] = prods["leading_service"].str.replace("Directorate-General", "DG")
    prods["start_date"] = pd.to_datetime(prods["start_date"].astype(str), format="%Y%m%d")
    prods["EEA"] = prods["eea_relevant"].map({True: "Yes", False: "No"})
    prods["stage"] = prods["status_pct"].map(lambda x: "completed" if x == 100 else "ongoing")

    wanted = ["pid", "EEA", "start_date", "pid_title", "stage", "eea_relevant",
              "status_pct", "leading_service", "summary", "responsible_authority",
              "procedure_url"]
    df = prods.merge(ai, how="left", on="uid", suffixes=("", "_ai"))
    df = df[[c for c in wanted if c in df.columns]]
    df["pid"] = df["pid"].astype(str)
    files["pid"] = files["pid"].astype(str)
    return df, files


proposals, prod_files_df = load_proposals()


# ===== DETAILS DIALOG =====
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
def render_panel(pid: str):
    c = proposals.loc[proposals["pid"] == pid].iloc[0]
    st.subheader(c["pid_title"])
    st.badge("EEA relevant" if c["eea_relevant"] else "Not EEA",
             icon=":material/flag:", color="primary" if c["eea_relevant"] else "gray")
    if c["status_pct"] < 100:
        st.badge("Ongoing", icon=":material/warning:", color="red")
    st.progress(int(c["status_pct"]))
    st.caption(f"{pid} · {c['leading_service']} · {c['start_date']:%d %b %Y}")
    st.markdown("**AI summary**")
    st.write(c.get("summary") or "No summary yet.")
    st.markdown("**Likely Norwegian ministry**")
    st.write(c.get("responsible_authority") or "-")
    section_files(pid)
    if c.get("procedure_url"):
        st.divider()
        st.link_button("Open on EUR-Lex", url=c["procedure_url"],
                       icon=":material/open_in_new:", type="primary", width="stretch")


# ===== USER LIST =====
def _add_user_cb():
    name = st.session_state.new_user.strip()
    if name:
        add_user(name)
    st.session_state.new_user = ""


with st.expander("Manage people in charge", icon=":material/group:"):
    st.text_input("Add a person", placeholder="Type a name and press Enter",
                  key="new_user", on_change=_add_user_cb)
    st.caption(", ".join(read_users()) or "No people added yet.")


# ===== CONTROLS =====
c1, c2 = st.columns([1, 2], vertical_alignment="bottom")
with c1:
    flags = st.pills("Filters", ["EEA", "Ongoing", "Priority"],
                     selection_mode="multi", label_visibility="collapsed")
with c2:
    search = st.text_input("Search", placeholder="Search in title, notes, person...",
                           type="search", icon=":material/search:",
                           label_visibility="collapsed")


# ===== BUILD VIEW =====
memos = read_memos()
df = proposals.merge(memos, on="pid", how="left")
for col in ("in_charge", "notes"):
    df[col] = df[col].fillna("")

flags = flags or []
if "EEA" in flags:
    df = df[df["eea_relevant"] == True]
if "Ongoing" in flags:
    df = df[df["stage"] == "ongoing"]
if "Priority" in flags:
    df = df[df["priority"] == "Yes"]
if search:
    hay = df[["pid_title", "notes", "in_charge"]].fillna("").astype(str).agg(" ".join, axis=1)
    df = df[hay.str.contains(search, case=False, regex=False)]

view = df[["pid", "EEA", "start_date", "pid_title", "priority", "in_charge", "notes", ]].reset_index(drop=True)
view.insert(0, "details", ":material/right_panel_open:")

# people must be built BEFORE converting in_charge to lists
people = sorted(set(read_users()) | set(v for v in view["in_charge"] if v))
view["in_charge"] = view["in_charge"].map(to_list)


def on_details():
    st.session_state.open_pid = view.iloc[st.session_state.details_click.row]["pid"]


# ===== EDITOR =====
edited = st.data_editor(view,
                        key="memo_editor",
                        hide_index=True,
                        num_rows="fixed",
                        width="stretch",
                        disabled=["details", "pid", "EEA", "start_date", "pid_title"],
                        column_config={
        "details": st.column_config.ButtonColumn("", 
                                                 type="tertiary", 
                                                 on_click=on_details, 
                                                 key="details_click"),
        "pid": st.column_config.TextColumn("ID"),
        "EEA": st.column_config.TextColumn("EEA", width="small"),
        "start_date": st.column_config.DateColumn("Start Date", format="DD MMM YYYY"),
        "pid_title": st.column_config.TextColumn("Title", width="large",max_chars=40),
        "priority": st.column_config.SelectboxColumn("Priority?", 
                                                    options=PRIORITY_OPTIONS,
                                                    ),
        "in_charge": st.column_config.MultiselectColumn("In charge",
                                                        options=people,
                                                        color=color_list(people),
                                                        width="medium",),
        "notes": st.column_config.TextColumn("Notes", width="large", max_chars=1000),

    },
)
st.caption(f"Showing {len(view)} of {len(proposals)} proposals")


# ===== AUTOSAVE =====
edit_cols = ["in_charge", "notes", "priority"]


def norm(d: pd.DataFrame) -> pd.DataFrame:
    d = d[edit_cols].copy()
    d["in_charge"] = d["in_charge"].map(to_str)
    return d.fillna("").astype(str)


changed = (norm(view) != norm(edited)).any(axis=1)
if changed.any():
    rows = [
        (edited.at[i, "pid"],
         to_str(edited.at[i, "in_charge"]) or None,
         edited.at[i, "notes"] or None,
         edited.at[i, "priority"] or None)
        for i in edited.index[changed]
    ]
    save_rows(rows)
    st.toast(f"Saved {len(rows)} change(s)", icon=":material/check_circle:")


# ===== OPEN DETAILS =====
if pid := st.session_state.pop("open_pid", None):
    render_panel(pid)