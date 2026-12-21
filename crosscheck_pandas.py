import pandas as pd, numpy as np, json
o=pd.read_csv('orders.csv'); raw=len(o)
utc=o.created_at.str.endswith('Z'); print('Q11 utc raw rows',utc.sum())
ts=pd.to_datetime(o.created_at.str.replace('T',' ').str.rstrip('Z'))
o['ist']=ts+pd.to_timedelta(np.where(utc,330,0),unit='m')
o['city']=o.city.str.strip().str.lower().replace({'bombay':'mumbai','bangalore':'bengaluru','blr':'bengaluru','gurgaon':'gurugram','hyd':'hyderabad'}).str.title()
print(o.city.value_counts())
n=o[~o.is_test]; print('test rows',o.is_test.sum(),'test cust in non-test',(n.customer_id=='C_TEST_QA').sum())
k=['order_id','status']
c=n.drop_duplicates(k)
print('Q10 dups (after test removal)',len(n)-len(c),'| all rows',o.duplicated(k).sum())
for col in ['customer_id','store_id','gmv','discount','delivery_fee','ist','city','delivered_minutes']:
    g=n.groupby(k)[col].nunique(dropna=False); print('conflict',col,(g>1).sum())
d=c[c.status=='DELIVERED'].copy(); r=c[c.status=='REFUNDED'].copy()
r['oid']=r.order_id.str.replace('-R$','',regex=True)
print('unlinked refunds',(~r.oid.isin(d.order_id)).sum(),'refund rows',len(r))
d['ref']=d.order_id.map((-r.groupby('oid').gmv.sum())).fillna(0)
print('refund>gmv',(d.ref>d.gmv+.01).sum(),'null delivery mins',d.delivered_minutes.isna().sum(),'range',d.ist.min(),d.ist.max(),'gmv min',d.gmv.min())
print('Q1',len(d))
s=d[d.ist>='2026-09-28'].copy(); s['seg']=np.where(s.ist.dt.hour<4,'night','day')
s['net']=s.gmv-s.ref; print('Q2',s.groupby('city').net.sum().sort_values(ascending=False).round(2))
print('Q3',(s.seg=='night').mean()*100, s.seg.value_counts())
g=s.groupby('seg'); print('Q4',g.gmv.mean()); s['ot']=s.delivered_minutes<=s.promised_minutes; print('Q5',s.groupby('seg').ot.mean()*100)
st=pd.read_csv('stores.csv'); rc=pd.read_csv('cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
s['rev']=.22*(s.gmv-s.discount)+s.delivery_fee; s['rider']=s.ist.dt.hour.map(rc)
s['cm0']=s.rev-s.rider-7
nights=(s.ist.max().normalize()-pd.Timestamp('2026-09-28')).days+1
ne=set(st[st.night_enabled].store_id); print('nights',nights,'stores',len(ne),'night orders in non-enabled',(~s[s.seg=='night'].store_id.isin(ne)).sum())
fixed=2300*nights*len(ne)
for seg,x in s.groupby('seg'):
    f=fixed if seg=='night' else 0; t=x.cm0.sum()-f
    print('Q6',seg,len(x),'rev',x.rev.mean(),'rider',x.rider.mean(),'store',f/len(x),'CM/order',t/len(x),'total',t,'if refunds hit margin',(t-.22*x.ref.sum())/len(x))
ns=s[s.seg=='night']; cs=st[st.night_enabled].groupby('city').size()*2300*nights
m=(ns.groupby('city').cm0.sum()-cs)/ns.groupby('city').size(); print('Q7',m.sort_values(),ns.groupby('city').size())
rep=ns.groupby('customer_id').size(); print('Q8',(rep>=2).mean()*100,len(rep))
print('Q9',g.ref.sum()/g.gmv.sum()*100)
x=pd.read_csv('experiment_assignment.csv'); x['nights']=x.customer_id.map(rep).fillna(0)
e=x.groupby('experiment_group').nights.agg(['size','sum','mean','var']); print('Q12',e)
a,b=e.loc['free_delivery'],e.loc['control']; diff=a['mean']-b['mean']; se=(a['var']/a['size']+b['var']/b['size'])**.5
print('lift',diff/b['mean']*100,'ci',(diff-1.96*se)/b['mean']*100,(diff+1.96*se)/b['mean']*100)
print('fees night by group',ns.assign(gr=ns.customer_id.map(x.set_index('customer_id').experiment_group)).groupby('gr').delivery_fee.mean())

print('--- ANGLE')
s=s.drop(columns=[]); s['gr']=s.customer_id.map(x.set_index('customer_id').experiment_group)
s['cm']=s.cm0-np.where(s.seg=='night',fixed/len(ns),0)
print(s.groupby(['seg','gr']).cm.agg(['size','mean']))
pre=d[d.ist<'2026-09-28']; pre_n=pre.groupby('customer_id').size(); print('pre night',(pre.ist.dt.hour<4).sum())
for name,v in [('pre_orders',pre_n),('post_day',s[s.seg=='day'].groupby('customer_id').size()),('post_all',s.groupby('customer_id').size()),('post_cm',s.groupby('customer_id').cm.sum())]:
    x[name]=x.customer_id.map(v).fillna(0); g2=x.groupby('experiment_group')[name].agg(['mean','var','size']); a,b=g2.loc['free_delivery'],g2.loc['control']; df=a['mean']-b['mean'];se=(a['var']/a['size']+b['var']/b['size'])**.5
    print(name,round(b['mean'],3),round(a['mean'],3),'diff',df.round(3),'ci',(df-1.96*se).round(3),(df+1.96*se).round(3))
w=s[s.seg=='night'].assign(w=(s.ist-pd.Timestamp('2026-09-28')).dt.days//7).groupby(['w','gr']).size().unstack(); w['lift']=(w.free_delivery/len(x[x.experiment_group=='free_delivery'])/(w.control/len(x[x.experiment_group=='control']))-1)*100; print(w)
