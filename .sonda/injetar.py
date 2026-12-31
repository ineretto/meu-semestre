# Coloca atalhos no banco do app Atalhos do simulador, clonando uma linha que já existe (dispensa assinatura, só serve para teste).
import glob, os, plistlib, re, sqlite3, sys, uuid
db, pasta = sys.argv[1:3]
c = sqlite3.connect(db, timeout=30); c.row_factory = sqlite3.Row
c.execute("pragma trusted_schema=on")
# Os gatilhos do Core Data chamam funções que só existem dentro do iOS; aqui elas não precisam fazer nada.
gatilhos = [(r["name"], r["sql"]) for r in c.execute("select name, sql from sqlite_master where type='trigger'")]
funcoes = {f for _, s in gatilhos for f in re.findall(r"\b(NSCoreData\w+)\s*\(", s or "")}
for f in funcoes: c.create_function(f, -1, lambda *a: None)
print("gatilhos:", len(gatilhos), "| funções internas:", sorted(funcoes))
modelo = c.execute("select * from ZSHORTCUT where ZACTIONS is not null order by Z_PK desc").fetchone()
print("linhas:", [(r["Z_PK"], r["ZNAME"], r["ZACTIONCOUNT"]) for r in c.execute("select * from ZSHORTCUT")])
print("modelo:", {k: modelo[k] for k in modelo.keys() if modelo[k] is not None and not isinstance(modelo[k], bytes)})
ma = c.execute("select * from ZSHORTCUTACTIONS where Z_PK=?", (modelo["ZACTIONS"],)).fetchone()
def inserir(t, d): c.execute(f"insert into {t} ({','.join(d)}) values ({','.join('?'*len(d))})", list(d.values()))
def tudo():
    for p in sorted(glob.glob(pasta + "/*.plist")):
        nome = os.path.basename(p)[:-6]; acoes = plistlib.load(open(p, "rb"))["WFWorkflowActions"]
        pk = c.execute("select max(Z_PK)+1 from ZSHORTCUT").fetchone()[0]; pa = c.execute("select max(Z_PK)+1 from ZSHORTCUTACTIONS").fetchone()[0]
        a = dict(ma); a.update(Z_PK=pa, ZDATA=plistlib.dumps(acoes, fmt=plistlib.FMT_BINARY))
        if "ZSHORTCUT" in a: a["ZSHORTCUT"] = pk
        s = dict(modelo); s.update(Z_PK=pk, ZACTIONS=pa, ZNAME=nome, ZACTIONCOUNT=len(acoes))
        if "ZWORKFLOWID" in s: s["ZWORKFLOWID"] = str(uuid.uuid4()).upper()
        inserir("ZSHORTCUTACTIONS", a); inserir("ZSHORTCUT", s)
        for t, m in ((s["Z_ENT"], pk), (a["Z_ENT"], pa)): c.execute("update Z_PRIMARYKEY set Z_MAX=max(Z_MAX,?) where Z_ENT=?", (m, t))
        print("injetado", nome, pk, pa)
try: tudo()
except sqlite3.Error as e:
    print("com gatilhos falhou:", e, "-> repetindo sem gatilhos"); c.rollback()
    for n, _ in gatilhos: c.execute(f'drop trigger "{n}"')
    tudo()
    for _, s in gatilhos: c.execute(s)
c.commit(); c.execute("pragma wal_checkpoint(truncate)")
print("agora:", [(r["Z_PK"], r["ZNAME"], r["ZACTIONCOUNT"]) for r in c.execute("select * from ZSHORTCUT")])
