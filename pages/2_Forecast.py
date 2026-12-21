import streamlit as st, pandas as pd
from forecast import *
st.title('4-week night demand forecast')
f=st.cache_data(load)()
y=daily(f)
mape,naive,band=backtest(y)
city=st.selectbox('City',['All',*y.columns])
waiver=st.toggle('Free-delivery waiver continues',True)
days=pd.date_range(y.index.max()+pd.Timedelta(days=1),periods=28)
src=y if waiver else daily(f[f.grp=='control'])*42000/20902
p=predict(src,days)
pick=lambda d:d.sum(axis=1) if city=='All' else d[city]
st.line_chart(pd.DataFrame({'actual':pick(y),'forecast':pick(p)}))
st.write(f'Backtest on the last 14 days: error {mape:.1f}% vs {naive:.1f}% for repeating last week. All-city 90% error band: ±{band:.0f} orders a day.')
st.caption('Only 8 weeks of history: no holiday or New Year effects.')
