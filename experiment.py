import duckdb, numpy as np, pandas as pd
db=duckdb.connect(); db.execute(open('clean.sql').read())
f=db.execute('select * from fact').df(); x=db.execute('select * from exp').df()
f['cm']=f.net_rev-f.rider_cost-f.packaging-f.store_cost
pre,post=f[~f.post],f[f.post]; night=post[post.seg=='night']
def add(n,s): x[n]=x.customer_id.map(s).fillna(0)
add('pre_orders',pre.groupby('customer_id').size()); add('pre_gmv',pre.groupby('customer_id').gmv.sum())
add('night_conv',(night.groupby('customer_id').size()>0).astype(float))
add('night_orders',night.groupby('customer_id').size())
add('day_orders',post[post.seg=='day'].groupby('customer_id').size())
add('all_orders',post.groupby('customer_id').size()); add('margin',post.groupby('customer_id').cm.sum())
def test(data,col):
    a=data[data.experiment_group=='free_delivery'][col].dropna(); b=data[data.experiment_group=='control'][col].dropna()
    d=a.mean()-b.mean(); se=(a.var()/len(a)+b.var()/len(b))**.5
    from math import erfc
    return dict(metric=col,control=b.mean(),free=a.mean(),diff=d,lo=d-1.96*se,hi=d+1.96*se,p=erfc(abs(d/se)/2**.5))
rows=[test(x,c) for c in ['pre_orders','pre_gmv','night_conv','night_orders','day_orders','all_orders','margin']]
# order-level metrics, averaged per customer first (user is the randomisation unit)
u=night.groupby('customer_id').agg(night_aov=('gmv','mean'),night_cm_per_order=('cm','mean')).reset_index().merge(x[['customer_id','experiment_group']])
rows+=[test(u,'night_aov'),test(u,'night_cm_per_order')]
r=pd.DataFrame(rows).round(4); print(r.to_string(index=False))
n=x.experiment_group.value_counts(); chi=(n.iloc[0]-n.iloc[1])**2/n.sum()
from math import erfc
print('SRM',n.to_dict(),'p',erfc((chi/2)**.5))
c=db.execute("select customer_id,city from 'customers.csv'").df()
print(pd.crosstab(x.customer_id.map(c.set_index('customer_id').city),x.experiment_group,normalize='columns').round(3))
wk=[]
for w in range(9,17):
    add('w',night[night.week==w].groupby('customer_id').size()); t=test(x,'w')
    wk.append(dict(week=w-8,lift=100*t['diff']/t['control'],lo=100*t['lo']/t['control'],hi=100*t['hi']/t['control']))
print(pd.DataFrame(wk).round(1).to_string(index=False))
# robustness: margin without the allocated (fixed) store cost
post=post.assign(var=post.cm+post.store_cost); night=post[post.seg=='night']
add('margin_before_store',post.groupby('customer_id')['var'].sum())
print(test(x,'margin_before_store'))
g=night.assign(g=night.customer_id.map(x.set_index('customer_id').experiment_group))
print(g.groupby('g')['var'].mean())
