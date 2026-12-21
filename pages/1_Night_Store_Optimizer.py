import streamlit as st, pandas as pd
from forecast import load
st.title('Night Store Optimizer')
f=st.cache_data(load)()
ctrl=f[f.grp=='control']
# control group scaled to all 42,000 users = expected demand without the waiver
demand_ratio=(len(ctrl)/20902*42000)/len(f)
fee=st.slider('Delivery fee per night order (₹)',0,60,25)
keep=st.slider('Demand lost per store closed (%)',0,25,8)
floor=st.slider('Minimum night stores per city (delivery radius)',1,4,2)
extra=st.slider('Extra rider cost per order, per store closed (₹)',0,20,5)
resp=st.slider('Orders lost per ₹10 fee above ₹25 (%)',0,20,5)
base=(ctrl.net_rev-ctrl.delivery_fee-ctrl.rider_cost-ctrl.packaging).mean()
rows=[]
for city,x in f.groupby('city'):
    q=len(x)/56*demand_ratio*max(0,1-resp/100*max(0,fee-25)/10)
    res={}
    for n in [0,*range(floor,5)]:
        closed=4-n
        orders=0 if n==0 else q*max(0,1-keep*closed/100)
        res[n]=orders*(base+fee-extra*closed)-2300*n
    best=max(res,key=res.get)
    rows.append(dict(city=city,best_stores=best,profit_per_night=round(res[best]),with_4_stores=round(res[4])))
r=pd.DataFrame(rows).set_index('city')
st.metric('8-week night profit, best plan (₹)',f'{r.profit_per_night.sum()*56:,.0f}')
st.metric('8-week night profit, keep all stores (₹)',f'{r.with_4_stores.sum()*56:,.0f}')
st.dataframe(r)
st.caption('Scenario model, not a proven result. Demand kept, rider cost and fee response are assumptions you set; the data cannot measure them.')
