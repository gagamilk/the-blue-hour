import sys,json
from publish import connect,export
if len(sys.argv)!=2: sys.exit('Usage: py remove_demo.py YYYY-MM-DD')
with connect() as c:
    row=c.execute('SELECT body FROM editions WHERE id=?',(sys.argv[1],)).fetchone()
    if not row or json.loads(row[0]).get('mode')!='demo': sys.exit('No demo edition found; nothing removed.')
    c.execute('DELETE FROM editions WHERE id=?',(sys.argv[1],));c.commit();export(c)
    print('Demo removed. Refresh the website.')
