# Como o iOS em português chama as ações e opções que interessam.
import os, plistlib, sys
pf = os.path.join(sys.argv[1], "System/Library/PrivateFrameworks")
termos = {"Find Photos", "Filter Images", "Filter Files", "Delete Photos", "Choose from List", "File Size", "Biggest First", "Largest First",
  "Smallest First", "Get Details of Images", "Media Type", "Image", "Sort by", "Order", "Limit", "Select Multiple", "Date Taken",
  "Get Item from List", "Quick Look", "Show Alert", "Repeat with Each", "Add Shortcut", "Prompt", "All Photos", "Photos"}
def ler(p):
    try:
        with open(p, "rb") as f: return plistlib.load(f)
    except Exception: return {}
vistos = set()
for d, _, fs in os.walk(pf):
    if not d.endswith(("/en.lproj",)) or not any(k in d for k in ("WorkflowKit", "ActionKit", "ContentKit", "WorkflowUI")): continue
    pt = d[:-len("en.lproj")] + "pt.lproj"
    if not os.path.isdir(pt): pt = d[:-len("en.lproj")] + "pt_BR.lproj"
    for f in fs:
        if not f.endswith(".strings"): continue
        en, br = ler(os.path.join(d, f)), ler(os.path.join(pt, f))
        for k, v in en.items():
            if (k in termos or v in termos) and (k, br.get(k)) not in vistos:
                vistos.add((k, br.get(k))); print(f"TXT {os.path.relpath(d, pf).split('/')[0]}/{f} | {k!r} | en={v!r} | pt={br.get(k)!r}")
print("TXT total", len(vistos))
