#!/usr/bin/env python3
# 《老友記數碼學堂》新增10單元教材生成器
# 複用生活主題模板（generate_life.py / teacher-packs-life/generate.py），換新名+樂樂老師封面
import os, sys, re, json, zipfile, hashlib, importlib, subprocess
sys.path.insert(0, os.path.expanduser("~/workspace/.pylibs"))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
GOAL = os.path.expanduser("~/workspace/goals/goal-14")
BASE = os.path.join(GOAL, "files/老友記數碼學堂-新增課程")
RELEASE = os.path.join(GOAL, "hidden_files/deploy/release-assets-v3")
MASCOT = os.path.join(GOAL, "hidden_files/brand-v3/mascot-wave-circle.png")
MASCOT_TABLET = os.path.join(GOAL, "hidden_files/brand-v3/mascot-tablet-circle.png")
os.makedirs(BASE, exist_ok=True); os.makedirs(RELEASE, exist_ok=True)

UNITS = [  # (name, id, accent, desc, batch)
    ("手機攝影與修圖", "photo-editing", "D35400", "影相基本功、人像風景、簡單修圖、分享備份", 1),
    ("電子錢包進階", "e-wallet-advanced", "1E8449", "PayMe、轉數快、繳費靈、限額與防騙核實", 1),
    ("網上預約與排隊", "online-booking", "2471A3", "醫院覆診、政府服務、圖書館、康文署場地", 1),
    ("社交媒體安全", "social-media-safety", "7D3C98", "Facebook/Instagram私隱、假帳戶、被盜處理", 1),
    ("AI助手實戰", "ai-assistant-practice", "2E86C1", "查資料、寫祝福、翻譯、行程與核實答案", 1),
    ("串流影音進階", "streaming-advanced", "B03A2E", "串流平台、字幕語言、家長控制、投影慳數據", 2),
    ("電子閱讀與有聲書", "e-reading-audiobooks", "117A65", "圖書館電子書、有聲書、護眼、借閱版權", 2),
    ("旅行科技", "travel-tech", "CA6F1E", "格價、電子登機證、翻譯離線地圖、上網防騙", 2),
    ("家居安全科技", "home-safety-tech", "616A6B", "智能門鈴、跌倒偵測、緊急求助、私隱安裝", 2),
    ("數碼遺產與重要文件", "digital-legacy", "6E5100", "文件整理、備份、家人共享、身後安排概念", 2),
]

def load_lesson_template():
    src = open(os.path.join(GOAL, "hidden_files/life-topics/generate_life.py"), encoding="utf-8").read()
    src = src.split("# ---- 主流程")[0]
    src = re.sub(r'^BASE = .*$', f'BASE = {BASE!r}', src, flags=re.M)
    src = re.sub(r'^IMGDIR = .*$', f'IMGDIR = {os.path.join(HERE, "images")!r}', src, flags=re.M)
    ns = {"__file__": os.path.join(HERE, "generate_new_units.py"), "__name__": "lesson_template"}
    exec(compile(src, "lesson_template", "exec"), ns)
    return ns

def load_teacher_template():
    src = open(os.path.join(GOAL, "hidden_files/teacher-packs-life/generate.py"), encoding="utf-8").read()
    src = src.split("def main():")[0]
    src = src.replace("from extras import THEMES\n", "")
    src = re.sub(r'^BASE = .*$', f'BASE = {BASE!r}', src, flags=re.M)
    ns = {"__file__": os.path.join(HERE, "generate_new_units.py"), "__name__": "teacher_template"}
    exec(compile(src, "teacher_template", "exec"), ns)
    return ns

def safe(s):
    return re.sub(r'[\\/:*?"<>|／、：；，\s]+', "-", s).strip("-")

def make_zip(zip_path, file_paths, arc_base=BASE):
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for fp in file_paths:
            z.write(fp, os.path.relpath(fp, arc_base))
    print("zip", os.path.basename(zip_path), len(file_paths),
          round(os.path.getsize(zip_path)/1048576, 2), "MiB", flush=True)
    return zip_path

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

def main():
    batch_filter = int(sys.argv[1]) if len(sys.argv) > 1 else 0  # 0=all,1,2
    lt = load_lesson_template(); tt = load_teacher_template()
    from weasyprint import HTML
    manifest = {"brand": "老友記數碼學堂", "release_tag_suggested": "v3.0", "units": []}
    batch_student, batch_teacher = {1: [], 2: []}, {1: [], 2: []}
    for name, uid, accent, desc, batch in UNITS:
        if batch_filter and batch != batch_filter:
            continue
        mod = importlib.import_module(f"content_{uid.replace('-', '_')}")
        theme = importlib.import_module(f"extras_{uid.replace('-', '_')}").THEME
        lessons = mod.LESSONS
        assert len(lessons) == 4 and len(theme["lessons"]) == 4, name
        outdir = os.path.join(BASE, name); os.makedirs(outdir, exist_ok=True)
        student, pptxs = [], []
        for lesson in lessons:
            images = lt["make_images"](name, accent, lesson)
            stem = f"{name}-第{lesson['num']}堂-{safe(lesson['title'])}"
            notes = os.path.join(outdir, stem + "-筆記.pdf")
            pptx = os.path.join(outdir, stem + "-Slide.pptx")
            lt["build_notes"](name, accent, lesson, images, notes)
            lt["build_pptx"](name, accent, lesson, images, pptx)
            pptxs.append(pptx); student.append(notes)
            print("made", stem, flush=True)
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf",
                        "--outdir", outdir] + pptxs, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        slide_pdfs = [p[:-5] + ".pdf" for p in pptxs]
        for sp in slide_pdfs: assert os.path.exists(sp), sp
        student = sorted(student + slide_pdfs)
        # 導師手冊+義工陪學包
        t_pdf = os.path.join(outdir, f"{name}-導師手冊.pdf")
        v_pdf = os.path.join(outdir, f"{name}-義工陪學包.pdf")
        HTML(string=tt["teacher"](theme, lessons)).write_pdf(t_pdf)
        HTML(string=tt["volunteer"](theme, lessons)).write_pdf(v_pdf)
        teacher = sorted([t_pdf, v_pdf] + pptxs)
        # 打包：本地中文名 + Release英文名（學員/導師分包，跟v2慣例）
        z_student = make_zip(os.path.join(BASE, f"{name}-學員包-4堂.zip"), student)
        z_teacher = make_zip(os.path.join(BASE, f"{name}-導師包-4堂.zip"), teacher)
        r_student = make_zip(os.path.join(RELEASE, f"lok-ling-new-{uid}-student-4-lessons.zip"), student)
        r_teacher = make_zip(os.path.join(RELEASE, f"lok-ling-new-{uid}-teacher-4-lessons.zip"), teacher)
        batch_student[batch] += student; batch_teacher[batch] += teacher
        manifest["units"].append({
            "id": uid, "name": name, "batch": batch, "desc": desc, "accent": accent,
            "lessons": [{"num": l["num"], "title": l["title"], "subtitle": l["subtitle"]} for l in lessons],
            "student_zip": os.path.basename(r_student), "teacher_zip": os.path.basename(r_teacher),
            "student_zip_bytes": os.path.getsize(r_student), "teacher_zip_bytes": os.path.getsize(r_teacher),
            "student_zip_sha256": sha256(r_student), "teacher_zip_sha256": sha256(r_teacher),
            "student_files": [os.path.relpath(p, BASE) for p in student],
            "teacher_files": [os.path.relpath(p, BASE) for p in teacher],
            "url_student": f"https://github.com/matthewksc1219/lok-ling-digital-academy/releases/download/v3.0/{os.path.basename(r_student)}",
            "url_teacher": f"https://github.com/matthewksc1219/lok-ling-digital-academy/releases/download/v3.0/{os.path.basename(r_teacher)}",
        })
        print("unit done", name, flush=True)
    # 批次+全套包（只喺跑全部或該批次時）
    for batch in (1, 2):
        if batch_student[batch]:
            make_zip(os.path.join(RELEASE, f"lok-ling-new-batch{batch}-student-20-lessons.zip"), batch_student[batch])
            make_zip(os.path.join(RELEASE, f"lok-ling-new-batch{batch}-teacher-20-lessons.zip"), batch_teacher[batch])
    if not batch_filter:
        all_s = batch_student[1] + batch_student[2]; all_t = batch_teacher[1] + batch_teacher[2]
        make_zip(os.path.join(BASE, "新增10單元40堂-學員全套.zip"), all_s)
        make_zip(os.path.join(BASE, "新增10單元40堂-導師全套.zip"), all_t)
        make_zip(os.path.join(RELEASE, "lok-ling-new-all-student-40-lessons.zip"), all_s)
        make_zip(os.path.join(RELEASE, "lok-ling-new-all-teacher-40-lessons.zip"), all_t)
        with open(os.path.join(HERE, "new-units-manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        print("manifest written", len(manifest["units"]), "units")
    print("ALL DONE")

if __name__ == "__main__":
    main()
