"""Fill an HWPX form. Needs a free API key in HWPX_API_KEY.

    python fill.py form.hwpx values.json filled.hwpx [checks.json]

values.json looks like {"기관명": "사람조합", "대표자 > 성명": "홍길동"}.
checks.json (optional) ticks checkbox options: {"사업자구분": "법인"}.
Get the label names from inspect.py (values_template, checks_template).
"""
import base64, json, os, sys, urllib.request

sys.stdout.reconfigure(encoding="utf-8")  # Korean labels on Windows consoles
src, values_path, dst = sys.argv[1:4]
payload = {
    "file": base64.b64encode(open(src, "rb").read()).decode(),
    "values": json.load(open(values_path, encoding="utf-8")),
}
if len(sys.argv) > 4:
    payload["checks"] = json.load(open(sys.argv[4], encoding="utf-8"))
body = json.dumps(payload).encode()
req = urllib.request.Request(
    "https://hwpx.peopleasso.com/v1/fill",
    data=body,
    headers={
        "Content-Type": "application/json",
        "Authorization": "Bearer " + os.environ["HWPX_API_KEY"],
        "User-Agent": "hwpx-forms-example",
    },
)
res = json.load(urllib.request.urlopen(req))

open(dst, "wb").write(base64.b64decode(res["file"]))
print("filled:   ", [f["label"] for f in res["filled"]])
print("unmatched:", res["unmatched"])   # labels not found in the form
print("rejected: ", res["rejected"])    # labels that appear more than once; use "group > label"
print("checked:  ", res.get("checked", []))
print("not ticked:", res.get("check_failed", []))
print("saved", dst, "- open it in Hancom Office to check before you use it")
