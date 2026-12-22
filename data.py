import duckdb, streamlit as st

@st.cache_data
def load():
    db = duckdb.connect()
    db.execute(open('clean.sql').read())
    return tuple(db.execute(f'SELECT * FROM {t}').df() for t in ('fact', 'exp', 'stores'))
