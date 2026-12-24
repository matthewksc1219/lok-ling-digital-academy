#!/usr/bin/env python3
# 《老友記數碼學堂》生活主題第11個「大數據與私隱」生成器（自用，唔改同事檔案）
# 沿用 generate_life.py 嘅設計系統函數（藍綠#0E6B62/深#0B4F4A+琥珀#E8A33D+米白、Noto Sans CJK、大字、3幅原創示意圖/堂）
import os, sys, re, zipfile, subprocess, html
sys.path.insert(0, os.path.expanduser("~/workspace/.pylibs"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import generate_life as G
import content_bigdata as C

TOPIC = "大數據與私隱"
ACCENT = "0E6B62"
BASE = os.environ.get("LOKLING_V3_BASE") or os.path.expanduser("~/workspace/goals/goal-14/files/樂齡數碼學堂-生活主題教學")
MASCOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"brand","mascot-tablet-circle.jpg")
MASCOT_VOL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"brand","mascot-thumb-circle.jpg")
OUTDIR = os.path.join(BASE, TOPIC)
os.makedirs(OUTDIR, exist_ok=True)
e = html.escape

CSS = """
@page { size: A4; margin: 16mm 18mm 20mm 18mm;
  @bottom-left { content: "老友記數碼學堂｜大數據與私隱"; font-family: "Noto Sans CJK HK"; font-size: 10.5pt; color: #5A6B67; }
  @bottom-right { content: "第 " counter(page) " 頁"; font-family: "Noto Sans CJK HK"; font-size: 10.5pt; color: #5A6B67; } }
body { font-family: "Noto Sans CJK HK", "Noto Sans TC", sans-serif; color: #173F3A; font-size: 14pt; line-height: 1.65; margin: 0; }
.head { background: #0B4F4A; color: white; border-radius: 6px; padding: 16px 20px 18px;
  display: flex; align-items: center; gap: 18px; }
.head .txt { flex: 1; }
.head img.mascot { width: 30mm; height: 30mm; border-radius: 50%; flex: none; }
.kicker { color: #E8A33D; font-weight: bold; font-size: 14pt; }
h1 { font-size: 28pt; line-height: 1.3; margin: 4px 0 6px; }
.subtitle { color: #FFF3D9; font-size: 15pt; }
h2 { color: #0B4F4A; font-size: 19pt; margin: 22px 0 8px; border-left: 8px solid #0E6B62; padding-left: 12px; page-break-after: avoid; }
h3 { color: #0E6B62; font-size: 16pt; margin: 16px 0 6px; page-break-after: avoid; }
p { margin: 0 0 8px; }
ul { list-style: none; padding: 0; margin: 0 0 8px; }
li { margin-bottom: 6px; padding-left: 6px; }
.mark { color: #0E6B62; font-weight: bold; margin-right: 10px; }
table { width: 100%; border-collapse: collapse; margin: 10px 0 16px; font-size: 13pt; }
th { background: #0E6B62; color: white; padding: 8px 10px; text-align: left; }
td { border: 1px solid #D8CDB2; padding: 8px 10px; vertical-align: top; }
tr:nth-child(even) td { background: #FFF8EC; }
.warn { background: #FFF1D6; border: 1.5px solid #E8A33D; border-radius: 6px; padding: 12px 18px; margin: 10px 0; }
.card { background: #FFF8EC; border: 1.5px solid #0E6B62; border-radius: 6px; padding: 12px 18px; margin: 10px 0; page-break-inside: avoid; }
.foot { border-top: 2px solid #E8A33D; margin-top: 26px; padding-top: 10px; color: #5A6B67; font-size: 12pt; text-align: center; }
.pb { page-break-before: always; }
"""

def lis(items, mark="●"):
    return "".join(f'<li><span class="mark">{mark}</span>{e(t)}</li>' for t in items)

def doc_html(kicker, title, subtitle, body, mascot=None):
    return f"""<!DOCTYPE html><html lang="zh-Hant-HK"><head><meta charset="utf-8"><title>{e(title)}</title><meta name="author" content="老友記數碼學堂"><style>{CSS}</style></head>
<body><div class="head"><div class="txt"><div class="kicker">{e(kicker)}</div><h1>{e(title)}</h1>
<div class="subtitle">{e(subtitle)}</div>
<div class="subtitle" style="color:#E8A33D;font-weight:bold;margin-top:6px">樂樂老師陪你慢慢學，唔使驚</div></div><img class="mascot" src="file://{mascot or MASCOT}"/></div>{body}
<div class="foot">本教材為原創教育內容，唔收集個人資料。健康數據只作參考，唔作醫療建議；異常或唔舒服請搵醫生。功能同資料以官方最新公布為準。</div>
</body></html>"""

TIME_PLAN = [
    ("開場同熱身", "5 分鐘", "回顧上堂/生活提問，講明今日目標同安全界線"),
    ("概念講解", "15 分鐘", "用生活例子講概念，配合示意圖，唔好一次講太多"),
    ("導師示範", "15 分鐘", "投影示範機逐步做，學員只睇唔使跟，講清每步點解"),
    ("學員實操", "25 分鐘", "學員喺自己手機/記錄卡跟住做，義工一對一陪學"),
    ("課堂練習", "10 分鐘", "完成練習題，導師抽問，俾即時回饋"),
    ("重溫同回家任務", "5 分鐘", "讀一次重點重溫，交代回家小任務"),
]

def build_teacher(out):
    from weasyprint import HTML
    b = []
    b.append("<h2>課程總覽</h2>")
    b.append("<p>對象：香港 60 歲以上長者。四堂由生活數據入手，學識檢查手機權限、睇健康趨勢、睇圖表同核實 AI，守住私隱底線。成個單元唔收集個人資料、唔代入密碼、唔作醫療判斷。</p>")
    rows = "".join(f"<tr><td>第{l['num']}堂</td><td>{e(l['title'])}</td><td>{e('；'.join(l['objectives']))}</td></tr>" for l in C.LESSONS)
    b.append(f"<table><tr><th style='width:16%'>堂次</th><th style='width:28%'>堂題</th><th>學習目標</th></tr>{rows}</table>")
    b.append("<h2>每堂時間分配（75 分鐘）</h2>")
    rows = "".join(f"<tr><td>{e(a)}</td><td style='width:18%'>{e(t)}</td><td>{e(d)}</td></tr>" for a, t, d in TIME_PLAN)
    b.append(f"<table><tr><th style='width:24%'>環節</th><th>時間</th><th>做法</th></tr>{rows}</table>")
    b.append("<p>節奏原則：一步一件事，示範完先實操；學員跟唔上就停低重示範，唔好趕進度。實操時間唔好俾講解食咗。</p>")
    b.append('<div class="warn"><h3>全單元安全界線</h3><ul>'
             + lis(["唔收集、唔睇、唔代入學員密碼、驗證碼、證件或帳戶資料；要入密碼，義工擰轉面。",
                    "健康數據只作記錄同參考，唔解讀數值、唔建議改藥停藥；異常或唔舒服，叫學員搵醫生，緊急打 999。",
                    "練習一律用虛構數字同示範機，唔投影學員私人畫面、相片、藥單。",
                    "唔上載學員任何資料俾 AI 或網站示範；敏感資料例子只用講嘅，唔真做。"], "⚠")
             + "</ul></div>")
    for lesson, (script, stuck, answers) in zip(C.LESSONS, C.TEACHER_EXTRAS):
        b.append(f"<h2 class='pb'>第{lesson['num']}堂教案：{e(lesson['title'])}</h2>")
        b.append(f"<p>{e(lesson['subtitle'])}</p>")
        b.append("<h3>學習目標</h3><ul>" + lis(lesson["objectives"]) + "</ul>")
        b.append("<h3>課前準備（導師檢查）</h3><ul>" + lis(lesson["prep"], "☐") + "</ul>")
        b.append("<h3>講稿重點</h3><p>" + e(script) + "</p>")
        b.append("<h3>逐步操作（示範次序）</h3><ul>"
                 + lis([f"{t}：{d}" for t, d in lesson["steps"]], "▸") + "</ul>")
        b.append("<h3>常見卡位同處理</h3>")
        rows = "".join(f"<tr><td style='width:42%'>{e(a)}</td><td>{e(d)}</td></tr>" for a, d in stuck)
        b.append(f"<table><tr><th>卡位</th><th>處理</th></tr>{rows}</table>")
        b.append("<h3>課堂練習</h3><ul>"
                 + lis([f"練習{i}：{t}" for i, t in enumerate(lesson["practice"], 1)], "✎") + "</ul>")
        b.append("<h3>練習答案要點</h3><p>" + e(answers) + "</p>")
        b.append("<h3>安全提醒（課堂要讀出）</h3><ul>" + lis(lesson["safety"], "⚠") + "</ul>")
        b.append(f"<h3>回家小任務</h3><p>{e(lesson['homework'])}</p>")
    b.append("<h2 class='pb'>評估表（每位學員一份，唔記錄敏感資料）</h2>")
    b.append("<p>評估方式：觀察實操同口述回答，唔考試、唔計分排名。達標打 ✓，未達標寫低需要咩支援，下堂跟進。</p>")
    crit = [
        ("第1堂", "講到三個生活數據例子，並講出其中一個嘅來源"),
        ("第1堂", "搵到一個數據嘅更新時間"),
        ("第2堂", "入到設定權限頁，講出位置/相簿/咪高風其中一類邊啲 App 有權限"),
        ("第2堂", "判斷一個權限需唔需要，並完成關閉或改成「使用時先俾」"),
        ("第3堂", "用虛構數字填好記錄（日期、時間、數字、感受）"),
        ("第3堂", "講得出睇趨勢唔睇單日，異常唔舒服搵醫生"),
        ("第4堂", "睇圖表講到標題、單位、走勢"),
        ("第4堂", "講得出 AI 要核實，同至少三樣唔可以上載嘅敏感資料"),
    ]
    rows = "".join(f"<tr><td style='width:14%'>{e(a)}</td><td>{e(d)}</td><td style='width:14%'>☐ 達標</td><td style='width:26%'>支援需要：</td></tr>" for a, d in crit)
    b.append(f"<table><tr><th>堂次</th><th>評估項目</th><th>結果</th><th>備註</th></tr>{rows}</table>")
    b.append("<h2>結業準則</h2><ul>" + lis([
        "出席至少三堂（缺席一堂可補做該堂練習達標）。",
        "評估表八項入面至少六項達標，包括第2堂權限實操同第4堂私隱底線兩項必達。",
        "結業實作：喺自己手機檢查一類權限並作出合理調整，口述「睇趨勢、查官方、唔上載敏感資料」三句守則。",
        "未達標唔係唔合格，安排義工陪學補練，唔好俾學員壓力；健康同私隱界線永遠行先。",
    ], "✓") + "</ul>")
    HTML(string=doc_html("老友記數碼學堂｜大數據與私隱", "導師手冊",
                         "4堂教案、時間分配、講稿重點、常見卡位、練習答案、評估表、結業準則",
                         "".join(b))).write_pdf(out)

ENCOURAGE = [
    "慢慢嚟，唔使急，我陪住你一步一步做。",
    "做到呢度已經好叻，好多人第一步都未踏出。",
    "撳錯唔緊要，返轉頭就得，部機唔會壞。",
    "你問得好，呢個位好多人都會卡住。",
    "唔使同隔籬比，你用自己節奏就最好。",
    "今日學識一樣嘢，已經係好大進步。",
    "唔肯定就停低問，停低唔係慢，係穩陣。",
    "你保護到自己私隱，已經做得好啱。",
]

def build_volunteer(out):
    from weasyprint import HTML
    b = []
    b.append("<h2>義工角色</h2><p>你係陪學員慢慢行嘅同行者，唔係代佢做嘅人。指位置、讀步驟、俾鼓勵，等學員自己撳、自己決定。學員做到，功勞係佢嘅。</p>")
    b.append('<div class="warn"><h3>安全界線（必須守）</h3><ul>' + lis([
        "唔代入密碼、驗證碼：學員入密碼時擰轉面，唔睇唔問唔記低。",
        "唔掂健康判斷：唔解讀血壓步數正唔正常，唔建議改藥停藥；有疑問叫佢問醫護，唔舒服即刻通知導師求醫。",
        "唔影唔傳學員畫面、相片、記錄；唔將學員資料上載俾 AI 或任何網站。",
        "唔代學員關閉重要 App（銀行、醫健通）權限；唔肯定就停低問導師。",
        "學員講出私人資料，溫和提醒唔使講，唔追問、唔記錄、唔轉述俾其他人。",
    ], "⚠") + "</ul></div>")
    b.append("<h2>陪學檢查清單（每堂開課前）</h2><ul>" + lis([
        "學員手機叉夠電、字體大小啱佢睇",
        "筆記同記錄卡派好，紙筆齊全",
        "知今日堂題同三個學習目標",
        "記住今日安全界線（密碼、健康判斷、私隱）",
        "坐喺學員旁邊，唔好搶手機，手指指位置就好",
    ], "☐") + "</ul>")
    for lesson in C.LESSONS:
        b.append(f"<h2 class='pb'>步驟卡｜第{lesson['num']}堂：{e(lesson['title'])}</h2>")
        b.append("<p>陪學時逐格讀出嚟，學員做完一步先讀下一步。卡住就睇下面「卡住點算」。</p>")
        rows = "".join(f"<tr><td style='width:10%'>{i}</td><td style='width:26%'><b>{e(t)}</b></td><td>{e(d)}</td><td style='width:12%'>☐ 完成</td></tr>"
                       for i, (t, d) in enumerate(lesson["steps"], 1))
        b.append(f"<table><tr><th>步</th><th>做咩</th><th>點做</th><th>剔格</th></tr>{rows}</table>")
        b.append("<h3>卡住點算</h3><ul>" + lis([
            "搵唔到按鈕：放大畫面慢慢碌，或者喺設定搜尋關鍵字；唔好亂撳。",
            "學員心急想跳步：讀返今步目標，做完先下一步，講句鼓勵說話。",
            "涉及密碼/健康判斷/重要 App：即刻停低，交俾導師處理。",
        ], "▸") + "</ul>")
        b.append("<h3>今日練習（陪佢完成）</h3><ul>"
                 + lis([f"練習{i}：{t}" for i, t in enumerate(lesson["practice"], 1)], "✎") + "</ul>")
    b.append("<h2 class='pb'>鼓勵說話（隨時用）</h2><ul>" + lis(ENCOURAGE, "♥") + "</ul>")
    b.append("<p>講嘢原則：讚具體行動（「你啱啱自己搵到權限頁，好叻」），唔好用「咁簡單都唔識」呢類說話；學員慢唔係問題，趕先係問題。</p>")
    b.append("<h2>學員進度表（每位學員一張，唔寫敏感資料）</h2>")
    b.append("<p>只記堂次同完成情況，唔寫密碼、健康數字、證件或聯絡資料。學員稱呼可用佢同意嘅暱稱。</p>")
    rows = "".join(f"<tr><td>第{l['num']}堂 {e(l['title'])}</td><td style='width:16%'>☐ 出席</td><td style='width:20%'>☐ 練習完成</td><td style='width:30%'>需要支援：</td></tr>" for l in C.LESSONS)
    b.append(f"<table><tr><th>堂次</th><th>出席</th><th>練習</th><th>備註</th></tr>{rows}</table>")
    b.append("<ul>" + lis([
        "結業實作：☐ 檢查一類權限並合理調整　☐ 口述三句守則（睇趨勢、查官方、唔上載敏感資料）",
        "回家任務跟進：每堂開頭問一句上次任務做成點，做到就讚，未做唔好責備，陪佢補做。",
    ], "☐") + "</ul>")
    HTML(string=doc_html("老友記數碼學堂｜大數據與私隱", "義工陪學包",
                         "步驟卡、檢查清單、鼓勵說話、安全界線、進度表",
                         "".join(b), mascot=MASCOT_VOL)).write_pdf(out)

def safe(s):
    return re.sub(r'[\\/:*?"<>|／、：；，\s]+', "-", s).strip("-")

def main():
    files, pptxs = [], []
    for lesson in C.LESSONS:
        images = G.make_images(TOPIC, ACCENT, lesson)
        stem = f"{TOPIC}-第{lesson['num']}堂-{safe(lesson['title'])}"
        notes = os.path.join(OUTDIR, stem + "-筆記.pdf")
        pptx = os.path.join(OUTDIR, stem + "-Slide.pptx")
        G.build_notes(TOPIC, ACCENT, lesson, images, notes)
        G.build_pptx(TOPIC, ACCENT, lesson, images, pptx)
        pptxs.append(pptx); files += [notes, pptx]
        print("made", stem, flush=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUTDIR] + pptxs,
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    slide_pdfs = [p[:-5] + ".pdf" for p in pptxs]
    for sp in slide_pdfs:
        assert os.path.exists(sp), sp
    files += slide_pdfs
    teacher = os.path.join(OUTDIR, f"{TOPIC}-導師手冊.pdf")
    volunteer = os.path.join(OUTDIR, f"{TOPIC}-義工陪學包.pdf")
    build_teacher(teacher); build_volunteer(volunteer)
    files += [teacher, volunteer]
    files.sort()
    assert len(files) == 14, len(files)
    for zip_name in [f"{TOPIC}-4堂教材.zip", "lok-ling-life-bigdata-privacy-4-lessons.zip"]:
        zp = os.path.join(BASE, zip_name)
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for fp in files:
                z.write(fp, os.path.relpath(fp, BASE))
        print("zip", zip_name, len(files), flush=True)
    print("TOTAL FILES", len(files))
    for f in files:
        print(os.path.basename(f), os.path.getsize(f))

if __name__ == "__main__":
    main()
    print("BIGDATA DONE")
