import streamlit as st, pandas as pd, plotly.express as px
from data import load

st.title('Free delivery vs control')
f, x, _ = load()
p = f[f.post].assign(cm=lambda d: d.net_rev - d.rider_cost - d.packaging - d.store_cost)
night = p[p.seg == 'night']

def effect(values):
    v = x.customer_id.map(values).fillna(0)
    a, b = v[x.experiment_group == 'free_delivery'], v[x.experiment_group == 'control']
    half = 1.96 * (a.var()/len(a) + b.var()/len(b))**.5
    return 100*(a.mean() - b.mean())/b.mean(), 100*half/b.mean()

metrics = {'Night orders': night.groupby('customer_id').size(),
           'Day orders': p[p.seg == 'day'].groupby('customer_id').size(),
           'All orders': p.groupby('customer_id').size(),
           'Margin per user': p.groupby('customer_id').cm.sum()}
r = pd.DataFrame([(k, *effect(v)) for k, v in metrics.items()], columns=['metric', 'lift %', 'ci'])
st.plotly_chart(px.scatter(r, x='lift %', y='metric', error_x='ci').add_vline(x=0, line_dash='dash'))

w = []
for i in range(8):
    start = pd.Timestamp('2026-09-28') + pd.Timedelta(weeks=i)
    part = night[(night.ist >= start) & (night.ist < start + pd.Timedelta(weeks=1))]
    w.append((i + 1, *effect(part.groupby('customer_id').size())))
w = pd.DataFrame(w, columns=['week', 'lift %', 'ci'])
st.subheader('Novelty effect: night order lift by week')
st.plotly_chart(px.line(w, x='week', y='lift %', error_y='ci', markers=True))
st.caption('Bars are 95% confidence intervals. A bar crossing zero means no clear effect.')
