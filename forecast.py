import duckdb, pandas as pd, numpy as np
def load():
    db=duckdb.connect(); db.execute(open('clean.sql').read())
    return db.execute("select * from fact where post and seg='night'").df()
def daily(f): return f.groupby([f.ist.dt.normalize(),'city']).size().unstack(fill_value=0)
def predict(train, days):
    # recent 14-day level x weekday factor learned from all training days
    dow=train.groupby(train.index.dayofweek).mean()/train.mean()
    level=train.tail(14).mean()
    return pd.DataFrame([level*dow.loc[d.dayofweek] for d in days],index=days)
def backtest(y):
    tr,te=y.iloc[:-14],y.iloc[-14:]
    p=predict(tr,te.index); naive=pd.concat([tr.tail(7)]*2).set_axis(te.index)
    err=lambda q:100*(q-te).abs().sum().sum()/te.sum().sum()
    return err(p),err(naive),(te.sum(axis=1)-p.sum(axis=1)).abs().quantile(.9)
