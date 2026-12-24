#!/usr/bin/env python3
# 老友記數碼學堂 生活主題教學第二批（主題6-10）+ 導師手冊/義工陪學包 生成器
# 沿用 software-courses/generate.py 設計系統（import 其 build_pptx/build_notes/make_images），唔改現有內容。
import os, sys, re, zipfile, shutil, subprocess, importlib, html as _h
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/workspace/.pylibs"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import generate as G  # 現有設計系統
G.IMGDIR = os.path.join(HERE, "images_life2")
os.makedirs(G.IMGDIR, exist_ok=True)

BASE = os.environ.get("LOKLING_V3_BASE") or os.path.expanduser("~/workspace/goals/goal-14/files/樂齡數碼學堂-生活主題教學")
MASCOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"brand","mascot-tablet-circle.jpg")
# (主題名, content模組, accent, 英文id)
THEMES = [
    ("網購與外賣安全", "content_life06_shopping", "D35400", "online-shopping"),
    ("雲端備份", "content_life07_cloud", "2471A3", "cloud-backup"),
    ("影音娛樂", "content_life08_media", "7D3C98", "media-entertainment"),
    ("AI創作進階", "content_life09_ai", "117A65", "ai-creation-advanced"),
    ("智能家居入門", "content_life10_smart", "B7791F", "smart-home"),
]
TEACHER_DIRNAME = "導師手冊與義工陪學包"
TEACHER_ID = "teacher-volunteer-pack"

def safe(s):
    return re.sub(r'[\\/:*?"<>|／、：；，\s]+', "-", s).strip("-")

def validate(modname, lessons):
    assert len(lessons) == 4, (modname, len(lessons))
    for L in lessons:
        assert len(L["objectives"]) == 3 and len(L["prep"]) == 3 and len(L["concept"]) == 4, L["title"]
        assert len(L["steps"]) == 8 and all(len(s) == 2 for s in L["steps"]), L["title"]
        assert len(L["practice"]) == 3 and len(L["faq"]) == 3 and len(L["safety"]) == 3, L["title"]
        assert len(L["recap"]) == 3 and len(L["image_captions"]) == 3 and len(L["diagram_labels"]) == 3, L["title"]
        for k in ("title", "subtitle", "concept_title", "homework"):
            assert L[k].strip(), (L["title"], k)

# ---------- 導師包 PDF ----------
def build_teacher_pdf(out):
    import content_teacher as T
    from weasyprint import HTML
    e = _h.escape
    css = """
@page { size: A4; margin: 16mm 18mm 20mm 18mm;
  @bottom-left { content: "老友記數碼學堂｜導師手冊與義工陪學包";
    font-family: "Noto Sans CJK HK"; font-size: 10.5pt; color: #5A6B67; }
  @bottom-right { content: "第 " counter(page) " 頁";
    font-family: "Noto Sans CJK HK"; font-size: 10.5pt; color: #5A6B67; } }
@page cert { size: A4 landscape; margin: 12mm; @bottom-left { content: none; } @bottom-right { content: none; } }
body { font-family: "Noto Sans CJK HK", "Noto Sans TC", sans-serif; color: #173F3A;
  font-size: 14.5pt; line-height: 1.65; margin: 0; }
.head { background: #0B4F4A; color: white; border-radius: 6px; padding: 20px 24px 22px;
  display: flex; align-items: center; gap: 18px; }
.head .txt { flex: 1; }
.head img.mascot { width: 32mm; height: 32mm; border-radius: 50%; flex: none; }
.kicker { color: #E8A33D; font-weight: bold; font-size: 14pt; }
h1 { font-size: 30pt; line-height: 1.3; margin: 4px 0 6px; }
.subtitle { color: #FFF3D9; font-size: 15.5pt; }
h2 { color: #0B4F4A; font-size: 21pt; margin: 26px 0 10px; border-left: 8px solid #0E6B62;
  padding-left: 12px; page-break-after: avoid; }
h3 { color: #0B4F4A; font-size: 17pt; margin: 18px 0 6px; page-break-after: avoid; }
p { margin: 0 0 8px; }
ul { list-style: none; padding: 0; margin: 0 0 8px; }
li { margin-bottom: 7px; padding-left: 6px; }
.mark { color: #0E6B62; font-weight: bold; margin-right: 10px; }
table { border-collapse: collapse; width: 100%; margin: 10px 0 16px; font-size: 13.5pt; line-height: 1.55; }
th { background: #0B4F4A; color: white; padding: 9px 11px; text-align: left; font-size: 14pt; }
td { border: 1px solid #E5DCC8; padding: 9px 11px; vertical-align: top; }
tr:nth-child(even) td { background: #FFF8EC; }
.warn { background: #FFF1D6; border: 1.5px solid #E8A33D; border-radius: 6px; padding: 12px 18px; margin: 12px 0; }
.card { background: #FFF8EC; border: 1.5px solid #E8A33D; border-radius: 6px; padding: 12px 18px; margin: 12px 0; page-break-inside: avoid; }
.foot { border-top: 2px solid #E8A33D; margin-top: 26px; padding-top: 10px;
  color: #5A6B67; font-size: 12pt; text-align: center; }
.pagebreak { page-break-before: always; }
.cert { page: cert; border: 6px double #E8A33D; border-radius: 10px; padding: 34px 44px; text-align: center;
  background: #FFF8EC; }
.cert .school { color: #0E6B62; font-weight: bold; font-size: 18pt; letter-spacing: 4px; }
.cert h1 { color: #0B4F4A; font-size: 40pt; margin: 14px 0; }
.cert .name { font-size: 26pt; border-bottom: 2px solid #0B4F4A; display: inline-block;
  min-width: 320px; padding: 4px 30px; margin: 12px 0; }
.cert p { font-size: 16pt; }
.cert .row { display: flex; justify-content: space-between; margin-top: 40px; font-size: 14pt; color: #5A6B67; }
.write-line { border-bottom: 1.5px solid #5A6B67; display: inline-block; min-width: 180px; }
"""
    def lis(items, mark="●"):
        return "".join(f'<li><span class="mark">{mark}</span>{e(t)}</li>' for t in items)
    principles = "".join(f'<div class="card"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in T.PRINCIPLES)
    cats = ""
    for name, ex, teach, demo, practice, note in T.CATEGORIES:
        cats += (f"<h3>{e(name)}（例：{e(ex)}）</h3><table>"
                 f"<tr><th style='width:22%'>教法重點</th><td>{e(teach)}</td></tr>"
                 f"<tr><th>示範方式</th><td>{e(demo)}</td></tr>"
                 f"<tr><th>練習設計</th><td>{e(practice)}</td></tr>"
                 f"<tr><th>特別注意</th><td>{e(note)}</td></tr></table>")
    stuck = "".join(f"<tr><td><b>{e(a)}</b></td><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in T.STUCK)
    def rhythm(rows):
        return "".join(f"<tr><td>{e(a)}</td><td><b>{e(b)}</b></td><td>{e(c)}</td></tr>" for a, b, c in rows)
    assess_head = "".join(f"<th>{e(x)}</th>" for x in T.ASSESS_LEVELS)
    assess_rows = "".join(
        f"<tr><td>{i}. {e(t)}</td>" + "".join("<td style='text-align:center;font-size:17pt'>☐</td>" for _ in T.ASSESS_LEVELS) + "</tr>"
        for i, t in enumerate(T.ASSESS_ITEMS, 1))
    incident = "".join(f"<tr><td><b>{e(a)}</b></td><td>{e(b)}</td></tr>" for a, b in T.INCIDENT)
    doc = f"""<!DOCTYPE html><html lang="zh-Hant-HK"><head><meta charset="utf-8"><title>導師手冊與義工陪學包</title><meta name="author" content="老友記數碼學堂"><style>{css}</style></head><body>
<div class="head"><div class="txt"><div class="kicker">老友記數碼學堂｜導師與義工專用</div>
<h1>{e(T.TITLE)}</h1><div class="subtitle">{e(T.SUBTITLE)}</div>
<div class="subtitle" style="color:#E8A33D;font-weight:bold;margin-top:6px">樂樂老師陪你慢慢學，唔使驚</div></div><img class="mascot" src="file://{MASCOT}"/></div>
<p style="margin-top:16px">本手冊配合《老友記數碼學堂》生活主題教學同軟件課程使用，對象為香港 60 歲以上長者。
內容包括：教學原則、每類課程點教、長者常見卡位同應對、課堂節奏、義工陪學守則、
評估表模板同結業證書模板。評估只用暱稱或編號，唔收集學員個人資料。</p>
<h2>一、教學原則</h2>{principles}
<h2 class="pagebreak">二、每類課程點教</h2>{cats}
<h2 class="pagebreak">三、長者常見卡位同應對</h2>
<table><tr><th style="width:24%">卡位</th><th style="width:24%">可能原因</th><th>應對講法／做法</th></tr>{stuck}</table>
<h2>四、課堂節奏</h2>
<h3>90 分鐘課堂（建議）</h3>
<table><tr><th style="width:18%">時間</th><th style="width:24%">環節</th><th>做咩</th></tr>{rhythm(T.RHYTHM_90)}</table>
<h3>60 分鐘課堂（精簡版）</h3>
<table><tr><th style="width:18%">時間</th><th style="width:24%">環節</th><th>做咩</th></tr>{rhythm(T.RHYTHM_60)}</table>
<h2>五、義工陪學守則</h2>
<h3>應該做</h3><ul>{lis(T.VOLUNTEER_DO, '✓')}</ul>
<div class="warn"><h3 style="margin-top:0">唔應該做</h3><ul>{lis(T.VOLUNTEER_DONT, '⚠')}</ul></div>
<h2>六、突發情況應對</h2>
<table><tr><th style="width:32%">情況</th><th>應對</th></tr>{incident}</table>
<h2 class="pagebreak">七、評估表模板（可影印）</h2>
<p>學員暱稱／編號：<span class="write-line">&nbsp;</span>　課程／主題：<span class="write-line">&nbsp;</span></p>
<p>堂次：第 <span class="write-line" style="min-width:60px">&nbsp;</span> 堂　日期：<span class="write-line">&nbsp;</span>　導師／義工：<span class="write-line">&nbsp;</span></p>
<table><tr><th>評估項目</th>{assess_head}</tr>{assess_rows}</table>
<p>導師備註（邊度需要多啲支援）：</p>
<p style="border-bottom:1.5px solid #5A6B67;height:34px"></p>
<p style="border-bottom:1.5px solid #5A6B67;height:34px"></p>
<p>下一步建議：☐ 跟進度　☐ 多啲陪學　☐ 重溫上一堂　☐ 俾多啲挑戰練習</p>
<div class="warn">評估表只記暱稱或編號，唔好寫身份證號碼、電話、地址等個人資料；填好收好，唔好公開張貼。</div>
<h2>八、課前課後清單</h2>
<h3>課前</h3><ul>{lis(T.CHECKLIST_BEFORE, '☐')}</ul>
<h3>課後</h3><ul>{lis(T.CHECKLIST_AFTER, '☐')}</ul>
<div class="cert">
<div class="school">老 友 記 數 碼 學 堂</div>
<h1>結業證書</h1>
<p>茲證明</p>
<div class="name">（學員姓名／暱稱）</div>
<p>已完成《老友記數碼學堂》<span class="write-line">&nbsp;</span> 課程，<br>
學習認真，勇於嘗試，特頒此證，以資鼓勵。</p>
<p style="color:#0E6B62;font-weight:bold">慢慢學，唔使驚——你做到嘅！</p>
<div class="row"><span>日期：＿＿＿＿年＿＿月＿＿日</span><span>導師簽署：＿＿＿＿＿＿＿＿</span><span>機構蓋章：</span></div>
</div>
<div class="foot">本手冊為教育用途，原創內容。軟件畫面同功能以官方最新版本為準；唔好將密碼、驗證碼、身份證號碼俾任何人。</div>
</body></html>"""
    HTML(string=doc).write_pdf(out)

# ---------- 導師包 PPTX ----------
def build_teacher_pptx(out):
    import content_teacher as T
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.enum.shapes import MSO_SHAPE
    accent = G.TEAL
    prs = Presentation(); prs.slide_width = Inches(13.33); prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    n = [0]
    fake_lesson = {"num": "", "title": T.TITLE}
    def new():
        n[0] += 1
        s = prs.slides.add_slide(blank); G.slide_bg(s)
        G.add_shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 13.33, 0.16, fill=accent)
        G.add_text(s, 0.55, 7.02, 9.5, 0.4, [f"老友記數碼學堂｜{T.TITLE}"], size=14, color=G.GREY)
        G.add_text(s, 12.3, 7.02, 0.5, 0.4, [str(n[0])], size=14, color=G.GREY, align=PP_ALIGN.RIGHT)
        return s
    # 封面
    s = new()
    G.add_shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 13.33, 7.5, fill=G.DEEP)
    G.add_shape(s, MSO_SHAPE.RECTANGLE, 0, 6.9, 13.33, 0.6, fill=G.AMBER)
    G.add_text(s, 0.9, 0.9, 9.2, 0.6, ["老友記數碼學堂｜導師與義工專用"], size=24, bold=True, color=G.AMBER)
    G.add_text(s, 0.9, 1.9, 9.2, 1.8, [T.TITLE], size=54, bold=True, color=G.WHITE)
    G.add_text(s, 0.9, 3.9, 8.8, 1.2, [T.SUBTITLE], size=30, color=G.CREAM)
    G.add_text(s, 0.9, 5.3, 8.8, 0.8, ["點教・點陪・點應對卡位・評估表・結業證書"], size=26, bold=True, color=G.AMBER)
    s.shapes.add_picture(MASCOT, Inches(10.05), Inches(1.55), width=Inches(2.75), height=Inches(2.75))
    G.add_text(s, 10.05, 4.38, 2.75, 0.4, ["樂樂老師"], size=16, bold=True, color=G.AMBER, align=PP_ALIGN.CENTER)
    G.add_text(s, 0.9, 7.02, 11.0, 0.4, ["樂樂老師陪你慢慢學，唔使驚"], size=18, bold=True, color=G.INK)
    # 原則（兩版，每版3項）
    for ci in range(2):
        s = new(); G.page_title(s, accent, "教學原則", "記住呢幾樣" if ci == 0 else "記住呢幾樣（續）")
        y = 1.95
        for t, d in T.PRINCIPLES[ci*3:(ci+1)*3]:
            G.add_text(s, 0.95, y, 11.4, 1.5,
                       [[(t + "：", 28, True, G.DEEP), (d, 24, False, G.INK)]], line_spacing=1.18)
            y += 1.62
    # 每類點教（每類一版）
    for name, ex, teach, demo, practice, note in T.CATEGORIES:
        s = new(); G.page_title(s, accent, "每類課程點教", f"{name}")
        G.add_text(s, 0.95, 1.8, 11.4, 0.6, [[("例：", 24, True, accent), (ex, 24, False, G.GREY)]])
        rows = [("教法重點", teach), ("示範方式", demo), ("練習設計", practice), ("特別注意", note)]
        y = 2.5
        for k, v in rows:
            G.add_text(s, 0.95, y, 11.4, 1.1,
                       [[(k + "：", 25, True, G.DEEP), (v, 23, False, G.INK)]], line_spacing=1.15)
            y += 1.12
    # 卡位（4版，每版3個）
    for ci in range(4):
        s = new(); G.page_title(s, accent, "常見卡位同應對", f"學員卡住點算（{ci+1}）")
        y = 1.9
        for a, b, c in T.STUCK[ci*3:(ci+1)*3]:
            G.add_text(s, 0.95, y, 11.4, 1.55,
                       [[(a + "：", 26, True, G.DEEP), (c, 22, False, G.INK)]], line_spacing=1.15)
            y += 1.66
    # 節奏
    for title, rows in [("90 分鐘課堂節奏", T.RHYTHM_90), ("60 分鐘課堂節奏", T.RHYTHM_60)]:
        s = new(); G.page_title(s, accent, "課堂節奏", title)
        y = 1.9
        for a, b, c in rows:
            G.add_text(s, 0.95, y, 11.4, 0.85,
                       [[(a + " ", 23, True, accent), (b + "：", 24, True, G.DEEP), (c, 22, False, G.INK)]],
                       line_spacing=1.12)
            y += 0.82
    # 義工守則
    s = new(); G.page_title(s, accent, "義工陪學守則", "應該做")
    G.add_text(s, 0.95, 1.95, 11.4, 4.8, G.bullets(T.VOLUNTEER_DO, 26, mark="✓ ", mark_color=G.TEAL), space_after=16)
    s = new(); G.page_title(s, accent, "義工陪學守則", "唔應該做")
    G.add_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.85, 1.9, 11.65, 4.7, fill="FFF1D6", line=G.AMBER)
    G.add_text(s, 1.3, 2.2, 10.8, 4.2, G.bullets(T.VOLUNTEER_DONT, 26, mark="⚠ ", mark_color="B26A00"), space_after=15)
    # 突發
    s = new(); G.page_title(s, accent, "突發情況", "冷靜應對")
    y = 1.9
    for a, b in T.INCIDENT:
        G.add_text(s, 0.95, y, 11.4, 0.95,
                   [[(a + "：", 24, True, G.DEEP), (b, 22, False, G.INK)]], line_spacing=1.12)
        y += 0.98
    # 評估表模板
    s = new(); G.page_title(s, accent, "評估表模板", "只記暱稱，唔收個人資料")
    G.add_text(s, 0.95, 1.8, 11.4, 0.6, ["學員暱稱／編號：＿＿＿＿　課程：＿＿＿＿　第＿＿堂　日期：＿＿＿＿"], size=23, color=G.INK)
    y = 2.55
    for i, t in enumerate(T.ASSESS_ITEMS, 1):
        G.add_text(s, 0.95, y, 11.4, 0.6,
                   [[(f"{i}. {t}　", 23, False, G.INK), ("☐做到 ☐少少 ☐未做到 ☐未觀察", 21, False, G.GREY)]])
        y += 0.62
    G.add_text(s, 0.95, y + 0.15, 11.4, 0.6, ["下一步：☐跟進度　☐多啲陪學　☐重溫上一堂　☐多啲挑戰"], size=23, bold=True, color=G.DEEP)
    # 清單
    s = new(); G.page_title(s, accent, "課前課後清單", "唔好漏")
    G.add_text(s, 0.95, 1.9, 5.6, 4.8,
               [[("課前", 27, True, accent)]] + G.bullets(T.CHECKLIST_BEFORE, 21, mark="☐ "), space_after=10)
    G.add_text(s, 6.9, 1.9, 5.6, 4.8,
               [[("課後", 27, True, accent)]] + G.bullets(T.CHECKLIST_AFTER, 21, mark="☐ "), space_after=10)
    # 證書模板
    s = new()
    G.add_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.6, 0.45, 12.13, 6.35, fill=G.CREAM, line=G.AMBER)
    G.add_text(s, 1.2, 0.85, 10.9, 0.6, ["老 友 記 數 碼 學 堂"], size=24, bold=True, color=G.TEAL, align=PP_ALIGN.CENTER)
    G.add_text(s, 1.2, 1.55, 10.9, 1.0, ["結業證書"], size=52, bold=True, color=G.DEEP, align=PP_ALIGN.CENTER)
    G.add_text(s, 1.2, 2.85, 10.9, 0.6, ["茲證明　＿＿＿＿＿＿　已完成《老友記數碼學堂》＿＿＿＿課程"],
               size=26, color=G.INK, align=PP_ALIGN.CENTER)
    G.add_text(s, 1.2, 3.7, 10.9, 0.6, ["學習認真，勇於嘗試，特頒此證，以資鼓勵。"], size=26, color=G.INK, align=PP_ALIGN.CENTER)
    G.add_text(s, 1.2, 4.6, 10.9, 0.6, ["慢慢學，唔使驚——你做到嘅！"], size=28, bold=True, color=G.TEAL, align=PP_ALIGN.CENTER)
    G.add_text(s, 1.2, 5.7, 10.9, 0.6, ["日期：＿＿＿＿年＿＿月＿＿日　　　導師簽署：＿＿＿＿＿＿　　　機構蓋章："],
               size=22, color=G.GREY, align=PP_ALIGN.CENTER)
    prs.core_properties.author = "老友記數碼學堂"
    prs.save(out)
    return len(prs.slides._sldIdLst)

def make_zip(zip_path, files, arc_prefix=""):
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, arcname=os.path.join(arc_prefix, os.path.basename(f)) if arc_prefix else os.path.basename(f))

def main():
    os.makedirs(BASE, exist_ok=True)
    all_lesson_files, theme_files = [], {}
    for theme, modname, accent, tid in THEMES:
        mod = importlib.import_module(modname)
        validate(modname, mod.LESSONS)
        outdir = os.path.join(BASE, theme); os.makedirs(outdir, exist_ok=True)
        files = []
        for lesson in mod.LESSONS:
            images = G.make_images(theme, accent, lesson)
            stem = f"{theme}-第{lesson['num']}堂-{safe(lesson['title'])}"
            notes = os.path.join(outdir, stem + "-筆記.pdf")
            pptx = os.path.join(outdir, stem + "-Slide.pptx")
            G.build_notes(theme, accent, lesson, images, notes)
            G.build_pptx(theme, accent, lesson, images, pptx)
            files += [notes, pptx]
            print("made", stem, flush=True)
        # Slide PDF via soffice（一次過轉該主題4份）
        pptxs = [f for f in files if f.endswith(".pptx")]
        r = subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", outdir] + pptxs,
                           capture_output=True, text=True, timeout=600)
        print(r.stdout[-500:], r.stderr[-500:], flush=True)
        slide_pdfs = [f[:-5] + ".pdf" for f in pptxs]
        for p in slide_pdfs:
            assert os.path.exists(p) and os.path.getsize(p) > 10000, p
        theme_files[theme] = sorted(files + slide_pdfs)
        all_lesson_files += theme_files[theme]
    # 導師包
    tdir = os.path.join(BASE, TEACHER_DIRNAME); os.makedirs(tdir, exist_ok=True)
    tpdf = os.path.join(tdir, f"{TEACHER_DIRNAME}-導師手冊與義工陪學包.pdf")
    tpptx = os.path.join(tdir, f"{TEACHER_DIRNAME}-導師手冊與義工陪學包-Slide.pptx")
    build_teacher_pdf(tpdf); print("made teacher pdf", flush=True)
    nslides = build_teacher_pptx(tpptx); print("made teacher pptx slides", nslides, flush=True)
    teacher_files = [tpdf, tpptx]
    # zips
    zip_report = []
    for theme, modname, accent, tid in THEMES:
        z1 = os.path.join(BASE, f"{theme}-4堂教材.zip")
        make_zip(z1, theme_files[theme], arc_prefix=theme)
        z2 = os.path.join(BASE, f"lok-ling-life-{tid}-4-lessons.zip")
        shutil.copyfile(z1, z2)
        zip_report.append((tid, theme, z1, z2, len(theme_files[theme])))
    zb = os.path.join(BASE, "生活主題教學第二批-20堂教材.zip")
    with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
        for theme, *_ in THEMES:
            for f in theme_files[theme]:
                z.write(f, arcname=os.path.join(theme, os.path.basename(f)))
    zb_en = os.path.join(BASE, "lok-ling-life-batch2-20-lessons.zip")
    shutil.copyfile(zb, zb_en)
    zt = os.path.join(BASE, f"{TEACHER_DIRNAME}.zip")
    make_zip(zt, teacher_files, arc_prefix=TEACHER_DIRNAME)
    zt_en = os.path.join(BASE, f"lok-ling-{TEACHER_ID}.zip")
    shutil.copyfile(zt, zt_en)
    print("LESSON_FILES", len(all_lesson_files), "TEACHER_FILES", len(teacher_files),
          "TOTAL", len(all_lesson_files) + len(teacher_files))
    for tid, theme, z1, z2, cnt in zip_report:
        print("ZIPMAP", tid, theme, cnt, os.path.basename(z1), os.path.basename(z2))
    print("ZIPMAP batch2 20堂", len(all_lesson_files), os.path.basename(zb), os.path.basename(zb_en))
    print("ZIPMAP", TEACHER_ID, TEACHER_DIRNAME, len(teacher_files), os.path.basename(zt), os.path.basename(zt_en))
    print("DONE")

if __name__ == "__main__":
    main()
