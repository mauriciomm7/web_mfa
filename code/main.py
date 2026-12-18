# ruff: noqa: E402
""" 
This script 
"""

import duckdb
import pandas as pd
from pathlib import Path

# CONSTANTS
COD_DATA = Path("cod_db/data")
COD_DB_PATH = "cod_db/db/cod.duckdb"
MFA_DB_PATH = "web_mfa/db/mfa_db.duckdb"

# 1. CREATE MFA DB if it does not yet exist.
con = duckdb.connect(MFA_DB_PATH)  # CREATED if missing
con.close()

# 2. CREATE {PROD} TABLE in MFA DB
# MAKE {PROD} USING Downstream DB
def create_prods_tbl() -> pd.DataFrame :
    """CREATE {PRODS} TABLE """
    PRODS_DF = """
    WITH
    latest_events AS (
        SELECT pid, event_date, event_type
        FROM ep_events
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY pid ORDER BY event_date DESC, event_id DESC
        ) = 1
    ),
    ep_atts AS (
        SELECT p.pid, p.process_type,
               e.event_date AS status_date,
               s.status_name, s.status_int, s.status_pct
        FROM ep_processes p
        LEFT JOIN latest_events e ON e.pid = p.pid
        LEFT JOIN ep_pid_status_lkp s ON s.event_type = e.event_type
    ),
    proc_ep AS (
        SELECT pr.pid, pr.ep_pid, pr.dir_name, pr.start_date, pr.pid_title,
               a.* EXCLUDE (pid)
        FROM procedures pr
        LEFT JOIN ep_atts a ON a.pid = pr.ep_pid
    )
    SELECT pe.*, mm.* EXCLUDE (procedure_number)
    FROM proc_ep pe
    LEFT JOIN main_metadata mm ON mm.procedure_number = pe.pid
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY pe.pid
        ORDER BY TRY_CAST(mm.doc_date AS DATE) ASC NULLS LAST
    ) = 1
    ORDER BY pe.pid DESC
    """
    with duckdb.connect(str(COD_DB_PATH)) as cnx:
        prods_df = cnx.execute(PRODS_DF).df()
    # DROP NaNS Any Column
    prods_df = prods_df.dropna().reset_index(drop=True)
    return prods_df

# 2.2 CREATE OR REPLACE {PROD}
with duckdb.connect(str(MFA_DB_PATH)) as cnx:
    prods_df = create_prods_tbl()
    cnx.execute("CREATE OR REPLACE TABLE prods AS SELECT * FROM prods_df")
    
    
# 3. CREATE {PROD_FILES} TABLE in MFA DB
def mk_prod_files_tbl() -> pd.DataFrame:
    """Using COD DB """
    def get_actor(url):
        if not isinstance(url, str):
            return None
        u = url.lower()
        if "consil" in u:
            return "EUCO"
        if "europarl" in u:
            return "EP"
        return "EC"

    with duckdb.connect(str(COD_DB_PATH), read_only=True) as cnx:
        fr = cnx.execute("""
            SELECT fr.*, mm.procedure_number AS pid
            FROM files_registry AS fr
            LEFT JOIN main_metadata AS mm ON fr.uid = mm.uid 
            """).df()
        ep = cnx.execute("""
            SELECT pid, file_date AS doc_date, query_url AS url
            FROM ep_files_registry""").df()

    # EP files
    ep["pid"] = (ep["pid"]
                 .str.replace("(", "/", regex=False)
                 .str.replace(")", "", regex=False))
    ep["actor"] = "EP"

    # EUCO / EC files
    fr["url"] = fr["url"].str.replace("ALL", "TXT", regex=False)
    fr["actor"] = fr["url"].apply(get_actor)

    cols = ["pid", "actor", "url"]
    return (pd.concat([ep[cols], fr[cols]], ignore_index=True)
              .sort_values(["pid", "actor"])
              .reset_index(drop=True))

# 3.1 CREATE OR REPLACE {PROD}
with duckdb.connect(str(MFA_DB_PATH)) as cnx:
    prod_files_df = mk_prod_files_tbl()
    cnx.execute("CREATE OR REPLACE TABLE prod_files AS SELECT * FROM prod_files_df")
    

# 4. CREATE {PROD_AI} TABLE in MFA DB
from pathlib import Path 
from tqdm import tqdm
from eulexverse.eulexscrape.parse.html import html_path_to_text
from xtrllm import DataFrameLLMXtractor, load_tasks
load_tasks(r"C:\gitprojects\pkgs\xtrllm\src\xtrllm\tasks\mfa26pil")
tqdm.pandas(desc="Reading HTML")

COD_DATA = Path("cod_db/data")
MFA_DB_PATH = "web_mfa/db/mfa_db.duckdb"


def universe_dispatcher(universe: str='all'):
    """Dispatch Query AND Return DataFrame\n
       Universe: `new` (default) selects prods entries NOT IN pod_ia. \n
                 `all` Selects all entries from TABLE prod
    """
    queries = {
        "all": "SELECT pid, uid FROM prods",
        "new": """
            SELECT p.pid, p.uid
            FROM prods p
            ANTI JOIN prod_ai a ON a.uid = p.uid
        """,
    }
    if universe not in queries:
        raise ValueError(f"universe must be one of {list(queries)}.")

    with duckdb.connect(str(MFA_DB_PATH), read_only=True) as cnx:
        return cnx.execute(queries[universe]).df()

def get_html_paths_df(df):
    """GET all HTMLS"""
    # 2. SELECT  "pid","uid"
    df = prods_df[["pid", "uid"]].copy()
    df["text_path"] = df["uid"].astype(str).map(lambda uid: (COD_DATA / uid / "main" / "TEXT.html").resolve()) # type: ignore
    # 3. CREATE boolean flag exists
    df["exists"] = df["text_path"].map(Path.exists)
    df = df[df["exists"]].drop(columns="exists").sort_values(["pid", "uid"]).reset_index(drop=True)
    return df

def action_dispatcher(df, action: str = "insert"):
    """Write df into DB TABLE {prod_ai}
        Modes: `insert` deduplicates using primary key (PK); 
           `upsert` updates existing and inserts new;
           `overwrite`: deletes table and creates new;
    """
    actions = {
        "insert": [ "CREATE TABLE IF NOT EXISTS prod_ai AS SELECT * FROM df_in LIMIT 0",
                   "INSERT INTO prod_ai BY NAME SELECT * FROM df_in",],
        "upsert": ["INSERT OR REPLACE INTO prod_ai BY NAME SELECT * FROM df_in"],
        "overwrite": [
            "DELETE FROM prod_ai",
            "INSERT INTO prod_ai BY NAME SELECT * FROM df_in",
        ],
    }
    if action not in actions:
        raise ValueError(f"action must be one of {list(actions)}.")

    with duckdb.connect(str(MFA_DB_PATH)) as cnx:
        cnx.register("df_in", df)
        cnx.begin()
        try:
            for stmt in actions[action]:
                cnx.execute(stmt)
            cnx.commit()
        except Exception:
            cnx.rollback()
            raise


# MAIN SCRIPT
def main():
    # 1. CREATE TARGET DF [pid, uid]
    prods_df = universe_dispatcher('new')
    # 2. CREATE DataFrame [pid, uid, text_path]
    prods_ai_paths_df = get_html_paths_df(prods_df)
    # 3. EXTRACT TEXT from Legal Text Proposals HTML [pid, uid, text_path, proposal_text]
    prods_ai_paths_df['proposal_text'] = prods_ai_paths_df['text_path'].progress_apply(html_path_to_text)
    # 4. CREATE AI Summaries using OpenAI
    ## 4.1 DEFINE LLM Xtractor 
    summarize = DataFrameLLMXtractor(task="mfa26pil/summary_mfa", 
                                     model="gpt-5.4-mini-2026-03-17",
                                     parameters={"proposal_text": "proposal_text"},
                                     result_col="result",)
    result_df = summarize.run(prods_ai_paths_df).dropna()
    ## 4.2 BUILD TABLE 
    rows = [{"uid": uid, **res.model_dump()}
            for uid, res in zip(result_df["uid"], result_df["result"]) ]
    prod_ai_df = pd.DataFrame(rows)
    # 5. ADD TO TABLE 
    action_dispatcher(prod_ai_df, action='insert')

if __name__ == "__main__": 
    main()
    