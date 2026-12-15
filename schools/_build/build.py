import json, re, base64, os, html
from parse import SCHOOLS

KEEP_IMG = {"bd_q14_1.png", "hw_q51_full.png"}  # only images that are part of the question
ORDER = ["bd", "sw", "sk", "hw"]

def join(t):
    # PDF line-wraps: Thai words continue without a space
    t = t.replace("\u2423\n", " ").replace("\u2423", "")
    t = re.sub(r"\s*\n\s*", "", t)
    t = re.sub(r"(?<=[\u0e01-\u0e4e])(?=(พ\.ศ\.|ค\.ศ\.|\d))", " ", t)
    return re.sub(r"\s{2,}", " ", t).strip()

def build():
    out = []
    for k in ORDER:
        if not os.path.exists(f"ans/{k}.json"):
            continue
        qs = json.load(open(f"raw/{k}_q.json"))
        an = json.load(open(f"ans/{k}.json"))
        fn, school, year, *_ = SCHOOLS[k]
        for q in qs:
            a = an.get(str(q["no"]))
            if not a:
                raise SystemExit(f"missing answer {k} {q['no']}")
            text = a.get("q") or join(q["q"])
            opts = a.get("opts") or [join(o) for o in q["opts"]]
            pre = a.get("pre") or q.get("pre", "")
            if "วิชาสังคมศึกษา" in pre and len(pre) < 60: pre = ""
            if pre and "pre" not in a: pre = "\n".join(join(x) for x in re.split(r"\n(?=จงพิจารณา|“|ที่มา)", pre))
            pre = html.escape(pre).replace("\n", "<br>")
            if a.get("pre_html"): pre = a["pre_html"]
            text = html.escape(text)
            opts = [html.escape(o) for o in opts]
            for u in a.get("u", []):
                if html.escape(u) in text: text = text.replace(html.escape(u), f"<u>{html.escape(u)}</u>", 1)
                elif html.escape(u) in pre: pre = pre.replace(html.escape(u), f"<u>{html.escape(u)}</u>", 1)
                else: print("  underline not found", k, q["no"], u)
            imgs = []
            for im in ([a["img_file"]] if a.get("img_file") else []) + q.get("img", []):
                if im in KEEP_IMG:
                    imgs.append("data:image/png;base64," + base64.b64encode(open("img/" + im, "rb").read()).decode())
            out.append({
                "id": f"{k}-{q['no']}", "subject": "สังคมศึกษา", "school": school, "year": year,
                "no": q["no"], "topic": a["t"], "pre": pre, "q": text, "opts": opts, "img": imgs,
                "ans": a["a"], "exp": a["e"], "why": {int(x): y for x, y in a.get("w", {}).items()},
                "know": a.get("k", ""), "note": a.get("n", ""),
                "src": f"พรีเทส{school} ปี {year} ข้อ {q['no']}",
            })
            assert 1 <= a["a"] <= 4 and all(opts), (k, q["no"])
    json.dump(out, open("social_data.json", "w"), ensure_ascii=False, indent=1)
    tpl = open("template.html").read()
    open("social-quiz.html", "w").write(tpl.replace("/*__DATA__*/[]", json.dumps(out, ensure_ascii=False)))
    from collections import Counter
    print(len(out), Counter(q["school"] for q in out), Counter(q["topic"] for q in out))

if __name__ == "__main__":
    build()
