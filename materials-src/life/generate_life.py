#!/usr/bin/env python3
# 老友記數碼學堂 軟件課程教材生成器：內容(content_*.py)與模板分開
import os, sys, re, zipfile, importlib
sys.path.insert(0, os.path.expanduser("~/workspace/.pylibs"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image as RLImage,
                                Table, TableStyle, KeepTogether, HRFlowable)

BASE = os.environ.get("LOKLING_V3_BASE") or os.path.expanduser("~/workspace/goals/goal-14/files/樂齡數碼學堂-生活主題教學")
SCHOOL = "老友記數碼學堂"
TAGLINE = "樂樂老師陪你慢慢學，唔使驚"
MASCOT = os.path.join(os.path.dirname(os.path.abspath(__file__)),"brand","mascot-wave-circle.jpg") if os.path.basename(os.path.dirname(os.path.abspath(__file__)))=="materials-src" else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"brand","mascot-wave-circle.jpg")
IMGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(IMGDIR, exist_ok=True)

# ---- 設計系統 ----
INK = "173F3A"; TEAL = "0E6B62"; DEEP = "0B4F4A"; AMBER = "E8A33D"; CREAM = "FFF8EC"; WHITE = "FFFFFF"; GREY = "5A6B67"
SOFTWARE = [
    ("Canva", "content_canva", "8A5FBF", "做心意卡、海報、相片拼貼"),
    ("豆包", "content_doubao", "2E7FC2", "AI 助手問答、寫作、語音"),
    ("剪映CapCut", "content_capcut", "D95D39", "手機剪短片"),
    ("美圖秀秀", "content_meitu", "D94F7A", "修相、拼圖、加字"),
]
FONT_NAME = "Noto Sans TC"
REG_TTC = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD_TTC = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
# 筆記 PDF 用 WeasyPrint（支援 CFF 字型並嵌入子集），見下方 build_notes 覆寫版

def hex2rgb(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def pil_font(size, bold=False):
    return ImageFont.truetype(BOLD_TTC if bold else REG_TTC, size, index=4)

def wrap(draw, text, font, maxw):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=font) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def draw_center(draw, cx, cy, text, font, fill, maxw, leading=1.25):
    lines = wrap(draw, text, font, maxw)
    th = sum(font.size * leading for _ in lines)
    y = cy - th / 2
    for ln in lines:
        w = draw.textlength(ln, font=font)
        draw.text((cx - w/2, y), ln, font=font, fill=fill)
        y += font.size * leading
    return th

# ---- 原創示意圖（3幅/堂）----
def make_images(sw, accent, lesson):
    acc = hex2rgb(accent); teal = hex2rgb(TEAL); amber = hex2rgb(AMBER)
    ink = hex2rgb(INK); cream = hex2rgb(CREAM); grey = hex2rgb(GREY)
    labels = lesson["diagram_labels"]
    paths = []
    # 圖1：手機介面示意
    img = Image.new("RGB", (1200, 800), cream); d = ImageDraw.Draw(img)
    d.rounded_rectangle([380, 60, 820, 740], 48, fill=(255,255,255), outline=ink, width=6)
    d.rounded_rectangle([380, 60, 820, 190], 48, fill=acc)
    d.rectangle([380, 140, 820, 190], fill=acc)
    draw_center(d, 600, 125, sw, pil_font(52, True), (255,255,255), 380)
    y = 240
    for i, lab in enumerate(labels):
        d.rounded_rectangle([430, y, 770, y+105], 24, fill=cream, outline=acc, width=4)
        d.ellipse([455, y+22, 515, y+82], fill=amber)
        draw_center(d, 485, y+52, str(i+1), pil_font(36, True), ink, 60)
        draw_center(d, 650, y+52, lab, pil_font(40, True), ink, 230)
        y += 135
    d.rounded_rectangle([480, 665, 720, 725], 30, fill=teal)
    draw_center(d, 600, 695, "完成", pil_font(36, True), (255,255,255), 200)
    # 側邊裝飾圓
    for cx, cy, r, c in [(180,180,90,amber),(1020,620,110,acc),(1020,170,55,teal),(170,620,60,teal)]:
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=c)
    d.rounded_rectangle([30, 730, 180, 780], 12, fill=ink)
    draw_center(d, 105, 755, "示意圖", pil_font(30, True), (255,255,255), 140)
    p = os.path.join(IMGDIR, f"{sw}-{lesson['num']}-1.png"); img.save(p); paths.append(p)
    # 圖2：三步流程圖
    img = Image.new("RGB", (1200, 800), (255,255,255)); d = ImageDraw.Draw(img)
    draw_center(d, 600, 110, "跟住三步做", pil_font(56, True), ink, 900)
    xs = [220, 600, 980]
    for i, (cx, lab) in enumerate(zip(xs, labels)):
        d.ellipse([cx-150, 280, cx+150, 580], fill=acc if i == 1 else teal)
        draw_center(d, cx, 375, str(i+1), pil_font(64, True), amber, 200)
        draw_center(d, cx, 475, lab, pil_font(44, True), (255,255,255), 260)
        if i < 2:
            d.polygon([(cx+165, 405), (cx+225, 430), (cx+165, 455)], fill=amber)
    d.rounded_rectangle([300, 640, 900, 725], 24, fill=cream, outline=amber, width=4)
    draw_center(d, 600, 682, "一步一件事，慢慢嚟", pil_font(40, True), ink, 560)
    d.rounded_rectangle([30, 730, 180, 780], 12, fill=ink)
    draw_center(d, 105, 755, "示意圖", pil_font(30, True), (255,255,255), 140)
    p = os.path.join(IMGDIR, f"{sw}-{lesson['num']}-2.png"); img.save(p); paths.append(p)
    # 圖3：完成前後對照
    img = Image.new("RGB", (1200, 800), cream); d = ImageDraw.Draw(img)
    d.rounded_rectangle([80, 120, 560, 640], 32, fill=(235,235,232), outline=grey, width=4)
    d.rounded_rectangle([640, 120, 1120, 640], 32, fill=(255,255,255), outline=acc, width=6)
    draw_center(d, 320, 190, "未處理", pil_font(44, True), grey, 400)
    draw_center(d, 880, 190, "完成後", pil_font(44, True), acc, 400)
    # 左：暗淡散亂形狀；右：明亮整齊
    d.rectangle([170, 300, 330, 460], fill=(190,190,188))
    d.ellipse([330, 380, 480, 530], fill=(205,205,200))
    d.rectangle([220, 500, 420, 560], fill=(180,180,178))
    d.rectangle([730, 280, 900, 450], fill=amber)
    d.ellipse([870, 360, 1030, 520], fill=teal)
    d.rounded_rectangle([760, 520, 1000, 580], 18, fill=acc)
    draw_center(d, 880, 550, labels[-1], pil_font(36, True), (255,255,255), 220)
    d.polygon([(575, 360), (625, 390), (575, 420)], fill=amber)
    d.rounded_rectangle([30, 730, 180, 780], 12, fill=ink)
    draw_center(d, 105, 755, "示意圖", pil_font(30, True), (255,255,255), 140)
    p = os.path.join(IMGDIR, f"{sw}-{lesson['num']}-3.png"); img.save(p); paths.append(p)
    return paths

# ---- Slide PPTX ----
def C(h): return RGBColor.from_string(h)

def slide_bg(slide, color=CREAM):
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = C(color)

def add_shape(slide, shape, x, y, w, h, fill=None, line=None):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.shadow.inherit = False
    if fill: sp.fill.solid(); sp.fill.fore_color.rgb = C(fill)
    else: sp.fill.background()
    if line: sp.line.color.rgb = C(line); sp.line.width = Pt(2)
    else: sp.line.fill.background()
    return sp

def add_text(slide, x, y, w, h, runs, size=24, bold=False, color=INK, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, line_spacing=1.15, space_after=10):
    """runs: list of paragraphs; each paragraph is str or list of (text,size,bold,color)"""
    tx = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tx.text_frame; tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = line_spacing; p.space_after = Pt(space_after)
        if isinstance(para, str): para = [(para, size, bold, color)]
        for text, sz, bd, col in para:
            r = p.add_run(); r.text = text
            r.font.name = FONT_NAME; r.font.size = Pt(sz); r.font.bold = bd; r.font.color.rgb = C(col)
    return tx

def header(slide, sw, accent, lesson, pageno):
    add_shape(slide, MSO_SHAPE.RECTANGLE, 0, 0, 13.33, 0.16, fill=accent)
    add_text(slide, 0.55, 7.02, 9.5, 0.4,
             [f"老友記數碼學堂｜{sw} 第{lesson['num']}堂：{lesson['title']}"],
             size=14, color=GREY)
    add_text(slide, 12.3, 7.02, 0.5, 0.4, [str(pageno)], size=14, color=GREY, align=PP_ALIGN.RIGHT)

def page_title(slide, accent, kicker, title):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.55, 0.42, 0.18, 1.05, fill=accent)
    add_text(slide, 0.95, 0.38, 11.8, 0.45, [kicker], size=20, bold=True, color=accent)
    add_text(slide, 0.95, 0.82, 11.8, 0.85, [title], size=38, bold=True, color=DEEP)

def bullets(items, size=27, mark="● ", mark_color=AMBER):
    return [[(mark, size, True, mark_color), (t, size, False, INK)] for t in items]

def build_pptx(sw, accent, lesson, images, out):
    prs = Presentation(); prs.slide_width = Inches(13.33); prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    n = 0
    def new():
        nonlocal n; n += 1
        s = prs.slides.add_slide(blank); slide_bg(s); header(s, sw, accent, lesson, n); return s
    # 1 封面
    s = new()
    add_shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 7.4, 7.5, fill=DEEP)
    add_shape(s, MSO_SHAPE.RECTANGLE, 0, 6.9, 7.4, 0.6, fill=AMBER)
    add_text(s, 0.7, 0.75, 6.2, 0.6, [f"老友記數碼學堂｜{sw}課程"], size=22, bold=True, color=AMBER)
    add_text(s, 0.7, 1.55, 6.3, 0.7, [f"第{lesson['num']}堂"], size=30, bold=True, color=WHITE)
    add_text(s, 0.7, 2.3, 6.3, 2.0, [lesson["title"]],
             size=46 if len(lesson["title"]) <= 16 else 40 if len(lesson["title"]) <= 20 else 36,
             bold=True, color=WHITE, line_spacing=1.1)
    add_text(s, 0.7, 4.55, 4.55, 1.6, [lesson["subtitle"]], size=26, color=CREAM)
    s.shapes.add_picture(MASCOT, Inches(5.48), Inches(4.72), width=Inches(1.66), height=Inches(1.66))
    add_text(s, 5.48, 6.42, 1.66, 0.3, ["樂樂老師"], size=13, bold=True, color=AMBER, align=PP_ALIGN.CENTER)
    add_text(s, 0.7, 7.02, 6.2, 0.4, ["樂樂老師陪你慢慢學，唔使驚"], size=18, bold=True, color=INK)
    s.shapes.add_picture(images[0], Inches(7.75), Inches(1.15), width=Inches(5.1), height=Inches(3.4))
    add_text(s, 7.75, 4.7, 5.1, 0.9, [lesson["image_captions"][0]], size=18, color=GREY, align=PP_ALIGN.CENTER)
    # 2 目標+準備
    s = new(); page_title(s, accent, "今日目標", "學完呢堂，你會識……")
    add_text(s, 0.95, 1.95, 11.4, 2.9, bullets(lesson["objectives"], 29), space_after=16)
    add_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.85, 5.05, 11.65, 1.65, fill=WHITE, line=AMBER)
    add_text(s, 1.2, 5.25, 11.0, 1.3,
             [[("課前準備：", 25, True, accent), ("；".join(lesson["prep"]), 25, False, INK)]],
             line_spacing=1.2)
    # 3 概念
    s = new(); page_title(s, accent, "先明概念", lesson["concept_title"])
    add_text(s, 0.95, 1.95, 7.5, 4.8, bullets(lesson["concept"], 26), space_after=18)
    s.shapes.add_picture(images[1], Inches(8.75), Inches(2.0), width=Inches(3.95), height=Inches(2.63))
    add_text(s, 8.75, 4.8, 3.95, 1.0, [lesson["image_captions"][1]], size=17, color=GREY, align=PP_ALIGN.CENTER)
    # 4-6 步驟
    chunks = [(lesson["steps"][0:3], "跟住做（1）"), (lesson["steps"][3:6], "跟住做（2）"),
              (lesson["steps"][6:8], "跟住做（3）")]
    for ci, (chunk, kick) in enumerate(chunks):
        s = new(); page_title(s, accent, kick, "一步一件事")
        y = 1.95
        for j, (t, detail) in enumerate(chunk):
            num = ci * 3 + j + 1
            circ = add_shape(s, MSO_SHAPE.OVAL, 0.95, y + 0.05, 0.72, 0.72, fill=accent)
            tf = circ.text_frame; tf.word_wrap = False
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = str(num)
            r.font.name = FONT_NAME; r.font.size = Pt(28); r.font.bold = True; r.font.color.rgb = C(WHITE)
            add_text(s, 1.95, y, 10.6, 1.45,
                     [[(t + "：", 27, True, DEEP), (detail, 25, False, INK)]], line_spacing=1.18)
            y += 1.58
        if ci == 2:
            s.shapes.add_picture(images[2], Inches(8.9), Inches(4.55), width=Inches(3.6), height=Inches(2.4))
            add_text(s, 2.0, 5.35, 6.4, 1.2,
                     [[("做到呢度，已經好叻！", 28, True, accent)],
                      [(lesson["image_captions"][2], 18, False, GREY)]], space_after=8)
    # 7 練習
    s = new(); page_title(s, accent, "課堂練習", "即刻試一試")
    add_text(s, 0.95, 2.0, 11.4, 4.2,
             [[(f"練習{i+1}：", 28, True, accent), (t, 28, False, INK)]
              for i, t in enumerate(lesson["practice"])], space_after=22)
    # 8 安全提醒
    s = new(); page_title(s, accent, "安全提醒", "記住呢三樣")
    add_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.85, 1.95, 11.65, 4.55, fill="FFF1D6", line=AMBER)
    add_text(s, 1.3, 2.3, 10.8, 4.0, bullets(lesson["safety"], 28, mark="⚠ ", mark_color="B26A00"),
             space_after=20)
    # 9 重溫+回家任務
    s = new(); page_title(s, accent, "重點重溫", "今日學咗咩？")
    add_text(s, 0.95, 1.95, 11.4, 2.9, bullets(lesson["recap"], 29, mark="✓ ", mark_color=TEAL),
             space_after=16)
    add_shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.85, 5.0, 11.65, 1.7, fill=DEEP)
    add_text(s, 1.2, 5.25, 11.0, 1.3,
             [[("回家小任務：", 26, True, AMBER), (lesson["homework"], 26, False, WHITE)]],
             line_spacing=1.2)
    prs.core_properties.author = "老友記數碼學堂"
    prs.core_properties.title = f"{sw} 第{lesson['num']}堂：{lesson['title']}"
    prs.save(out)
    return len(prs.slides.__iter__.__self__._sldIdLst)

# ---- 筆記 PDF (A4) ----
def build_notes(sw, accent, lesson, images, out):
    acc = colors.HexColor("#" + accent); teal = colors.HexColor("#" + TEAL)
    deep = colors.HexColor("#" + DEEP); ink = colors.HexColor("#" + INK)
    amber = colors.HexColor("#" + AMBER); cream = colors.HexColor("#" + CREAM)
    grey = colors.HexColor("#" + GREY)
    S = {
        "title": ParagraphStyle("title", fontName="NotoHK-Bold", fontSize=30, leading=38, textColor=colors.white),
        "subtitle": ParagraphStyle("subtitle", fontName="NotoHK", fontSize=16, leading=24, textColor=colors.HexColor("#FFF3D9")),
        "kicker": ParagraphStyle("kicker", fontName="NotoHK-Bold", fontSize=14, leading=20, textColor=amber),
        "h2": ParagraphStyle("h2", fontName="NotoHK-Bold", fontSize=20, leading=27, textColor=deep,
                             spaceBefore=16, spaceAfter=8, keepWithNext=True),
        "body": ParagraphStyle("body", fontName="NotoHK", fontSize=14.5, leading=23, textColor=ink, spaceAfter=6),
        "bullet": ParagraphStyle("bullet", fontName="NotoHK", fontSize=14.5, leading=23, textColor=ink,
                                 leftIndent=16, bulletIndent=0, spaceAfter=6),
        "caption": ParagraphStyle("caption", fontName="NotoHK", fontSize=12, leading=18, textColor=grey,
                                  alignment=1, spaceBefore=4, spaceAfter=10),
        "step_t": ParagraphStyle("step_t", fontName="NotoHK-Bold", fontSize=15.5, leading=22, textColor=deep),
        "step_d": ParagraphStyle("step_d", fontName="NotoHK", fontSize=14.5, leading=22, textColor=ink),
        "num": ParagraphStyle("num", fontName="NotoHK-Bold", fontSize=17, leading=22, textColor=colors.white, alignment=1),
    }
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("NotoHK", 10.5); canvas.setFillColor(grey)
        canvas.drawString(18*mm, 12*mm, f"老友記數碼學堂｜{sw} 第{lesson['num']}堂：{lesson['title']}")
        canvas.drawRightString(192*mm, 12*mm, f"第 {doc.page} 頁")
        canvas.setStrokeColor(amber); canvas.setLineWidth(1.2)
        canvas.line(18*mm, 16*mm, 192*mm, 16*mm)
        canvas.restoreState()
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                            topMargin=16*mm, bottomMargin=20*mm,
                            title=f"{sw} 第{lesson['num']}堂 {lesson['title']} 筆記",
                            author="老友記數碼學堂")
    story = []
    head = Table([[Paragraph(f"老友記數碼學堂｜{sw}課程", S["kicker"])],
                  [Paragraph(f"第{lesson['num']}堂：{lesson['title']}", S["title"])],
                  [Paragraph(lesson["subtitle"] + "　｜　慢慢學，唔使驚", S["subtitle"])]],
                 colWidths=[174*mm])
    head.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), deep),
                              ("LEFTPADDING", (0,0), (-1,-1), 16), ("RIGHTPADDING", (0,0), (-1,-1), 16),
                              ("TOPPADDING", (0,0), (0,0), 14), ("BOTTOMPADDING", (0,-1), (-1,-1), 16),
                              ("TOPPADDING", (0,1), (0,1), 2), ("BOTTOMPADDING", (0,1), (0,1), 4),
                              ("ROUNDEDCORNERS", [6,6,6,6])]))
    story.append(head); story.append(Spacer(1, 6*mm))
    story.append(RLImage(images[0], width=128*mm, height=85.3*mm))
    story.append(Paragraph(lesson["image_captions"][0] + "（示意圖，畫面以你部手機顯示為準）", S["caption"]))
    story.append(Paragraph("學習目標", S["h2"]))
    for t in lesson["objectives"]:
        story.append(Paragraph(t, S["bullet"], bulletText="●"))
    story.append(Paragraph("課前準備", S["h2"]))
    for t in lesson["prep"]:
        story.append(Paragraph(t, S["bullet"], bulletText="☐"))
    story.append(Paragraph(lesson["concept_title"], S["h2"]))
    for t in lesson["concept"]:
        story.append(Paragraph(t, S["bullet"], bulletText="●"))
    story.append(RLImage(images[1], width=128*mm, height=85.3*mm))
    story.append(Paragraph(lesson["image_captions"][1] + "（示意圖）", S["caption"]))
    story.append(Paragraph("逐步操作", S["h2"]))
    story.append(Paragraph("跟住編號，一步一件事。做完一步，先做下一步；唔明就停低問導師，唔使急。", S["body"]))
    rows = []
    for i, (t, detail) in enumerate(lesson["steps"], 1):
        rows.append([Paragraph(str(i), S["num"]),
                     [Paragraph(t, S["step_t"]), Paragraph(detail, S["step_d"])]])
    tbl = Table(rows, colWidths=[14*mm, 160*mm])
    style = [("VALIGN", (0,0), (-1,-1), "TOP"),
             ("LEFTPADDING", (0,0), (-1,-1), 8), ("RIGHTPADDING", (0,0), (-1,-1), 8),
             ("TOPPADDING", (0,0), (-1,-1), 8), ("BOTTOMPADDING", (0,0), (-1,-1), 8),
             ("LINEBELOW", (0,0), (-1,-2), 0.7, colors.HexColor("#E5DCC8"))]
    for i in range(len(rows)):
        style.append(("BACKGROUND", (0,i), (0,i), acc))
        style.append(("ROUNDEDCORNERS", [4,4,4,4]))
    tbl.setStyle(TableStyle(style)); story.append(tbl)
    story.append(Spacer(1, 4*mm))
    story.append(RLImage(images[2], width=128*mm, height=85.3*mm))
    story.append(Paragraph(lesson["image_captions"][2] + "（示意圖）", S["caption"]))
    story.append(Paragraph("課堂練習", S["h2"]))
    for i, t in enumerate(lesson["practice"], 1):
        story.append(Paragraph(f"<b>練習{i}：</b>{t}", S["bullet"], bulletText="✎"))
    story.append(Paragraph("常見問題", S["h2"]))
    for q, a in lesson["faq"]:
        story.append(Paragraph(f"<b>問：{q}</b>", S["body"]))
        story.append(Paragraph(f"答：{a}", S["body"]))
    story.append(Paragraph("安全提醒", S["h2"]))
    warn = Table([[Paragraph("⚠ " + t, S["body"])] for t in lesson["safety"]], colWidths=[174*mm])
    warn.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#FFF1D6")),
                              ("BOX", (0,0), (-1,-1), 1.2, amber),
                              ("LEFTPADDING", (0,0), (-1,-1), 14), ("RIGHTPADDING", (0,0), (-1,-1), 14),
                              ("TOPPADDING", (0,0), (-1,-1), 7), ("BOTTOMPADDING", (0,0), (-1,-1), 7),
                              ("ROUNDEDCORNERS", [6,6,6,6])]))
    story.append(warn)
    story.append(Paragraph("回家小任務", S["h2"]))
    story.append(Paragraph(lesson["homework"], S["body"]))
    story.append(Paragraph("重點重溫", S["h2"]))
    for t in lesson["recap"]:
        story.append(Paragraph(t, S["bullet"], bulletText="✓"))
    story.append(Spacer(1, 6*mm)); story.append(HRFlowable(width="100%", color=amber, thickness=1.2))
    story.append(Paragraph("本筆記為教育用途，功能同資料以官方最新公布為準。唔好將密碼、驗證碼、身份證號碼俾任何人，包括自稱職員嘅人。",
                           S["caption"]))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)

# ---- 筆記 PDF（HTML/CSS + WeasyPrint，覆寫上面 reportlab 版）----
def build_notes(sw, accent, lesson, images, out):
    import html as _h
    from weasyprint import HTML
    e = _h.escape
    def lis(items, mark):
        return "".join(f'<li><span class="mark">{mark}</span>{e(t)}</li>' for t in items)
    steps = "".join(
        f'<div class="step"><div class="num">{i}</div><div><div class="step-t">{e(t)}</div>'
        f'<div class="step-d">{e(d)}</div></div></div>'
        for i, (t, d) in enumerate(lesson["steps"], 1))
    faq = "".join(f'<p class="q">問：{e(q)}</p><p>答：{e(a)}</p>' for q, a in lesson["faq"])
    practice = "".join(f'<li><span class="mark">✎</span><b>練習{i}：</b>{e(t)}</li>'
                       for i, t in enumerate(lesson["practice"], 1))
    img = lambda p, cap: (f'<figure><img src="file://{p}"/>'
                          f'<figcaption>{e(cap)}（示意圖，畫面以你部手機顯示為準）</figcaption></figure>')
    doc = f"""<!DOCTYPE html><html lang="zh-Hant-HK"><head><meta charset="utf-8"><title>{sw} 第{lesson['num']}堂：{e(lesson['title'])} 筆記</title><meta name="author" content="老友記數碼學堂">
<style>
@page {{ size: A4; margin: 16mm 18mm 20mm 18mm;
  @bottom-left {{ content: "老友記數碼學堂｜{sw} 第{lesson['num']}堂：{e(lesson['title'])}";
    font-family: "Noto Sans CJK HK"; font-size: 10.5pt; color: #5A6B67; }}
  @bottom-right {{ content: "第 " counter(page) " 頁";
    font-family: "Noto Sans CJK HK"; font-size: 10.5pt; color: #5A6B67; }} }}
body {{ font-family: "Noto Sans CJK HK", "Noto Sans TC", sans-serif; color: #173F3A;
  font-size: 14.5pt; line-height: 1.65; margin: 0; }}
.head {{ background: #0B4F4A; color: white; border-radius: 6px; padding: 16px 20px 18px;
  display: flex; align-items: center; gap: 18px; }}
.head .txt {{ flex: 1; }}
.head img.mascot {{ width: 30mm; height: 30mm; border-radius: 50%; flex: none; }}
.kicker {{ color: #E8A33D; font-weight: bold; font-size: 14pt; }}
h1 {{ font-size: 29pt; line-height: 1.3; margin: 4px 0 6px; }}
.subtitle {{ color: #FFF3D9; font-size: 15.5pt; }}
h2 {{ color: #0B4F4A; font-size: 20pt; margin: 22px 0 8px; border-left: 8px solid #{accent};
  padding-left: 12px; page-break-after: avoid; }}
p {{ margin: 0 0 8px; }}
ul {{ list-style: none; padding: 0; margin: 0; }}
li {{ margin-bottom: 7px; padding-left: 6px; }}
.mark {{ color: #{accent}; font-weight: bold; margin-right: 10px; }}
figure {{ margin: 14px 0; text-align: center; page-break-inside: avoid; }}
figure img {{ width: 128mm; border-radius: 6px; }}
figcaption {{ color: #5A6B67; font-size: 12pt; margin-top: 5px; }}
.step {{ display: flex; gap: 14px; padding: 10px 4px; border-bottom: 1px solid #E5DCC8;
  page-break-inside: avoid; }}
.num {{ background: #{accent}; color: white; font-weight: bold; font-size: 17pt;
  width: 34px; height: 34px; border-radius: 50%; text-align: center; line-height: 34px; flex: none; }}
.step-t {{ font-weight: bold; color: #0B4F4A; font-size: 15.5pt; }}
.q {{ font-weight: bold; margin-top: 12px; }}
.warn {{ background: #FFF1D6; border: 1.5px solid #E8A33D; border-radius: 6px; padding: 12px 18px; }}
.warn li {{ margin-bottom: 6px; }}
.foot {{ border-top: 2px solid #E8A33D; margin-top: 26px; padding-top: 10px;
  color: #5A6B67; font-size: 12pt; text-align: center; }}
</style></head><body>
<div class="head"><div class="txt"><div class="kicker">老友記數碼學堂｜{sw}課程</div>
<h1>第{lesson['num']}堂：{e(lesson['title'])}</h1>
<div class="subtitle">{e(lesson['subtitle'])}</div>
<div class="subtitle" style="color:#E8A33D;font-weight:bold;margin-top:6px">樂樂老師陪你慢慢學，唔使驚</div></div><img class="mascot" src="file://{MASCOT}"/></div>
{img(images[0], lesson['image_captions'][0])}
<h2>學習目標</h2><ul>{lis(lesson['objectives'], '●')}</ul>
<h2>課前準備</h2><ul>{lis(lesson['prep'], '☐')}</ul>
<h2>{e(lesson['concept_title'])}</h2><ul>{lis(lesson['concept'], '●')}</ul>
{img(images[1], lesson['image_captions'][1])}
<h2>逐步操作</h2>
<p>跟住編號，一步一件事。做完一步，先做下一步；唔明就停低問導師，唔使急。</p>
{steps}
{img(images[2], lesson['image_captions'][2])}
<h2>課堂練習</h2><ul>{practice}</ul>
<h2>常見問題</h2>{faq}
<h2>安全提醒</h2><div class="warn"><ul>{lis(lesson['safety'], '⚠')}</ul></div>
<h2>回家小任務</h2><p>{e(lesson['homework'])}</p>
<h2>重點重溫</h2><ul>{lis(lesson['recap'], '✓')}</ul>
<div class="foot">本筆記為教育用途，功能同資料以官方最新公布為準。唔好將密碼、驗證碼、身份證號碼俾任何人，包括自稱職員嘅人。</div>
</body></html>"""
    HTML(string=doc).write_pdf(out)

# ---- 主流程（生活主題第一批：5主題 x 4堂）----
TOPICS = [
    ("防騙實戰演練", "content_scam_drill", "C0392B", "假冒短訊、AI假聲、投資騙局、防騙視伏App", "scam-drill"),
    ("健康科技", "content_health_tech", "117A8B", "HA Go、運動手環、記錄、食藥提醒", "health-tech"),
    ("交通出行", "content_transport", "2471A3", "Google Maps、巴士、港鐵、的士App", "transport"),
    ("密碼與帳戶保安", "content_password_security", "6C3483", "好密碼、雙重認證、唔共用、遺失處理", "password-security"),
    ("無障礙功能", "content_accessibility", "B7791F", "語音輸入、放大、字幕、聽力輔助", "accessibility"),
]

def safe(s):
    return re.sub(r'[\\/:*?"<>|／、：；，\s]+', "-", s).strip("-")

def make_zip(zip_path, file_paths):
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for fp in file_paths:
            arc = os.path.relpath(fp, BASE)
            z.write(fp, arc)
    print("zip", os.path.basename(zip_path), len(file_paths), flush=True)

def run_all():
    import subprocess
    os.makedirs(BASE, exist_ok=True)
    all_files = []
    for sw, modname, accent, _desc, tid in TOPICS:
        mod = importlib.import_module(modname)
        outdir = os.path.join(BASE, sw); os.makedirs(outdir, exist_ok=True)
        topic_files, pptxs = [], []
        for lesson in mod.LESSONS:
            images = make_images(sw, accent, lesson)
            stem = f"{sw}-第{lesson['num']}堂-{safe(lesson['title'])}"
            notes = os.path.join(outdir, stem + "-筆記.pdf")
            pptx = os.path.join(outdir, stem + "-Slide.pptx")
            build_notes(sw, accent, lesson, images, notes)
            build_pptx(sw, accent, lesson, images, pptx)
            pptxs.append(pptx); topic_files += [notes, pptx]
            print("made", stem, flush=True)
        # Slide PDF via LibreOffice
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf",
                        "--outdir", outdir] + pptxs, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        slide_pdfs = [p[:-5] + ".pdf" for p in pptxs]
        for sp in slide_pdfs:
            assert os.path.exists(sp), sp
        topic_files += slide_pdfs
        topic_files.sort()
        make_zip(os.path.join(BASE, f"{sw}-4堂教材.zip"), topic_files)
        make_zip(os.path.join(BASE, f"lok-ling-life-{tid}-4-lessons.zip"), topic_files)
        all_files += topic_files
    make_zip(os.path.join(BASE, "第一批-生活主題-20堂教材.zip"), all_files)
    make_zip(os.path.join(BASE, "lok-ling-life-batch1-20-lessons.zip"), all_files)
    print("TOTAL FILES", len(all_files))
    return all_files

if __name__ == "__main__":
    run_all()
    print("LIFE BATCH1 DONE")
