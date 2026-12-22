# Zippto Night Owl: is late-night delivery making or losing money?

**Live dashboard:** https://zippto-night-owl-xff9lir8cznfzzjyvawz4i.streamlit.app/ · **Report and CFO memo:** [report.pdf](report.pdf)

## Findings
- Night margin is -₹21.52 per order, against +₹97.17 by day.
- Free delivery raised night orders 14.9% but cut margin per user by ₹14.19.
- The weekly order lift faded from 36.6% to about 0% in 8 weeks.

## Run it
    pip install -r requirements.txt
    python run.py
    streamlit run app.py

SQL: `clean.sql`, `questions.sql`. Stack: DuckDB, pandas, Streamlit, Plotly.
