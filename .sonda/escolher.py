# Escolhe o iPhone com o iOS mais novo até IOS_MAX e deixa o simulador em português antes de ligar.
import json, os, plistlib, subprocess
def simctl(*a): return json.loads(subprocess.check_output(["xcrun", "simctl", "list", *a, "-j"]))
v = lambda k: [int(x) for x in k.split("iOS-")[1].split("-")]
d = simctl("devices", "available")["devices"]; lim = int(os.environ.get("IOS_MAX", "99"))
ks = sorted([k for k in d if "iOS-" in k and v(k)[0] <= lim and any(x["name"].startswith("iPhone") for x in d[k])], key=v)
x = [x for x in d[ks[-1]] if x["name"].startswith("iPhone")][0]
dados = os.path.expanduser(f"~/Library/Developer/CoreSimulator/Devices/{x['udid']}/data")
p = dados + "/Library/Preferences/.GlobalPreferences.plist"; os.makedirs(os.path.dirname(p), exist_ok=True)
g = plistlib.load(open(p, "rb")) if os.path.exists(p) else {}
g.update(AppleLanguages=["pt-BR"], AppleLocale="pt_BR"); plistlib.dump(g, open(p, "wb"))
print(f"UDID={x['udid']}\nDADOS={dados}\nAPARELHO={x['name']} / {ks[-1].split('.')[-1]}")
