import json, os, plistlib, subprocess, sys
root = sys.argv[1]
pf = os.path.join(root, "System/Library/PrivateFrameworks")
want = ["is.workflow.actions.filter.photos", "is.workflow.actions.filter.images", "is.workflow.actions.filter.files",
        "is.workflow.actions.deletephotos", "is.workflow.actions.choosefromlist", "is.workflow.actions.properties.images",
        "is.workflow.actions.getitemfromlist", "is.workflow.actions.image.resize", "is.workflow.actions.image.convert",
        "is.workflow.actions.setitemname", "is.workflow.actions.base64encode", "is.workflow.actions.detect.contacts",
        "is.workflow.actions.repeat.each", "is.workflow.actions.previewdocument", "is.workflow.actions.count",
        "is.workflow.actions.showresult", "is.workflow.actions.alert", "is.workflow.actions.choosefrommenu"]
def load(p):
    with open(p, "rb") as f: return plistlib.load(f)
def default(o):
    return repr(o)
for dirpath, dirs, files in os.walk(pf):
    if not any(k in dirpath for k in ("WorkflowKit", "ActionKit", "ContentKit", "WorkflowUI", "VoiceShortcut")): continue
    for fn in files:
        if fn.endswith((".plist", ".loctable")) or "Action" in fn:
            print("FILE", os.path.relpath(os.path.join(dirpath, fn), root), os.path.getsize(os.path.join(dirpath, fn)))
for dirpath, dirs, files in os.walk(pf):
    for fn in files:
        if fn == "WFActions.plist":
            p = os.path.join(dirpath, fn); d = load(p)
            print("ACTIONS", p, len(d))
            for k in want:
                if k in d: print("ACTION", k, json.dumps(d[k], default=default, ensure_ascii=False)[:6000])
                else: print("ACTION-MISSING", k)
terms = ["Find Photos", "Filter Images", "Filter Files", "Delete Photos", "Choose from List", "File Size", "Biggest First", "Largest First", "Smallest First", "Get Details of Images",
         "Media Type", "Image", "Sort by", "Order", "Limit", "Select Multiple", "Date Taken", "Get Item from List", "Quick Look", "Show Alert", "Repeat with Each"]
for dirpath, dirs, files in os.walk(pf):
    if not any(k in dirpath for k in ("WorkflowKit", "ActionKit", "ContentKit", "WorkflowUI")): continue
    for fn in files:
        if fn.endswith(".loctable"):
            try: d = load(os.path.join(dirpath, fn))
            except Exception as e: print("ERR", fn, e); continue
            en = d.get("en") or {}; pt = d.get("pt_BR") or d.get("pt-BR") or d.get("pt") or {}
            print("LOCTABLE", os.path.relpath(os.path.join(dirpath, fn), root), sorted(d.keys())[:60], len(en), len(pt))
            for k, v in en.items():
                if isinstance(v, str) and v in terms: print("  STR", repr(k), "| en:", repr(v), "| pt:", repr(pt.get(k)))
