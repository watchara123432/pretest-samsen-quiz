import pymupdf, re, json, sys, os
SRC = "/mnt/user-data/uploads/ข้อสอบพรีเทส 5 วิชา/"
SCHOOLS = {
 "bd": ("ข้อสอบพรีเทสบดินทร์65(พร้อมเฉลย).pdf", "บดินทรเดชา (สิงห์ สิงหเสนี)", "2565", (26,30), (61,65)),
 "sw": ("ข้อสอบพรีเทสสตรีวิทยา66(พร้อมเฉลย).pdf", "สตรีวิทยา", "2566", (25,29), (55,57)),
 "sk": ("ข้อสอบพรีเทสสวนกุหลาบ68(พร้อมเฉลย).pdf", "สวนกุหลาบวิทยาลัย", "2568", (29,33), (70,74)),
 "hw": ("ข้อสอบพรีเทสหอวัง67(พร้อมเฉลย).pdf", "หอวัง", "2567", (36,41), (85,93)),
}
os.makedirs("img", exist_ok=True); os.makedirs("raw", exist_ok=True)

FIX = str.maketrans({"š":"\u0e49","Š":"\u0e48","Ũ":"\u0e47","Ť":"\u0e4c","Ř":"\u0e35","Ŧ":"\u0e31","Ŝ":"\u0e49",
  "ś":"\u0e48","ş":"\u0e4c","ŗ":"\u0e34","Ţ":"\u0e4a","Ś":"\u0e37","Ū":"\u0e49","ţ":"\u0e4b","ť":"\u0e0d","ū":"\u0e4a","ũ":"\u0e48","ř":"\u0e36"})
def norm(s):
    s = s.translate(FIX)
    s = s.replace("ํา", "ำ").replace(" ", " ")
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()

QRE = re.compile(r"^(\d{1,2})\s*\.\s*(.*)$")
ORE = re.compile(r"^\(?([1-4])\)\s*(.*)$")

def parse(key):
    fn, school, year, (a, b), _ = SCHOOLS[key]
    doc = pymupdf.open(SRC + fn)
    lines = []  # (page, y, text)
    imgs = []
    for p in range(a - 1, b):
        page = doc[p]
        for blk in page.get_text("dict")["blocks"]:
            if blk["type"] == 1:
                x0, y0, x1, y1 = blk["bbox"]
                if (x1 - x0) * (y1 - y0) > 1500:
                    imgs.append((p, y0, blk["bbox"]))
                continue
            for ln in blk["lines"]:
                t = "".join(sp["text"] for sp in ln["spans"])
                if t.strip():
                    sp = " " if t.replace("\u00a0"," ").endswith(" ") else ""
                    lines.append((p, ln["bbox"][1], ln["bbox"][0], norm(t) + sp))
    lines.sort(key=lambda r: (r[0], round(r[1]), r[2]))
    open(f"raw/{key}_q.txt", "w").write("\n".join(f"[p{l[0]+1}] {l[3]}" for l in lines))
    qs = []; cur = None; opt = None; pending = []; passage = False
    expect = 1
    PASS = re.compile(r"^(จงพิจารณา|จงอ่าน|อ่าน(ข้อความ|บท)|ใช้ข้อมูล|ให้นักเรียน|พิจารณา|“|\"|ที่มา|ข้อมูล|ตาราง|ภาพ)")
    for p, y, x, t in lines:
        tt = t.strip()
        if re.fullmatch(r"\d{1,3}", tt) or tt.startswith("ข้อสอบเข้า ม.1") or "พรีเทส" in tt and len(tt) < 60:
            continue
        m = QRE.match(tt)
        if m and int(m.group(1)) == expect:
            cur = {"no": expect, "q": m.group(2) + ("\u2423" if t.endswith(" ") else ""), "opts": ["", "", "", ""], "page": p + 1, "y": y}
            if pending:
                cur["pre"] = "\n".join(pending); pending = []
            qs.append(cur); opt = None; passage = False; expect += 1
            continue
        t = t.rstrip() + ("\u2423" if t.endswith(" ") else "")
        if cur is None or passage:
            pending.append(t); continue
        parts = re.split(r"(?:(?<=\s)|^)\(?([1-4])\)\s*", t)
        if len(parts) > 1 and parts[0].strip() == "":
            for i in range(1, len(parts), 2):
                opt = int(parts[i]) - 1
                cur["opts"][opt] = (cur["opts"][opt] + " " + parts[i + 1]).strip()
            continue
        if opt == 3 and PASS.match(tt):
            passage = True; pending.append(t); continue
        if opt is None:
            cur["q"] += ("\n" if cur["q"] else "") + t
        else:
            cur["opts"][opt] += "\n" + t
    if pending and qs:
        print("  trailing text after last question:", pending[:3])
    # assign images to question whose start is above image (same page) else last q of prev page
    pix_n = 0
    for p, y0, bbox in imgs:
        cand = [q for q in qs if (q["page"] - 1, q["y"]) <= (p, y0 + 5)]
        if not cand:
            continue
        q = cand[-1]
        page = doc[p]
        clip = pymupdf.Rect(bbox)
        pm = page.get_pixmap(clip=clip, dpi=150)
        name = f"{key}_q{q['no']}_{pix_n}.png"; pix_n += 1
        pm.save("img/" + name)
        q.setdefault("img", []).append(name)
    for q in qs:
        q.pop("y")
        q["q"] = q["q"].strip(); q["opts"] = [o.strip() for o in q["opts"]]
        if "pre" in q: q["pre"] = q["pre"].strip()
    return qs

def answers_raw(key):
    fn, *_ , (a, b) = SCHOOLS[key]
    doc = pymupdf.open(SRC + fn)
    out = []
    for p in range(a - 1, b):
        out.append(f"=== p{p+1}\n" + norm_block(doc[p].get_text()))
    open(f"raw/{key}_a.txt", "w").write("\n".join(out))

def norm_block(t):
    t = t.translate(FIX)
    t = t.replace("ํา", "ำ")
    return "\n".join(re.sub(r"[ \t ]+", " ", l).strip() for l in t.splitlines() if l.strip())

if __name__ == "__main__":
    for k in sys.argv[1:] or SCHOOLS:
        qs = parse(k); answers_raw(k)
        json.dump(qs, open(f"raw/{k}_q.json", "w"), ensure_ascii=False, indent=1)
        bad = [q["no"] for q in qs if any(not o for o in q["opts"])]
        longopt = [q["no"] for q in qs if max(len(o) for o in q["opts"]) > 160]
        print(k, "questions:", len(qs), "missing-opts:", bad, "long-opt:", longopt, "pre:", [q["no"] for q in qs if q.get("pre")])
