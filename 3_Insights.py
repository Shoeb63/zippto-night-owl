import streamlit as st, plotly.express as px, plotly.graph_objects as go
from data import load

st.title('Where the money goes')
f, _, stores = load()
p = f[f.post].assign(cm=lambda d: d.net_rev - d.rider_cost - d.packaging - d.store_cost)
n = p[p.seg == 'night']

st.subheader('One night order, from commission to margin (₹)')
steps = {'22% of GMV': .22*n.gmv.mean(), 'Discount': -.22*n.discount.mean(), 'Delivery fee': n.delivery_fee.mean(),
         'Rider': -n.rider_cost.mean(), 'Packaging': -7, 'Night store': -n.store_cost.mean()}
st.plotly_chart(go.Figure(go.Waterfall(x=[*steps, 'Margin'], y=[*steps.values(), 0],
                measure=['relative']*len(steps) + ['total'])))

st.subheader('Margin per order: city x hour')
h = p.pivot_table(index='city', columns='hr', values='cm')
st.plotly_chart(px.imshow(h, color_continuous_scale='RdYlGn', color_continuous_midpoint=0, aspect='auto'))

st.subheader('Night vs day by city')
g = p.groupby(['city', 'seg'], as_index=False).cm.mean()
st.plotly_chart(px.bar(g, x='city', y='cm', color='seg', barmode='group'))

st.subheader('Night orders per store-night vs break-even')
ids = stores[stores.night_enabled].store_id
per = (n.groupby('store_id').size().reindex(ids, fill_value=0) / 56).sort_values()
need = 2300 / (n.net_rev - n.rider_cost - n.packaging).mean()
fig = px.bar(x=per.index.astype(str), y=per.values, labels={'x': 'store', 'y': 'orders per night'})
fig.add_hline(y=need, line_dash='dash', annotation_text=f'break-even {need:.0f}')
st.plotly_chart(fig)
st.caption(f'{(per < need).sum()} of {len(per)} night stores are below break-even (average rider cost and fee).')

st.subheader('Night customers')
c = n.assign(v=n.net_rev - n.rider_cost - n.packaging).groupby('customer_id').agg(orders=('v', 'size'), v=('v', 'mean'))
c['segment'] = c.orders.map(lambda k: '1 order' if k == 1 else '2-3 orders' if k <= 3 else '4+ orders')
st.dataframe(c.groupby('segment').agg(customers=('v', 'size'), margin_before_store_cost=('v', 'mean')).round(1))
