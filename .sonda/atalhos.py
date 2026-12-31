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

def todas(u): return acao("filter.photos", UUID=u, WFContentItemFilter={"Value": {"WFActionParameterFilterPrefix": 1, "WFContentPredicateBoundedDate": False, "WFActionParameterFilterTemplates": [
        {"Property": "Media Type", "Operator": 4, "Removable": True, "Bounded": True, "Values": {"Enumeration": {"Value": "Image", "WFSerializationType": "WFStringSubstitutableState"}}}]},
        "WFSerializationType": "WFContentPredicateTableTemplate"})
def pesadas(u, r, n): return acao("filter.files", UUID=u, WFContentItemInputParameter=anexo(r), WFContentItemSortProperty="File Size", WFContentItemSortOrder="Biggest First",
    WFContentItemLimitEnabled=True, WFContentItemLimitNumber=float(n))
def hora(u, h): return [acao("date", UUID=u, WFDateActionMode="Current Date"), acao("format.date", UUID=h, WFDate=texto(ref(u, "Date")), WFDateFormatStyle="Custom", WFDateFormat="HH:mm:ss.SSS")]

def v0(n=30):  # lista padrão, sem tamanho
    f, p, c = U(), U(), U()
    return [todas(f), pesadas(p, ref(f, "Photos"), n), escolher(c, ref(p, "Files")), acao("deletephotos", photos=anexo(ref(c, "Chosen Item")))]
def v1(n=30):  # troca o nome da foto pelo tamanho
    f, p, s, d, d2, m, c = [U() for _ in range(7)]
    item = var("Repeat Item")
    laco, res = repetir(ref(p, "Files"), [detalhe(s, "File Size", item), detalhe(d, "Date Taken", item),
        acao("format.date", UUID=d2, WFDate=texto(ref(d, "Date Taken")), WFDateFormatStyle="Medium", WFTimeFormatStyle="None"),
        acao("setitemname", UUID=m, WFInput=anexo(item), WFName=texto(ref(s, "File Size"), " · ", ref(d2, "Formatted Date")), WFDontIncludeFileExtension=True)])
    return [todas(f), pesadas(p, ref(f, "Photos"), n)] + laco + [escolher(c, res), acao("deletephotos", photos=anexo(ref(c, "Chosen Item")))]
def v3(n=30):  # nome trocado só para mostrar; apaga a foto original pela posição na lista
    f, p, s, d, d2, m, c, k, t, g = [U() for _ in range(10)]
    item = var("Repeat Item")
    laco, res = repetir(ref(p, "Files"), [detalhe(s, "File Size", item), detalhe(d, "Date Taken", item),
        acao("format.date", UUID=d2, WFDate=texto(ref(d, "Date Taken")), WFDateFormatStyle="Medium", WFTimeFormatStyle="None"),
        acao("setitemname", UUID=m, WFInput=anexo(item), WFName=texto(var("Repeat Index"), "ª · ", ref(s, "File Size"), " · ", ref(d2, "Formatted Date")), WFDontIncludeFileExtension=True)])
    volta, orig = repetir(ref(c, "Chosen Item"), [acao("getitemname", UUID=k, WFInput=anexo(item)),
        acao("text.match", UUID=t, WFMatchTextPattern="^[0-9]+", text=texto(ref(k, "Name"))),
        acao("getitemfromlist", UUID=g, WFInput=anexo(ref(p, "Files")), WFItemSpecifier="Item At Index", WFItemIndex=anexo(ref(t, "Matches")))])
    return [todas(f), pesadas(p, ref(f, "Photos"), n)] + laco + [escolher(c, res)] + volta + [acao("deletephotos", photos=anexo(orig))]
def diag(n=14):  # nome e tamanho na ordem encontrada + horários
    f, p, s, k, x, m, h1, t1, h2, t2, r = [U() for _ in range(11)]
    item = var("Repeat Item")
    laco, res = repetir(ref(p, "Files"), [detalhe(s, "File Size", item), detalhe(k, "Name", item), acao("gettext", UUID=x, WFTextActionText=texto(ref(k, "Name"), " | ", ref(s, "File Size")))])
    return hora(h1, t1) + [todas(f), pesadas(p, ref(f, "Photos"), n)] + hora(h2, t2) + laco + [acao("text.combine", UUID=m, text=anexo(res), WFTextSeparator="New Lines"),
        acao("gettext", UUID=r, WFTextActionText=texto("busca+ordenacao: ", ref(t1, "Formatted Date"), " -> ", ref(t2, "Formatted Date"), "\n", ref(m, "Combined Text"))),
        acao("setclipboard", WFInput=anexo(ref(r, "Text")))]

def comparar():  # quanto custa ler o tamanho por "arquivo" e por "imagem"
    f, p, a1, b1, a2, b2, a3, b3, s1, s2, r = [U() for _ in range(11)]
    item = var("Repeat Item")
    l1, r1 = repetir(ref(p, "Files"), [acao("properties.files", UUID=s1, WFContentItemPropertyName="File Size", WFInput=anexo(item))])
    l2, r2 = repetir(ref(p, "Files"), [detalhe(s2, "File Size", item)])
    return [todas(f), pesadas(p, ref(f, "Photos"), 10)] + hora(a1, b1) + l1 + hora(a2, b2) + l2 + hora(a3, b3) + [
        acao("gettext", UUID=r, WFTextActionText=texto("COMPARAR arquivos: ", ref(b1, "Formatted Date"), " -> ", ref(b2, "Formatted Date"), " | imagens -> ", ref(b3, "Formatted Date"),
             "\n", r1, "\n---\n", r2)), acao("setclipboard", WFInput=anexo(ref(r, "Text")))]
def lista(n=30):  # um item de texto no meio: a tela vira lista com nome (tamanho e data)?
    f, p, s, d, d2, m, c, x = [U() for _ in range(8)]
    item = var("Repeat Item")
    laco, res = repetir(ref(p, "Files"), [acao("properties.files", UUID=s, WFContentItemPropertyName="File Size", WFInput=anexo(item)), detalhe(d, "Date Taken", item),
        acao("format.date", UUID=d2, WFDate=texto(ref(d, "Date Taken")), WFDateFormatStyle="Medium", WFTimeFormatStyle="None"),
        acao("setitemname", UUID=m, WFInput=anexo(item), WFName=texto(ref(s, "File Size"), " · ", ref(d2, "Formatted Date")))])
    return [todas(f), pesadas(p, ref(f, "Photos"), n)] + laco + [acao("gettext", UUID=x, WFTextActionText="Da mais pesada para a mais leve"),
        acao("appendvariable", WFVariableName="Lista", WFInput=anexo(ref(x, "Text"))), acao("appendvariable", WFVariableName="Lista", WFInput=anexo(res)),
        escolher(c, var("Lista")), acao("deletephotos", photos=anexo(ref(c, "Chosen Item")))]
def filtrar(tipo, u, r, n): return acao("filter." + tipo, UUID=u, WFContentItemInputParameter=anexo(r), WFContentItemSortProperty="File Size", WFContentItemSortOrder="Biggest First",
    WFContentItemLimitEnabled=True, WFContentItemLimitNumber=float(n))
def relogio(tipo):  # quanto demora cada etapa, mostrado num alerta
    f, p, k, a1, b1, a2, b2, a3, b3 = [U() for _ in range(9)]
    saida = {"files": "Files", "images": "Images"}[tipo]
    return hora(a1, b1) + [todas(f), acao("count", UUID=k, Input=anexo(ref(f, "Photos")), WFCountType="Items")] + hora(a2, b2) + [filtrar(tipo, p, ref(f, "Photos"), 50)] + hora(a3, b3) + [
        acao("alert", WFAlertActionTitle="RELOGIO", WFAlertActionCancelButtonShown=False, WFAlertActionMessage=texto("RELOGIO " + tipo + " fotos ", ref(k, "Count"), " | buscar ", ref(b1, "Formatted Date"), " -> ", ref(b2, "Formatted Date"), " | ordenar -> ", ref(b3, "Formatted Date")))]
def embrulhar(acoes): return {"WFWorkflowClientVersion": "2605.0.5", "WFWorkflowMinimumClientVersion": 900, "WFWorkflowMinimumClientVersionString": "900",
    "WFWorkflowIcon": {"WFWorkflowIconStartColor": 463140863, "WFWorkflowIconGlyphNumber": 59511}, "WFWorkflowImportQuestions": [], "WFWorkflowTypes": [],
    "WFWorkflowInputContentItemClasses": ["WFStringContentItem"], "WFWorkflowOutputContentItemClasses": [], "WFWorkflowHasOutputFallback": False,
    "WFWorkflowHasShortcutInputVariables": False, "WFWorkflowActions": acoes}
TODOS = {"Diag": diag, "V0": v0, "V1": v1, "V3": v3, "Comparar": comparar, "Lista": lista, "Relogio": lambda: relogio("files"), "RelogioImg": lambda: relogio("images")}
sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/fotos-pesadas" if "/" in __file__ else "fotos-pesadas")
import gerar
TODOS["Fotos Pesadas"] = lambda: gerar.ACOES
if __name__ == "__main__":
    for nome, f in TODOS.items():
        with open(f"{sys.argv[1]}/{nome}.plist", "wb") as h: plistlib.dump(embrulhar(f()), h)
        print(nome, len(f()), "ações")
