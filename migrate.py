"""Copy a SQLite backup into an empty, initialized PostgreSQL database."""
import os, sqlite3, sys
import psycopg
from psycopg import sql
TABLES=('courses','students','enrollments','events','attempts','exceptions','passed','rubrics','review_jobs')
def migrate(path,url):
    with sqlite3.connect('file:'+os.path.abspath(path)+'?mode=ro',uri=True) as src, psycopg.connect(url) as dst:
        src.row_factory=sqlite3.Row
        for t in TABLES:
            dst.execute(sql.SQL('LOCK TABLE {} IN ACCESS EXCLUSIVE MODE').format(sql.Identifier(t)))
        # Allow only the default seed rows created by app initialization.
        for t in TABLES:
            if t in ('courses','events'): continue
            if dst.execute(sql.SQL('SELECT count(*) FROM {}').format(sql.Identifier(t))).fetchone()[0]: raise ValueError('Destination contains data: '+t)
        if dst.execute("SELECT count(*) FROM courses WHERE NOT (name='Matematika 1' AND year IN ('2025/26','2026/27'))").fetchone()[0] or dst.execute("SELECT count(*) FROM events WHERE NOT (is_test=1 AND session='Prvi test kolokvijum' AND held_on='2026-11-24')").fetchone()[0]: raise ValueError('Destination contains non-default data')
        dst.execute('DELETE FROM events'); dst.execute('DELETE FROM courses')
        for t in TABLES:
            records=src.execute('SELECT * FROM '+t).fetchall()
            for r in records:
                cols=list(r.keys()); q=sql.SQL('INSERT INTO {} ({}) VALUES ({})').format(sql.Identifier(t),sql.SQL(',').join(map(sql.Identifier,cols)),sql.SQL(',').join(sql.Placeholder()*len(cols)))
                dst.execute(q,tuple(r))
            if 'id' in [x[1] for x in src.execute('PRAGMA table_info('+t+')')]:
                dst.execute(sql.SQL("SELECT setval(pg_get_serial_sequence(%s,'id'), COALESCE(MAX(id),1), MAX(id) IS NOT NULL) FROM {}").format(sql.Identifier(t)),(t,))
            print(t,len(records))
if __name__=='__main__': migrate(sys.argv[1],os.environ['DATABASE_URL'])
