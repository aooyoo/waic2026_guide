import openpyxl, json, re

# ---------- Forums ----------
wb = openpyxl.load_workbook("WAIC 2026世界人工智能大会日程表（分类导航版）(1).xlsx",
                            data_only=True, read_only=True)
ws = wb["完整175"]
f_rows = list(ws.iter_rows(values_only=True))
wb.close()

DATE_MAP = {}
def norm_date(s):
    if not s:
        return None
    m = re.search(r"(\d+)月(\d+)日", str(s))
    if m:
        return f"{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    return str(s).strip()

forums = []
for r in f_rows[1:]:  # skip header
    seq = r[0]
    if seq is None:
        continue
    try:
        seq = int(seq)
    except Exception:
        continue
    track = (r[1] or "").strip()
    name_full = (r[2] or "").strip()
    date_raw = (r[3] or "").strip()
    time_full = (r[4] or "").strip()
    place_full = (r[5] or "").strip()
    venue = (r[6] or "").strip()

    name_cn, name_en = (name_full.split("\n", 1) + [""])[:2] if name_full else ("", "")
    time_cn, time_en = (time_full.split("\n", 1) + [""])[:2] if time_full else ("", "")
    place_cn, place_en = (place_full.split("\n", 1) + [""])[:2] if place_full else ("", "")

    forums.append({
        "seq": seq,
        "track": track,
        "name": name_cn.strip(),
        "nameEn": name_en.strip(),
        "date": norm_date(date_raw),
        "dateRaw": date_raw,
        "time": time_cn.strip(),
        "timeEn": time_en.strip(),
        "place": place_cn.strip(),
        "placeEn": place_en.strip(),
        "venue": venue,
    })
forums.sort(key=lambda x: (x["date"] or "", x["seq"]))

# ---------- Exhibitors ----------
wb = openpyxl.load_workbook("WAIC2026_参展商信息扫描.xlsx", data_only=True, read_only=True)
ws = wb["全部汇总"]
e_rows = list(ws.iter_rows(values_only=True))
wb.close()

exhibitors = []
for r in e_rows:
    # header detection: find row where first cell == '序号' and second == '公司名称'
    if r[0] == "序号" and r[1] and "公司名称" in str(r[1]):
        header_idx = e_rows.index(r)
        break
else:
    header_idx = 4

for r in e_rows[header_idx+1:]:
    seq = r[0]
    if seq is None:
        continue
    try:
        seq = int(seq)
    except Exception:
        continue
    company = (r[1] or "").strip()
    hall = (r[2] or "").strip()
    booth = (r[3] or "").strip()
    industry = (r[4] or "").strip()
    subfield = (r[5] or "").strip()
    business = (r[6] or "").strip()
    investor = (r[7] or "").strip()
    funding = (r[8] or "").strip()
    regloc = (r[9] or "").strip()

    cn, en = (company.split(" / ", 1) + [""])[:2] if company else ("", "")
    exhibitors.append({
        "seq": seq,
        "company": cn.strip(),
        "companyEn": en.strip(),
        "hall": hall,
        "booth": booth,
        "industry": industry,
        "subfield": subfield,
        "business": business,
        "investor": investor,
        "funding": funding,
        "regloc": regloc,
    })

# ---------- Stats ----------
def counter(items, key):
    d = {}
    for it in items:
        v = it.get(key) or "未分类"
        d[v] = d.get(v, 0) + 1
    return dict(sorted(d.items(), key=lambda x: -x[1]))

stats = {
    "forumTotal": len(forums),
    "exhibitorTotal": len(exhibitors),
    "byTrack": counter(forums, "track"),
    "byForumVenue": counter(forums, "venue"),
    "byExhibitorHall": counter(exhibitors, "hall"),
    "byIndustry": counter(exhibitors, "industry"),
    "byDate": counter(forums, "date"),
}

data = {"forums": forums, "exhibitors": exhibitors, "stats": stats}
with open("waic_data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)

print("forums:", len(forums))
print("exhibitors:", len(exhibitors))
print("tracks:", len(stats["byTrack"]))
print("industries:", len(stats["byIndustry"]))
print("halls:", list(stats["byExhibitorHall"].keys()))
print("venues:", list(stats["byForumVenue"].keys()))
print("dates:", list(stats["byDate"].keys()))
print("\nSample forum:", json.dumps(forums[0], ensure_ascii=False))
print("\nSample exhibitor:", json.dumps(exhibitors[0], ensure_ascii=False))
print("\nbyTrack:", json.dumps(stats["byTrack"], ensure_ascii=False))
print("\nbyIndustry:", json.dumps(stats["byIndustry"], ensure_ascii=False))
