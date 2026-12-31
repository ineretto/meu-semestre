#!/usr/bin/env python3
"""Gera o atalho "Fotos Pesadas" (app Atalhos do iPhone) a partir deste código.

Uso: python3 gerar.py [saida.shortcut]
O arquivo gerado ainda precisa ser assinado para o iPhone aceitar a importação.

Por que "Filtrar Arquivos" e não só "Buscar Fotos": no iOS, "Buscar Fotos" não
ordena por tamanho do arquivo; "Filtrar Arquivos" ordena, e aceita fotos.
"""
import plistlib
import sys

QUANTAS = 50  # quantas fotos aparecem na lista


# ---- peças do formato do app Atalhos ----
def acao(tipo, **parametros):
    return {"WFWorkflowActionIdentifier": f"is.workflow.actions.{tipo}", "WFWorkflowActionParameters": parametros}


def saida(uuid, nome):
    """Resultado de outra ação."""
    return {"OutputUUID": uuid, "Type": "ActionOutput", "OutputName": nome}


def anexo(ref):
    return {"Value": ref, "WFSerializationType": "WFTextTokenAttachment"}


def texto(*partes):
    """Texto com resultados de outras ações no meio."""
    s, anexos = "", {}
    for p in partes:
        if isinstance(p, str):
            s += p
        else:
            anexos["{%d, 1}" % len(s)] = p
            s += "\ufffc"
    return {"Value": {"string": s, "attachmentsByRange": anexos}, "WFSerializationType": "WFTextTokenString"}


def uid(n):
    return f"F07054E5-ADA5-4000-8000-{n:012d}"


FOTOS, PESADAS, LACO, TAMANHO, DATA, DIA, NOMEADA, NOMEADAS, ESCOLHIDAS, SE = (uid(n) for n in range(1, 11))
ITEM = {"Type": "Variable", "VariableName": "Repeat Item"}

ACOES = [
    acao(
        "comment",
        WFCommentActionText=(
            "Fotos Pesadas: mostra as fotos que mais ocupam espaço e apaga só as que você marcar.\n"
            "Para ver mais ou menos fotos, mude o limite na ação Filtrar Arquivos."
        ),
    ),
    # 1. Todas as fotos (sem vídeos)
    acao(
        "filter.photos",
        UUID=FOTOS,
        WFContentItemFilter={
            "Value": {
                "WFActionParameterFilterPrefix": 1,
                "WFContentPredicateBoundedDate": False,
                "WFActionParameterFilterTemplates": [
                    {
                        "Property": "Media Type",
                        "Operator": 4,  # "é"
                        "Removable": True,
                        "Bounded": True,
                        "Values": {
                            "Enumeration": {"Value": "Image", "WFSerializationType": "WFStringSubstitutableState"}
                        },
                    }
                ],
            },
            "WFSerializationType": "WFContentPredicateTableTemplate",
        },
    ),
    # 2. As mais pesadas primeiro
    acao(
        "filter.files",
        UUID=PESADAS,
        WFContentItemInputParameter=anexo(saida(FOTOS, "Fotos")),
        WFContentItemSortProperty="File Size",
        WFContentItemSortOrder="Biggest First",
        WFContentItemLimitEnabled=True,
        WFContentItemLimitNumber=float(QUANTAS),
    ),
    # 3. O nome de cada foto na lista vira "12,4 MB · 3 de mai. de 2024"
    acao("repeat.each", GroupingIdentifier=LACO, WFControlFlowMode=0, WFInput=anexo(saida(PESADAS, "Arquivos"))),
    acao("properties.files", UUID=TAMANHO, WFContentItemPropertyName="File Size", WFInput=anexo(ITEM)),
    acao("properties.images", UUID=DATA, WFContentItemPropertyName="Date Taken", WFInput=anexo(ITEM)),
    acao(
        "format.date",
        UUID=DIA,
        WFDate=texto(saida(DATA, "Data da Foto")),
        WFDateFormatStyle="Medium",
        WFTimeFormatStyle="None",
    ),
    acao(
        "setitemname",
        UUID=NOMEADA,
        WFInput=anexo(ITEM),
        WFName=texto(saida(TAMANHO, "Tamanho do Arquivo"), " · ", saida(DIA, "Data Formatada")),
        # Não ligar "Não Incluir Extensão do Arquivo": isso exporta a foto como arquivo
        # solto e ela deixa de poder ser apagada da galeria.
    ),
    acao("repeat.each", GroupingIdentifier=LACO, WFControlFlowMode=2, UUID=NOMEADAS),
    # 4. Você marca, o iPhone confirma e apaga
    acao(
        "choosefromlist",
        UUID=ESCOLHIDAS,
        WFInput=anexo(saida(NOMEADAS, "Resultados da Repetição")),
        WFChooseFromListActionPrompt="Marque as fotos que quer apagar",
        WFChooseFromListActionSelectMultiple=True,
    ),
    acao(
        "conditional",  # só segue se você marcou alguma
        GroupingIdentifier=SE,
        WFControlFlowMode=0,
        WFCondition=100,  # "tem algum valor"
        WFInput={"Type": "Variable", "Variable": anexo(saida(ESCOLHIDAS, "Item Escolhido"))},
    ),
    acao("deletephotos", photos=anexo(saida(ESCOLHIDAS, "Item Escolhido"))),
    acao(
        "alert",
        WFAlertActionTitle="Fotos apagadas",
        WFAlertActionMessage=(
            "Elas ficam 30 dias em Apagados recentemente e o espaço só é liberado quando saem de lá.\n\n"
            "Para liberar agora: app Fotos → Coleções → Utilitários → Apagados recentemente → Selecionar → Apagar tudo."
        ),
        WFAlertActionCancelButtonShown=False,
    ),
    acao("conditional", GroupingIdentifier=SE, WFControlFlowMode=2),
]

ATALHO = {
    "WFWorkflowClientVersion": "2605.0.5",
    "WFWorkflowMinimumClientVersion": 900,
    "WFWorkflowMinimumClientVersionString": "900",
    "WFWorkflowIcon": {"WFWorkflowIconStartColor": 463140863, "WFWorkflowIconGlyphNumber": 59784},
    "WFWorkflowImportQuestions": [],
    "WFWorkflowTypes": [],
    "WFWorkflowInputContentItemClasses": ["WFStringContentItem"],
    "WFWorkflowOutputContentItemClasses": [],
    "WFWorkflowHasOutputFallback": False,
    "WFWorkflowHasShortcutInputVariables": False,
    "WFWorkflowActions": ACOES,
}

if __name__ == "__main__":
    destino = sys.argv[1] if len(sys.argv) > 1 else "Fotos Pesadas (sem assinatura).shortcut"
    with open(destino, "wb") as f:
        plistlib.dump(ATALHO, f, fmt=plistlib.FMT_XML)
    print(f"{destino}: {len(ACOES)} ações")
