# Gera variações do atalho para comparar no simulador.
import plistlib, sys, uuid
def U(): return str(uuid.uuid4()).upper()
def ref(u, nome): return {"OutputUUID": u, "Type": "ActionOutput", "OutputName": nome}
def var(nome): return {"Type": "Variable", "VariableName": nome}
def anexo(r): return {"Value": r, "WFSerializationType": "WFTextTokenAttachment"}
def texto(*ps):
    s, a = "", {}
    for p in ps:
        if isinstance(p, str): s += p
        else: a["{%d, 1}" % len(s)] = p; s += "\ufffc"
    return {"Value": {"string": s, "attachmentsByRange": a}, "WFSerializationType": "WFTextTokenString"}
def acao(t, **k): return {"WFWorkflowActionIdentifier": "is.workflow.actions." + t, "WFWorkflowActionParameters": k}
def buscar(u, n): return acao("filter.photos", UUID=u, WFContentItemSortProperty="File Size", WFContentItemSortOrder="Biggest First",
    WFContentItemLimitEnabled=True, WFContentItemLimitNumber=float(n),
    WFContentItemFilter={"Value": {"WFActionParameterFilterPrefix": 1, "WFContentPredicateBoundedDate": False, "WFActionParameterFilterTemplates": [
        {"Property": "Media Type", "Operator": 4, "Removable": True, "Bounded": True, "Values": {"Enumeration": {"Value": "Image", "WFSerializationType": "WFStringSubstitutableState"}}}]},
        "WFSerializationType": "WFContentPredicateTableTemplate"})
def detalhe(u, prop, r): return acao("properties.images", UUID=u, WFContentItemPropertyName=prop, WFInput=anexo(r))
def repetir(lista, corpo):
    g, fim = U(), U()
    return [acao("repeat.each", GroupingIdentifier=g, WFControlFlowMode=0, WFInput=anexo(lista))] + corpo + \
           [acao("repeat.each", GroupingIdentifier=g, WFControlFlowMode=2, UUID=fim)], ref(fim, "Repeat Results")
def escolher(u, r): return acao("choosefromlist", UUID=u, WFInput=anexo(r), WFChooseFromListActionSelectMultiple=True, WFChooseFromListActionPrompt="Marque as fotos que quer apagar")

def v0(n=30):
    f, c = U(), U()
    return [buscar(f, n), escolher(c, ref(f, "Photos")), acao("deletephotos", photos=anexo(ref(c, "Chosen Item")))]
def v1(n=30):
    f, s, d, d2, m, c = [U() for _ in range(6)]
    item = var("Repeat Item")
    laco, res = repetir(ref(f, "Photos"), [detalhe(s, "File Size", item), detalhe(d, "Date Taken", item),
        acao("format.date", UUID=d2, WFDate=texto(ref(d, "Date Taken")), WFDateFormatStyle="Medium", WFTimeFormatStyle="None"),
        acao("setitemname", UUID=m, WFInput=anexo(item), WFName=texto(ref(s, "File Size"), " · ", ref(d2, "Formatted Date")), WFDontIncludeFileExtension=True)])
    return [buscar(f, n)] + laco + [escolher(c, res), acao("deletephotos", photos=anexo(ref(c, "Chosen Item")))]
def diag(n=14):
    f, s, k, x, m = [U() for _ in range(5)]
    item = var("Repeat Item")
    laco, res = repetir(ref(f, "Photos"), [detalhe(s, "File Size", item), detalhe(k, "Name", item), acao("gettext", UUID=x, WFTextActionText=texto(ref(k, "Name"), " | ", ref(s, "File Size")))])
    return [buscar(f, n)] + laco + [acao("text.combine", UUID=m, text=anexo(res), WFTextSeparator="New Lines"), acao("setclipboard", WFInput=anexo(ref(m, "Combined Text")))]

def embrulhar(acoes): return {"WFWorkflowClientVersion": "2605.0.5", "WFWorkflowMinimumClientVersion": 900, "WFWorkflowMinimumClientVersionString": "900",
    "WFWorkflowIcon": {"WFWorkflowIconStartColor": 463140863, "WFWorkflowIconGlyphNumber": 59511}, "WFWorkflowImportQuestions": [], "WFWorkflowTypes": [],
    "WFWorkflowInputContentItemClasses": ["WFStringContentItem"], "WFWorkflowOutputContentItemClasses": [], "WFWorkflowHasOutputFallback": False,
    "WFWorkflowHasShortcutInputVariables": False, "WFWorkflowActions": acoes}
TODOS = {"Diag": diag, "V0": v0, "V1": v1}
if __name__ == "__main__":
    for nome, f in TODOS.items():
        with open(f"{sys.argv[1]}/{nome}.plist", "wb") as h: plistlib.dump(embrulhar(f()), h)
        print(nome, len(f()), "ações")
