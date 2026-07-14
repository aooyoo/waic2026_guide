import json

with open("waic_data.json", encoding="utf-8") as f:
    data = json.load(f)
with open("template.html", encoding="utf-8") as f:
    tpl = f.read()

payload = json.dumps(data, ensure_ascii=False)
html = tpl.replace("__DATA__", payload)
with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("index.html size:", len(html), "bytes")
print("forums:", len(data["forums"]), "exhibitors:", len(data["exhibitors"]))
