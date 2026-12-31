# trocar.py <banco> <nome> <plist>: põe o conteúdo do atalho de teste dentro do atalho modelo que o próprio app criou.
import plistlib, re, sqlite3, sys
db, nome, p = sys.argv[1:4]
c = sqlite3.connect(db, timeout=30); c.execute("pragma trusted_schema=on")
gatilhos = [r[0] or "" for r in c.execute("select sql from sqlite_master where type='trigger'")]
# Os gatilhos do Core Data chamam funções que só existem dentro do iOS; aqui elas não precisam fazer nada.
for f in {f for s in gatilhos for f in re.findall(r"\b(NSCoreData\w+)\s*\(", s)}: c.create_function(f, -1, lambda *a: None)
if "--tabelas" in sys.argv:
    for (t,) in c.execute("select name from sqlite_master where type='table' and name like 'Z%' order by 1").fetchall():
        cols = [r[1] for r in c.execute(f"pragma table_info({t})")]; n = c.execute(f"select count(*) from {t}").fetchone()[0]
        print("TABELA", t, n, "" if len(cols) > 14 else cols, c.execute(f"select * from {t} limit 3").fetchall() if t.startswith("Z_") and n and len(cols) < 8 else "")
acoes = plistlib.load(open(p, "rb"))["WFWorkflowActions"]
pk, pa, antigo = c.execute("select Z_PK, ZACTIONS, ZNAME from ZSHORTCUT where ZACTIONS is not null order by Z_PK limit 1").fetchone()
print("antes:", antigo, c.execute("select length(ZDATA), hex(substr(ZDATA,1,16)) from ZSHORTCUTACTIONS where Z_PK=?", (pa,)).fetchone())
c.execute("update ZSHORTCUTACTIONS set ZDATA=?, Z_OPT=Z_OPT+1 where Z_PK=?", (plistlib.dumps(acoes, fmt=plistlib.FMT_BINARY), pa))
c.execute("update ZSHORTCUT set ZNAME=?, ZACTIONCOUNT=?, Z_OPT=Z_OPT+1 where Z_PK=?", (nome, len(acoes), pk))
c.commit(); print("wal:", c.execute("pragma wal_checkpoint(truncate)").fetchone())
print("agora:", c.execute("select Z_PK, ZNAME, ZACTIONCOUNT from ZSHORTCUT").fetchall())
