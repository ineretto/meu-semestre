# Troca as ações do atalho mais recente do simulador pelas de um atalho gerado aqui.
import plistlib, sqlite3, sys, time
db, wf, nome = sys.argv[1:4]
acoes = plistlib.load(open(wf, "rb"))["WFWorkflowActions"]
c = sqlite3.connect(db); c.row_factory = sqlite3.Row
linhas = c.execute("select * from ZSHORTCUT order by Z_PK desc").fetchall()
for r in linhas: print({k: r[k] for k in r.keys() if k in ("Z_PK", "ZNAME", "ZACTIONCOUNT", "ZACTIONS", "ZTOMBSTONED", "ZHIDDENFROMLIBRARYANDSYNC")})
r = linhas[0]
c.execute("update ZSHORTCUTACTIONS set ZDATA=? where Z_PK=?", (plistlib.dumps(acoes, fmt=plistlib.FMT_BINARY), r["ZACTIONS"]))
c.execute("update ZSHORTCUT set ZACTIONCOUNT=?, ZNAME=? where Z_PK=?", (len(acoes), nome, r["Z_PK"]))
c.commit(); c.execute("pragma wal_checkpoint(truncate)"); c.close(); print("injetado em", r["Z_PK"])
