Run the Streamlit app
=====================

From the repository root (web_mfa), use a Python 3.12 environment and run

    python -m pip install -r requirements.txt
    python -m streamlit run app/streamlit_app.py

If you are already in app, run python -m streamlit run streamlit_app.py.

Streamlit Community Cloud
=========================

Set the main file path to app/streamlit_app.py and select Python 3.12.
Community Cloud starts in the repository root. Keep app/assets and db
in the repository. The paths in app/utils/paths.py work from either folder.

The login page accepts any credentials. Restrict access to the deployment
if the data is private. Edits to db/memos.sqlite can be lost when Community
Cloud replaces local files. Use persistent storage for long-term memos.
