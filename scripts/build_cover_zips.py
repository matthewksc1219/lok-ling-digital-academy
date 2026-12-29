#!/usr/bin/env python3
# 生成《老友記數碼學堂》新名封面版教材 zip（Release v4.0 用，檔名同 manifest-v3 一致）
# 範圍：軟件14單元(56堂) + 生活主題11單元(44堂) = 100堂；唔包新增10單元(lok-ling-new-*.zip，已喺 v3.0)
# 產出 55 zip：25單元 x (學員包8檔 + 導師包6檔)
#              + 生活主題全套學員44堂(88檔) + 生活主題全套導師44堂(68檔=66+通用包2，同v2.0)
#              + 全套學員100堂(200檔) + 全套導師100堂(152檔)
#              + 通用《導師手冊與義工陪學包》(2檔)
# 生活全套內容即全套100堂包入面嘅生活部分（同一批 entries，唔另外生成）
# 用法: python3 scripts/build_cover_zips.py            # 全部 55 zip
#       python3 scripts/build_cover_zips.py canva scam-drill bigdata-privacy generic  # 抽測子集
#       python3 scripts/build_cover_zips.py --list     # 只驗證登記表/55檔名，唔生成
# 環境變數: COVER_ZIP_OUT（預設 <repo>/cover-zip-out）、COVER_WORK（預設 <repo>/cover-zip-tmp）
import os, sys, json, hashlib, zipfile, base64, subprocess, importlib, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "materials-src")
sys.path.insert(0, os.path.expanduser("~/workspace/.pylibs"))  # 本地抽測用；CI pip 安裝，冇呢個夾都無礙
for _p in (SRC, os.path.join(SRC, "life"), os.path.join(SRC, "teacher-sw"),
           os.path.join(SRC, "teacher-life")):
    sys.path.insert(0, _p)

# 吉祥物 jpg 係 binary，snapshot push 帶唔到；repo 存 .jpg.b64 文字版，欠 jpg 時自動還原（同 build_single_pdfs.py）
def ensure_brand():
    brand = os.path.join(SRC, "brand"); os.makedirs(brand, exist_ok=True)
    for name in ("mascot-wave-circle", "mascot-tablet-circle", "mascot-thumb-circle"):
        jpg = os.path.join(brand, name + ".jpg"); b64 = jpg + ".b64"
        if not os.path.exists(jpg) and os.path.exists(b64):
            with open(b64, encoding="utf-8") as f, open(jpg, "wb") as g:
                g.write(base64.b64decode(f.read()))
            print("restored", jpg, flush=True)
ensure_brand()

OUT = os.environ.get("COVER_ZIP_OUT", os.path.join(ROOT, "cover-zip-out"))
WORK = os.environ.get("COVER_WORK", os.path.join(ROOT, "cover-zip-tmp"))
SW_BASE = os.path.join(WORK, "軟件課程")
LIFE_BASE = os.path.join(WORK, "生活主題教學")
GENERIC_NAME = "導師手冊與義工陪學包"

# (id, 中文名) 次序同 manifest-v3.json 一致；zip 前綴：軟件 lok-ling-、生活 lok-ling-life-
SOFTWARE = [("canva", "Canva"), ("doubao", "豆包"), ("capcut", "剪映CapCut"),
            ("meitu", "美圖秀秀"), ("ganghuatung", "港話通"), ("deepseek", "DeepSeek"),
            ("wechat", "微信"), ("google-photos", "Google相簿"),
            ("scamshield", "防騙視伏App"), ("youtube", "YouTube"),
            ("gov-apps", "智方便與醫健通"), ("payment", "八達通與AlipayHK"),
            ("jimeng", "即夢AI"), ("zoom", "Zoom視像會議")]
LIFE = [("transport", "交通出行"), ("health-tech", "健康科技"),
        ("scam-drill", "防騙實戰演練"), ("password-security", "密碼與帳戶保安"),
        ("accessibility", "無障礙功能"), ("online-shopping", "網購與外賣安全"),
        ("cloud-backup", "雲端備份"), ("media-entertainment", "影音娛樂"),
        ("ai-creation-advanced", "AI創作進階"), ("smart-home", "智能家居入門"),
        ("bigdata-privacy", "大數據與私隱")]

def zip_names():
    names = []
    for prefix, courses in (("lok-ling", SOFTWARE), ("lok-ling-life", LIFE)):
        for cid, _name in courses:
            names += [f"{prefix}-{cid}-student-4-lessons.zip",
                      f"{prefix}-{cid}-teacher-4-lessons.zip"]
    names += ["lok-ling-life-all-student-44-lessons.zip",
              "lok-ling-life-all-teacher-44-lessons.zip",
              "lok-ling-all-student-100-lessons.zip",
              "lok-ling-all-teacher-100-lessons.zip",
              "lok-ling-teacher-volunteer-pack.zip"]
    return names

def load_generators():
    """import 各生成器；BASE 喺 import 時讀 LOKLING_V3_BASE，逐個 set 好先 import。"""
    os.environ["LOKLING_V3_BASE"] = SW_BASE
    import generate as G                    # 軟件模板（materials-src/generate.py）
    import generate_packs as P              # 軟件導師手冊/義工包（teacher-sw/）
    os.environ["LOKLING_V3_BASE"] = LIFE_BASE
    import generate_life as GL              # 生活第一批模板（life/generate_life.py）
    import generate_life2 as L2             # 生活第二批主題表 + 通用導師包（life/）
    import generate_bigdata as B            # 大數據導師/義工包（life/）
    import generate_teacher_life as T       # 生活導師手冊/義工包（teacher-life/）
    from extras import THEMES as LIFE_TEACHER_THEMES
    # 示意圖寫去 WORK，唔好污染 repo materials-src/images
    for gen in (G, GL):
        gen.IMGDIR = os.path.join(WORK, "images"); os.makedirs(gen.IMGDIR, exist_ok=True)
    P.BASE = SW_BASE
    return G, GL, L2, B, P, T, LIFE_TEACHER_THEMES

def unit_specs(G, GL, L2, B):
    """id -> (中文名, section, 生成器, content模組, accent)；覆蓋 25 單元先准行。"""
    specs = {}
    sw_by_name = {n: (m, a) for n, m, a, _ in G.ALL_SOFTWARE}
    for cid, name in SOFTWARE:
        mod, accent = sw_by_name[name]
        specs[cid] = (name, "software", G, mod, accent)
    life1 = {n: (m, a) for n, m, a, _d, _i in GL.TOPICS}
    life2 = {n: (m, a) for n, m, a, _i in L2.THEMES}
    for cid, name in LIFE:
        if name in life1:
            mod, accent = life1[name]; specs[cid] = (name, "life", GL, mod, accent)
        elif name in life2:
            mod, accent = life2[name]; specs[cid] = (name, "life", G, mod, accent)
        elif cid == "bigdata-privacy":
            specs[cid] = (name, "life", GL, "content_bigdata", B.ACCENT)
    assert len(specs) == 25, sorted(specs)
    return specs

def check_registry():
    G, GL, L2, B, P, T, themes = load_generators()
    specs = unit_specs(G, GL, L2, B)
    assert len(P.META) == 14, len(P.META)                       # 軟件導師包 14
    assert {m[0] for m in P.META} == {c for c, _ in SOFTWARE}
    assert len(themes) == 10, len(themes)                      # 生活導師包 10（+大數據專屬=11）
    assert {t["name"] for t in themes} == {n for c, n in LIFE if c != "bigdata-privacy"}
    names = zip_names()
    assert len(names) == 55 and len(set(names)) == 55
    assert {"lok-ling-life-all-student-44-lessons.zip",
            "lok-ling-life-all-teacher-44-lessons.zip"} <= set(names)
    assert not any(n.startswith("lok-ling-new-") for n in names)
    print("REGISTRY OK units=25 zips=55")
    for n in names:
        print(n)
    return G, GL, L2, B, P, T, themes, specs

def build_unit(cid, spec, gens):
    G, GL, L2, B, P, T, themes = gens
    name, section, gen, modname, accent = spec
    base = SW_BASE if section == "software" else LIFE_BASE
    outdir = os.path.join(base, name); os.makedirs(outdir, exist_ok=True)
    lessons = importlib.import_module(modname).LESSONS
    assert len(lessons) == 4, (cid, len(lessons))
    pptxs = []
    for lesson in lessons:
        images = gen.make_images(name, accent, lesson)
        stem = f"{name}-第{lesson['num']}堂-{gen.safe(lesson['title'])}"
        gen.build_notes(name, accent, lesson, images, os.path.join(outdir, stem + "-筆記.pdf"))
        n = gen.build_pptx(name, accent, lesson, images, os.path.join(outdir, stem + "-Slide.pptx"))
        assert n == 9, (stem, n)
        pptxs.append(os.path.join(outdir, stem + "-Slide.pptx"))
        print("made", stem, flush=True)
    # 導師手冊 + 義工陪學包
    if section == "software":
        meta = next(m for m in P.META if m[0] == cid)
        P.build(meta)  # 寫入 P.BASE/<name>/<name>-導師手冊.pdf 同 -義工陪學包.pdf
    elif cid == "bigdata-privacy":
        B.build_teacher(os.path.join(outdir, f"{name}-導師手冊.pdf"))
        B.build_volunteer(os.path.join(outdir, f"{name}-義工陪學包.pdf"))
    else:
        from weasyprint import HTML
        theme = next(t for t in themes if t["name"] == name)
        HTML(string=T.teacher(theme, lessons)).write_pdf(
            os.path.join(outdir, f"{name}-導師手冊.pdf"))
        HTML(string=T.volunteer(theme, lessons)).write_pdf(
            os.path.join(outdir, f"{name}-義工陪學包.pdf"))
    print("made teacher/volunteer", name, flush=True)
    # Slide PPTX -> PDF（LibreOffice；逐單元轉，失敗重試，唔齊就停）
    for _attempt in range(3):
        todo = [p for p in pptxs
                if not (os.path.exists(p[:-5] + ".pdf") and os.path.getsize(p[:-5] + ".pdf") > 10000)]
        if not todo:
            break
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf",
                        "--outdir", outdir] + todo,
                       capture_output=True, text=True, timeout=600)
    for p in pptxs:
        sp = p[:-5] + ".pdf"
        assert os.path.exists(sp) and os.path.getsize(sp) > 10000, sp
    print("converted slide pdfs", name, flush=True)
    return outdir

def build_generic(L2):
    outdir = os.path.join(LIFE_BASE, GENERIC_NAME); os.makedirs(outdir, exist_ok=True)
    L2.build_teacher_pdf(os.path.join(outdir, f"{GENERIC_NAME}-{GENERIC_NAME}.pdf"))
    L2.build_teacher_pptx(os.path.join(outdir, f"{GENERIC_NAME}-{GENERIC_NAME}-Slide.pptx"))
    print("made generic teacher pack", flush=True)
    return outdir

def course_entries(base, name):
    d = os.path.join(base, name)
    files = sorted(os.listdir(d))
    student = [f for f in files if f.endswith("-筆記.pdf") or f.endswith("-Slide.pdf")]
    teacher = [f for f in files if f.endswith("-Slide.pptx")
               or f.endswith("-導師手冊.pdf") or f.endswith("-義工陪學包.pdf")]
    assert len(student) == 8, (name, student)
    assert len(teacher) == 6, (name, teacher)
    return ([(os.path.join(d, f), f"{name}/{f}") for f in student],
            [(os.path.join(d, f), f"{name}/{f}") for f in teacher])

def make_zip(fname, entries):
    path = os.path.join(OUT, fname)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for src, arc in entries:
            assert os.path.getsize(src) > 0, src
            z.write(src, arc)
    with zipfile.ZipFile(path) as z:
        assert len(z.namelist()) == len(entries), (fname, z.namelist())
        assert z.testzip() is None, fname
    info = {"file": fname, "size_bytes": os.path.getsize(path),
            "file_count": len(entries),
            "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
            "url": f"https://github.com/matthewksc1219/lok-ling-digital-academy/releases/download/v4.0/{fname}"}
    print("zip", fname, len(entries), info["size_bytes"], flush=True)
    return info

def main():
    args = sys.argv[1:]
    if args == ["--list"]:
        check_registry(); return
    want = set(args)  # 空 = 全部；子集可用單元 id + generic（抽測，唔出全套包）
    G, GL, L2, B, P, T, themes, specs = check_registry()
    unknown = want - set(specs) - {"generic"}
    assert not unknown, f"unknown unit id: {sorted(unknown)}"
    os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
    gens = (G, GL, L2, B, P, T, themes)
    manifest = {"release": "v4.0", "repo": "matthewksc1219/lok-ling-digital-academy",
                "title_zh": "老友記數碼學堂教材 v4.0 新封面版（軟件56堂＋生活主題44堂）",
                "generated": datetime.date.today().isoformat(),
                "brand": "老友記數碼學堂｜樂樂老師陪你慢慢學，唔使驚",
                "software": [], "life": [], "all": {}}
    all_student, all_teacher = [], []
    life_student, life_teacher = [], []  # 生活11單元部分，同100堂包共用同一批 entries
    for key, courses, base in (("software", SOFTWARE, SW_BASE), ("life", LIFE, LIFE_BASE)):
        prefix = "lok-ling" if key == "software" else "lok-ling-life"
        for cid, name in courses:
            if want and cid not in want:
                continue
            build_unit(cid, specs[cid], gens)
            student, teacher = course_entries(base, name)
            all_student += student; all_teacher += teacher
            if key == "life":
                life_student += student; life_teacher += teacher
            manifest[key].append({
                "id": cid, "name_zh": name, "lessons": 4,
                "student_zip": make_zip(f"{prefix}-{cid}-student-4-lessons.zip", student),
                "teacher_zip": make_zip(f"{prefix}-{cid}-teacher-4-lessons.zip", teacher)})
    generic = []
    if not want or "generic" in want:
        gdir = build_generic(L2)
        generic = [(os.path.join(gdir, f), f"{GENERIC_NAME}/{f}")
                   for f in sorted(os.listdir(gdir))]
        assert len(generic) == 2, generic
        manifest["all"]["generic_teacher_pack"] = make_zip(
            "lok-ling-teacher-volunteer-pack.zip", generic)
    if not want:  # 全套包只喺完整生成時出，避免子集冒充全套
        assert len(all_student) == 200 and len(all_teacher) == 150, \
            (len(all_student), len(all_teacher))
        assert len(life_student) == 88 and len(life_teacher) == 66, \
            (len(life_student), len(life_teacher))  # 生活11單元 x 學員8檔/導師6檔
        manifest["all"]["life_student_zip"] = make_zip(
            "lok-ling-life-all-student-44-lessons.zip", life_student)
        # 導師全套加通用包2檔=68，同 v2.0 同名包及100堂導師包做法一致
        manifest["all"]["life_teacher_zip"] = make_zip(
            "lok-ling-life-all-teacher-44-lessons.zip", life_teacher + generic)
        manifest["all"]["student_zip"] = make_zip(
            "lok-ling-all-student-100-lessons.zip", all_student)
        manifest["all"]["teacher_zip"] = make_zip(
            "lok-ling-all-teacher-100-lessons.zip", all_teacher + generic)
        produced = sorted(f for f in os.listdir(OUT) if f.endswith(".zip"))
        assert produced == sorted(zip_names()), (len(produced), produced)
        print("COVER ZIP TOTAL", len(produced))
    else:
        print("COVER ZIP SUBSET", sorted(f for f in os.listdir(OUT) if f.endswith(".zip")))
    with open(os.path.join(OUT, "manifest-v4.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("MANIFEST", os.path.join(OUT, "manifest-v4.json"), flush=True)

if __name__ == "__main__":
    main()
