#!/usr/bin/env python3
# 生成逐課單一 PDF（筆記+Slide），檔名 lokling-<unit>-lesson<N>-notes/slide.pdf
# 用法: python3 scripts/build_single_pdfs.py [unit-id ...]  (無參數=全部35單元140堂280檔)
import os, sys, subprocess, importlib, shutil, base64
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "materials-src")
# 吉祥物 jpg 係 binary，snapshot push 帶唔到；repo 存 .jpg.b64 文字版，欠 jpg 時自動還原
def ensure_brand():
    brand = os.path.join(SRC, "brand"); os.makedirs(brand, exist_ok=True)
    for name in ("mascot-wave-circle", "mascot-tablet-circle", "mascot-thumb-circle"):
        jpg = os.path.join(brand, name + ".jpg"); b64 = jpg + ".b64"
        if not os.path.exists(jpg) and os.path.exists(b64):
            with open(b64, encoding="utf-8") as f, open(jpg, "wb") as g:
                g.write(base64.b64decode(f.read()))
            print("restored", jpg, flush=True)
ensure_brand()
OUT = os.environ.get("SINGLE_PDF_OUT", os.path.join(ROOT, "single-pdf-out"))
TMP = os.path.join(ROOT, "single-pdf-tmp")
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
os.environ["LOKLING_V3_BASE"] = TMP

SW_IDS = {"Canva":"canva","豆包":"doubao","剪映CapCut":"capcut","美圖秀秀":"meitu","港話通":"ganghuatong",
"DeepSeek":"deepseek","微信":"wechat","Google相簿":"google-photos","防騙視伏App":"scamshield","YouTube":"youtube",
"智方便與醫健通":"gov-apps","八達通與AlipayHK":"payment","即夢AI":"jimeng","Zoom視像會議":"zoom"}
NEW = [("手機攝影與修圖","photo-editing","D35400"),("電子錢包進階","e-wallet-advanced","1E8449"),
("網上預約與排隊","online-booking","2471A3"),("社交媒體安全","social-media-safety","7D3C98"),
("AI助手實戰","ai-assistant-practice","2E86C1"),("串流影音進階","streaming-advanced","B03A2E"),
("電子閱讀與有聲書","e-reading-audiobooks","117A65"),("旅行科技","travel-tech","CA6F1E"),
("家居安全科技","home-safety-tech","616A6B"),("數碼遺產與重要文件","digital-legacy","6E5100")]

def emit(gen, name, uid, accent, lessons, pptxs):
    for lesson in lessons:
        images = gen.make_images(name, accent, lesson)
        notes = os.path.join(OUT, f"lokling-{uid}-lesson{lesson['num']}-notes.pdf")
        pptx = os.path.join(TMP, f"lokling-{uid}-lesson{lesson['num']}-slide.pptx")
        gen.build_notes(name, accent, lesson, images, notes)
        gen.build_pptx(name, accent, lesson, images, pptx)
        pptxs.append(pptx); print("made", uid, lesson['num'], flush=True)

def main():
    want = set(sys.argv[1:]); pptxs = []
    # 軟件14
    sys.path.insert(0, SRC)
    import generate as G
    for name, modname, accent, _ in G.ALL_SOFTWARE:
        uid = SW_IDS[name]
        if want and uid not in want: continue
        emit(G, name, uid, accent, importlib.import_module(modname).LESSONS, pptxs)
    # 生活主題第一批5 + 大數據 + 新增10 用 generate_life 模板
    sys.path.insert(0, os.path.join(SRC, "life"))
    import generate_life as GL
    for name, modname, accent, _d, uid in GL.TOPICS:
        if want and uid not in want: continue
        emit(GL, name, uid, accent, importlib.import_module(modname).LESSONS, pptxs)
    if not want or "bigdata-privacy" in want:
        emit(GL, "大數據與私隱", "bigdata-privacy", "0E6B62",
             importlib.import_module("content_bigdata").LESSONS, pptxs)
    # 生活主題第二批5 用軟件設計系統
    import generate_life2 as L2
    for name, modname, accent, uid in L2.THEMES:
        if want and uid not in want: continue
        emit(G, name, uid, accent, importlib.import_module(modname).LESSONS, pptxs)
    # 新增10
    sys.path.insert(0, os.path.join(SRC, "new"))
    for name, uid, accent in NEW:
        if want and uid not in want: continue
        mod = importlib.import_module(f"content_{uid.replace('-','_')}")
        emit(GL, name, uid, accent, mod.LESSONS, pptxs)
    # PPTX -> Slide PDF（LibreOffice 批量）
    if pptxs:
        subprocess.run(["soffice","--headless","--convert-to","pdf","--outdir",OUT]+pptxs,
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    pdfs = sorted(f for f in os.listdir(OUT) if f.endswith(".pdf"))
    print("SINGLE PDF TOTAL", len(pdfs))
    expected = 280 if not want else len(want)*8
    assert len(pdfs) >= expected, (len(pdfs), expected)

if __name__ == "__main__":
    main()
