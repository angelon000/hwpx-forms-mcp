"""Find fillable cells in a Korean HWP/HWPX form. No API key needed.

    python inspect.py form.hwpx
"""
import base64, json, sys, urllib.request

sys.stdout.reconfigure(encoding="utf-8")  # Korean labels on Windows consoles
path = sys.argv[1]
body = json.dumps({"file": base64.b64encode(open(path, "rb").read()).decode()}).encode()
req = urllib.request.Request(
    "https://hwpx.peopleasso.com/v1/inspect",
    data=body,
    headers={"Content-Type": "application/json", "User-Agent": "hwpx-forms-example"},
)
res = json.load(urllib.request.urlopen(req))

print(res["summary"])
for f in res["fields"]:
    mark = " (duplicate label)" if f.get("duplicate") else ""
    print(f'table {f["table"]} r{f["row"]} c{f["col"]}  {f["state"]:<8}  {f["label"]}{mark}')
print("\nvalues_template:", json.dumps(res["values_template"], ensure_ascii=False))
