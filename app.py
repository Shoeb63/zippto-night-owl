import duckdb, pandas as pd, streamlit as st
from hero import hero
import plotly.express as px
st.set_page_config(page_title='Zippto Night Owl', layout='wide')

@st.cache_data
def load():
    db=duckdb.connect(); db.execute(open('clean.sql').read())
    return db.execute('SELECT * FROM fact').df()

df=load()
hero()
st.error('Decision: night delivery loses ₹21.52 per order. End free delivery and cut night stores in Gurugram and Hyderabad.')
s=st.sidebar
city=s.multiselect('City', sorted(df.city.unique()))
band=s.multiselect('Hour band (IST)', ['00-04','04-08','08-12','12-16','16-20','20-24'])
grp=s.multiselect('Experiment group', ['free_delivery','control'])
w=s.slider('Week (launch = 9)', 1, 16, (9,16))
s.header('What-if (night)')
fee=s.slider('Extra fee per night order (₹)', 0, 60, 0)
rider=s.slider('Night rider cost change (%)', -30, 30, 0)
vol=s.slider('Night order volume change (%)', -50, 50, 0)

df=df.assign(band=df.hr.map(lambda h:f'{h//4*4:02d}-{h//4*4+4:02d}'))
f=df[df.week.between(*w)]
for col,sel in [('city',city),('band',band),('grp',grp)]:
    if sel: f=f[f[col].isin(sel)]
if f.empty:
    st.warning('No orders for these filters.'); st.stop()
night=f.seg=='night'
f=f.assign(cm=f.net_rev+night*fee-f.rider_cost*(1+night*rider/100)-f.packaging-f.store_cost/(1+vol/100),
           on_time=f.delivered_minutes<=f.promised_minutes)

def kpis(x):
    return dict(orders=len(x), gmv=x.gmv.sum(), aov=x.gmv.mean(), cm_per_order=x.cm.mean(),
                repeat_pct=100*(x.customer_id.value_counts()>=2).mean(), on_time_pct=100*x.on_time.mean())

k=kpis(f)
labels=['Orders','GMV (₹)','AOV (₹)','Margin/order (₹)','Repeat %','On-time %']
for c,l,v in zip(st.columns(6),labels,k.values()): c.metric(l,f'{v:,.0f}' if l in labels[:2] else f'{v:,.1f}')
st.caption('What-if assumes demand does not react to the fee; use the volume slider for that. Store cost is spread per city.')

st.subheader('Weekly margin per order')
st.plotly_chart(px.line(f.groupby(['week','seg'], as_index=False).cm.mean(), x='week', y='cm', color='seg', markers=True))

st.subheader('Drill-down')
dim=st.selectbox('Group by', ['city','band','grp','week','store_id'])
st.dataframe(pd.DataFrame({n:kpis(x) for n,x in f.groupby(dim)}).T.round(1))
pick=st.selectbox('See orders for', sorted(f[dim].dropna().unique()))
st.dataframe(f[f[dim]==pick][['order_id','ist','city','store_id','gmv','delivery_fee','cm']].head(500))
st.download_button('Download filtered data (CSV)', f.to_csv(index=False), 'zippto_filtered.csv')
