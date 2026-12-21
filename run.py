import duckdb, re
db=duckdb.connect(); db.execute(open('clean.sql').read())
out=['# Answer table']
for block in re.split(r'^-- ', open('questions.sql').read(), flags=re.M)[1:]:
    name,q=block.split('\n',1)
    out.append(f"## {name}\n```sql\n{q.strip()}\n```\n```\n{db.execute(q).df().to_string(index=False)}\n```")
open('answers.md','w').write('\n'.join(out))
