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


(
    FOTOS, PESADAS, MAIOR, TAMANHO_MAIOR, MENOR, TAMANHO_MENOR,
    ESCOLHIDAS, SE, TAMANHOS, SOMA, EM_MB, TOTAL,
) = (uid(n) for n in range(1, 13))  # fmt: skip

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
    # 3. Tamanho da primeira e da última, para o texto acima das fotos
    acao("getitemfromlist", UUID=MAIOR, WFInput=anexo(saida(PESADAS, "Arquivos")), WFItemSpecifier="First Item"),
    acao("properties.files", UUID=TAMANHO_MAIOR, WFContentItemPropertyName="File Size", WFInput=anexo(saida(MAIOR, "Item da Lista"))),
    acao("getitemfromlist", UUID=MENOR, WFInput=anexo(saida(PESADAS, "Arquivos")), WFItemSpecifier="Last Item"),
    acao("properties.files", UUID=TAMANHO_MENOR, WFContentItemPropertyName="File Size", WFInput=anexo(saida(MENOR, "Item da Lista"))),
    # 4. Você marca
    acao(
        "choosefromlist",
        UUID=ESCOLHIDAS,
        WFInput=anexo(saida(PESADAS, "Arquivos")),
        WFChooseFromListActionPrompt=texto(
            "Marque as que quer apagar. Da mais pesada (",
            saida(TAMANHO_MAIOR, "Tamanho do Arquivo"),
            ") à mais leve (",
            saida(TAMANHO_MENOR, "Tamanho do Arquivo"),
            ").",
        ),
        WFChooseFromListActionSelectMultiple=True,
    ),
    # 5. Se marcou alguma, o iPhone confirma, apaga e o atalho mostra quanto foi
    acao(
        "conditional",
        GroupingIdentifier=SE,
        WFControlFlowMode=0,
        WFCondition=100,  # "tem algum valor"
        WFInput={"Type": "Variable", "Variable": anexo(saida(ESCOLHIDAS, "Item Escolhido"))},
    ),
    acao("properties.files", UUID=TAMANHOS, WFContentItemPropertyName="File Size", WFInput=anexo(saida(ESCOLHIDAS, "Item Escolhido"))),
    acao("statistics", UUID=SOMA, WFStatisticsOperation="Sum", Input=anexo(saida(TAMANHOS, "Tamanho do Arquivo"))),
    acao("math", UUID=EM_MB, WFInput=anexo(saida(SOMA, "Soma")), WFMathOperation="÷", WFMathOperand=1000000),
    acao("round", UUID=TOTAL, WFInput=anexo(saida(EM_MB, "Resultado do Cálculo"))),
    acao("deletephotos", photos=anexo(saida(ESCOLHIDAS, "Item Escolhido"))),
    acao(
        "alert",
        WFAlertActionTitle=texto("Fotos apagadas (", saida(TOTAL, "Número Arredondado"), " MB)"),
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
