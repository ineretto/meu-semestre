import plistlib, sys
def saida(uuid, nome): return {"Value": {"OutputUUID": uuid, "Type": "ActionOutput", "OutputName": nome}, "WFSerializationType": "WFTextTokenAttachment"}
A, B = "11111111-1111-4111-8111-111111111111", "22222222-2222-4222-8222-222222222222"
acoes = [
 {"WFWorkflowActionIdentifier": "is.workflow.actions.filter.photos", "WFWorkflowActionParameters": {
   "UUID": A, "WFContentItemSortProperty": "File Size", "WFContentItemSortOrder": "Biggest First",
   "WFContentItemLimitEnabled": True, "WFContentItemLimitNumber": 10.0,
   "WFContentItemFilter": {"Value": {"WFActionParameterFilterPrefix": 1, "WFContentPredicateBoundedDate": False,
     "WFActionParameterFilterTemplates": [{"Property": "Media Type", "Operator": 4, "Removable": True, "Bounded": True,
       "Values": {"Enumeration": {"Value": "Image", "WFSerializationType": "WFStringSubstitutableState"}}}]},
     "WFSerializationType": "WFContentPredicateTableTemplate"}}},
 {"WFWorkflowActionIdentifier": "is.workflow.actions.choosefromlist", "WFWorkflowActionParameters": {
   "UUID": B, "WFInput": saida(A, "Photos"), "WFChooseFromListActionSelectMultiple": True, "WFChooseFromListActionPrompt": "Marque as fotos que quer apagar"}},
 {"WFWorkflowActionIdentifier": "is.workflow.actions.deletephotos", "WFWorkflowActionParameters": {"photos": saida(B, "Chosen Item")}},
]
wf = {"WFWorkflowClientVersion": "2605.0.5", "WFWorkflowMinimumClientVersion": 900, "WFWorkflowMinimumClientVersionString": "900",
      "WFWorkflowIcon": {"WFWorkflowIconStartColor": 463140863, "WFWorkflowIconGlyphNumber": 59511}, "WFWorkflowImportQuestions": [],
      "WFWorkflowTypes": [], "WFWorkflowInputContentItemClasses": ["WFStringContentItem"], "WFWorkflowOutputContentItemClasses": [],
      "WFWorkflowHasOutputFallback": False, "WFWorkflowHasShortcutInputVariables": False, "WFWorkflowActions": acoes}
open(sys.argv[1], "wb").write(plistlib.dumps(wf, fmt=plistlib.FMT_BINARY))
