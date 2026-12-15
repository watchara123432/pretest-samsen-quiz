"""Convert ans/*.json + raw/*_q.json into the pretest-samsen-quiz repo format
(schools/data/<key>.js + schools.html built from regular_template.html)."""
import json, os, re, shutil, html
from parse import SCHOOLS
from build import join, KEEP_IMG

OUT = "/mnt/user-data/outputs/repo"
TPL = "/mnt/user-data/uploads/pretest-samsen-quiz/regular/_build/regular_template.html"
SETS = [  # key, school code, display school, year
    ("s_bd2565", "bd", "บดินทรเดชา (สิงห์ สิงหเสนี)", "2565"),
    ("s_sw2566", "sw", "สตรีวิทยา", "2566"),
    ("s_hw2567", "hw", "หอวัง", "2567"),
    ("s_sk2568", "sk", "สวนกุหลาบวิทยาลัย", "2568"),
]
for d in ["schools/data", "schools/img", "schools/_build/ans", "schools/_build/raw"]:
    os.makedirs(f"{OUT}/{d}", exist_ok=True)

def clean(s):
    return s.replace("␣", " ")

def explain(a, opts, school, year, no):
    ans = a["a"]
    parts = [f"<b>ที่มา:</b> ข้อสอบพรีเทส{school} ปี {year} ข้อ {no} · หมวด{a['t']}",
             f"<b>ทำไมข้อ {ans} จึงถูก</b>\n{a['e']}"]
    lines = []
    for i in range(1, 5):
        if i == ans:
            lines.append(f"ข้อ {i}: {opts[i-1]} → <b>ถูกต้อง</b> ✓")
        elif str(i) in a.get("w", {}):
            lines.append(f"ข้อ {i}: {a['w'][str(i)]}")
    parts.append("<b>ตรวจตัวเลือก</b>\n" + "\n".join(lines))
    if a.get("k"):
        parts.append(f"<b>ความรู้เพิ่มเติม:</b> {a['k']}")
    if a.get("n"):
        parts.append(f"<b>หมายเหตุ:</b> {a['n']}")
    parts.append(f"คำตอบคือ <b>ข้อ {ans}</b>")
    return "\n\n".join(parts)

meta_all = []
for order, (key, code, school, year) in enumerate(SETS, 1):
    qs = json.load(open(f"raw/{code}_q.json"))
    an = json.load(open(f"ans/{code}.json"))
    out = []
    for q in qs:
        a = an[str(q["no"])]
        text = a.get("q") or join(q["q"])
        opts = a.get("opts") or [join(o) for o in q["opts"]]
        pre = a.get("pre") or q.get("pre", "")
        if "วิชาสังคมศึกษา" in pre and len(pre) < 60:
            pre = ""
        if pre and "pre" not in a:
            pre = "\n".join(join(x) for x in re.split(r"\n(?=จงพิจารณา|“|ที่มา)", pre))
        for u in a.get("u", []):
            if u in text: text = text.replace(u, f"<u>{u}</u>", 1)
            elif u in pre: pre = pre.replace(u, f"<u>{u}</u>", 1)
        item = {"n": q["no"], "type": "mc", "text": text, "options": opts, "correct": a["a"] - 1,
                "explain": explain(a, opts, school, year, q["no"])}
        if a.get("pre_html"):
            item["pre"] = '<div class="card passage-card">' + a["pre_html"] + "</div>"
        elif pre:
            item["pre"] = '<div class="card passage-card"><div class="passage-text">' + \
                html.escape(pre, quote=False).replace("&lt;u&gt;", "<u>").replace("&lt;/u&gt;", "</u>") + "</div></div>"
        imgs = ([a["img_file"]] if a.get("img_file") else []) + q.get("img", [])
        imgs = [i for i in imgs if i in KEEP_IMG]
        if imgs:
            item["images"] = []
            for i in imgs:
                dst = f"{key}_soc_q{q['no']}.png"
                shutil.copy("img/" + i, f"{OUT}/schools/img/{dst}")
                item["images"].append({"src": "schools/img/" + dst})
        out.append(item)
    meta = {"key": key, "year": year, "school": school, "label": f"พรีเทส{school} ปีการศึกษา {year}",
            "date": f"ข้อสอบพรีเทสเข้า ม.1 โรงเรียน{school}", "order": order, "subjects": [{"code": "soc"}]}
    meta_all.append(meta)
    body = (f"/* Pretest โรงเรียนอื่น ๆ — {school} ปีการศึกษา {year} */\n"
            "var REGQ = window.REGQ = window.REGQ || {};\nwindow.REG_SETS = window.REG_SETS || [];\n"
            f"REGQ.{key}_soc = " + json.dumps(out, ensure_ascii=False, indent=0) + ";\n\n"
            "REG_SETS.push(" + json.dumps(meta, ensure_ascii=False) + ");\n")
    open(f"{OUT}/schools/data/{key}.js", "w").write(body)
    shutil.copy(f"ans/{code}.json", f"{OUT}/schools/_build/ans/{code}.json")
    shutil.copy(f"raw/{code}_q.json", f"{OUT}/schools/_build/raw/{code}_q.json")
    print(key, len(out), "imgs", sum(1 for x in out if "images" in x), "pre", sum(1 for x in out if "pre" in x))

# ---- page: adapt the regular-class template, group by school instead of year ----
t = open(TPL, encoding="utf8").read()
R = [
 ('<title>Pretest สามเสน ห้องเรียนปกติ</title>', '<title>Pretest โรงเรียนอื่น ๆ</title>'),
 ('<div class="trackbar"><a href="index.html">ห้องเรียนพิเศษ</a><a class="on" href="regular.html">ห้องเรียนปกติ</a></div>',
  '<div class="trackbar"><a href="index.html">ห้องเรียนพิเศษ</a><a href="regular.html">ห้องเรียนปกติ</a><a class="on" href="schools.html">โรงเรียนอื่น ๆ</a></div>'),
 ('<h1>Pretest สามเสน ห้องเรียนปกติ</h1>', '<h1>Pretest โรงเรียนอื่น ๆ</h1>'),
 ("← กลับไปเลือกปี", "← กลับไปเลือกโรงเรียน"),
 ("เลือกปีอื่น", "เลือกโรงเรียนอื่น"),
 ("เลือกปีนี้", "เลือกโรงเรียนนี้"),
 ("'รวมข้อสอบ '+total+' ชุด · เลือกปีที่ต้องการฝึกทำ'", "'รวมข้อสอบ '+total+' ชุด · เลือกโรงเรียนที่ต้องการฝึกทำ'"),
 ("' · ห้องเรียนปกติ · '+st.label+' · ปีการศึกษา '+st.year", "' · '+st.label"),
 ("let y = YEARS_META.find(x=>x.year===st.year);\n  if(!y){ y = {year:st.year, label:'ปีการศึกษา '+st.year, sets:[]}; YEARS_META.push(y); }",
  "let y = YEARS_META.find(x=>x.year===st.school);\n  if(!y){ y = {year:st.school, label:'โรงเรียน'+st.school, sets:[]}; YEARS_META.push(y); }"),
 ("'Pretest สามเสน ห้องเรียนปกติ '+CURRENT_YEAR.label", "'Pretest '+CURRENT_YEAR.label"),
 ("'Pretest สามเสน '+CURRENT_YEAR.label+' · '+CURRENT_SET.label", "'Pretest '+CURRENT_SET.label"),
 ("'ห้องเรียนปกติ · '+(CURRENT_SET.date||'')", "(CURRENT_SET.date||'')"),
 ("'Pretest สามเสน '+CURRENT_YEAR.label", "'Pretest '+CURRENT_SET.label"),
 ("Pretest สามเสน</h1>", "Pretest</h1>"),
]
for a, b in R:
    assert a in t, a[:60]
    t = t.replace(a, b)
t = re.sub(r'<p class="muted">ข้อสอบ 1 ชุดมี 5 วิชา.*?</p>',
           '<p class="muted">รวมข้อสอบพรีเทสเข้า ม.1 ของโรงเรียนแข่งขันสูงหลายแห่ง ตอนนี้มีวิชาสังคมศึกษา (จะเพิ่มภาษาไทยต่อไป) เลือกโรงเรียน → เลือกชุด → เลือกวิชา จับเวลาแยกทีละวิชา ส่งคำตอบแล้วจะเฉลยพร้อมคำอธิบายละเอียดทุกข้อ และบอกที่มาของข้อสอบ</p>', t, flags=re.S)
t = re.sub(r'<footer>.*?</footer>',
           '<footer>ทำเพื่อการฝึกฝนส่วนตัว · โจทย์จากข้อสอบพรีเทสเข้า ม.1 ของแต่ละโรงเรียน · ใช้เฉลยจากเอกสารเฉลยของข้อสอบ ยกเว้นข้อที่มีหมายเหตุแจ้งว่าแก้ไข · คำอธิบายจัดทำขึ้นเอง</footer>', t, flags=re.S)
t = t.replace("<!--DATA_SCRIPTS-->", "\n".join(f'<script src="schools/data/{m["key"]}.js"></script>' for m in meta_all))
leftover = [l for l in t.splitlines() if "สามเสน" in l or "ห้องเรียนปกติ" in l and "trackbar" not in l]
print("leftover:", leftover)
open(f"{OUT}/schools.html", "w", encoding="utf8").write(t)
json.dump(meta_all, open(f"{OUT}/schools/_build/sets.json", "w"), ensure_ascii=False, indent=2)
for f in ["parse.py", "build.py", "to_repo.py"]:
    shutil.copy(f, f"{OUT}/schools/_build/{f}")
