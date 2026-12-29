#!/usr/bin/env python3
# 老友記數碼學堂 生活主題：導師手冊 + 義工陪學包 生成器（WeasyPrint）
import os, sys, html, zipfile, importlib
sys.path.insert(0, os.path.expanduser("~/workspace/.pylibs"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "life"))  # materials-src/life
from extras import THEMES
from weasyprint import HTML

BASE = os.environ.get("LOKLING_V3_BASE") or os.path.expanduser("~/workspace/goals/goal-14/files/樂齡數碼學堂-生活主題教學")
MASCOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "mascot-tablet-circle.jpg")
MASCOT_VOL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "mascot-thumb-circle.jpg")
e = html.escape

CSS = """
@page { size:A4; margin:15mm 17mm 19mm 17mm;
  @bottom-left { content:"老友記數碼學堂｜生活主題教學"; font-family:"Noto Sans CJK HK"; font-size:10pt; color:#5A6B67; }
  @bottom-right { content:"第 " counter(page) " 頁"; font-family:"Noto Sans CJK HK"; font-size:10pt; color:#5A6B67; } }
body { font-family:"Noto Sans CJK HK","Noto Sans TC",sans-serif; color:#173F3A; font-size:13pt; line-height:1.52; margin:0; }
.cover { background:#0B4F4A; color:#fff; border-radius:8px; padding:34px 30px 30px; margin-top:22mm;
  display:flex; align-items:center; gap:20px; }
.cover .txt { flex:1; }
.cover img.mascot { width:36mm; height:36mm; border-radius:50%; flex:none; }
.cover .kicker { color:#E8A33D; font-weight:bold; font-size:15pt; }
.cover h1 { font-size:32pt; line-height:1.3; margin:10px 0; }
.cover .sub { color:#FFF3D9; font-size:16pt; line-height:1.7; }
.cover-bar { background:#E8A33D; height:10px; border-radius:5px; margin-top:26px; }
.cover-note { margin-top:16mm; background:#FFF8EC; border:1.5px solid #E8A33D; border-radius:8px; padding:14px 18px; font-size:13pt; }
h2 { color:#0B4F4A; font-size:19pt; margin:12px 0 6px; border-left:8px solid #0E6B62; padding-left:12px; page-break-after:avoid; }
h3 { color:#0E6B62; font-size:15pt; margin:9px 0 4px; page-break-after:avoid; }
p { margin:0 0 7px; }
ul { list-style:none; padding:0; margin:0 0 6px; }
li { margin-bottom:5px; }
.mark { color:#E8A33D; font-weight:bold; margin-right:9px; }
.box { background:#FFF8EC; border:1.5px solid #E8A33D; border-radius:8px; padding:9px 14px; margin:10px 0; page-break-inside:avoid; }
.box-teal { background:#EAF4F1; border:1.5px solid #0E6B62; border-radius:8px; padding:9px 14px; margin:10px 0; page-break-inside:avoid; }
.box b.t, .box-teal b.t { color:#0B4F4A; }
table { width:100%; border-collapse:collapse; margin:8px 0 12px; font-size:12.5pt; }
th { background:#0E6B62; color:#fff; text-align:left; padding:5px 9px; }
td { border-bottom:1px solid #E5DCC8; padding:5px 9px; vertical-align:top; }
tr { page-break-inside:avoid; }
.pb { page-break-before:always; }
.small { font-size:11.5pt; color:#5A6B67; }
.check td:first-child { width:34px; text-align:center; font-size:15pt; }
.foot { border-top:2px solid #E8A33D; margin-top:22px; padding-top:9px; color:#5A6B67; font-size:11.5pt; text-align:center; }
.card { border:2px solid #0E6B62; border-radius:10px; padding:13px 17px; margin-bottom:14px; page-break-inside:avoid; }
.card h3 { margin-top:0; }
"""

def doc(title, body):
    return f'<!DOCTYPE html><html lang="zh-Hant-HK"><head><meta charset="utf-8"><title>{e(title)}</title><meta name="author" content="老友記數碼學堂"><style>{CSS}</style></head><body>{body}</body></html>'

def cover(theme, kind, sub):
    mascot = MASCOT if kind == "導師手冊" else MASCOT_VOL
    return f"""<div class="cover"><div class="txt"><div class="kicker">老友記數碼學堂｜生活主題教學</div>
<h1>{e(theme['name'])}<br>{kind}</h1><div class="sub">{e(sub)}<br><span style="color:#E8A33D;font-weight:bold">樂樂老師陪你慢慢學，唔使驚</span></div></div><img class="mascot" src="file://{mascot}"/></div>
<div class="cover-note"><b>使用說明：</b>{'本手冊供導師備課同課堂帶領使用，配合學員教材（每主題4堂）一齊用。每堂約60分鐘，時間可按學員節奏彈性調整，寧慢勿趕。' if kind=='導師手冊' else '本陪學包供義工陪學員練習時使用。義工角色係陪伴同提示，唔係代做；學員自己撳、自己決定，先至學得識。'}</div>
<p class="small" style="margin-top:10mm">本教材為教育用途，內容原創；軟件畫面同功能以官方最新版本為準。唔收集個人資料，唔需要學員提供密碼、驗證碼或任何帳戶資料。</p>"""

def lis(items, mark="●"):
    return "<ul>" + "".join(f'<li><span class="mark">{mark}</span>{e(t)}</li>' for t in items) + "</ul>"

TIMING = [("0–5分鐘","暖身同重溫：問下上堂學咗咩，講今日目標"),
          ("5–15分鐘","概念講解：用生活例子講清今日重點"),
          ("15–30分鐘","導師示範：投影逐步示範，邊做邊講"),
          ("30–48分鐘","學員練習：義工陪學，導師巡視處理卡位"),
          ("48–55分鐘","分享同答問：請學員講做法，澄清誤解"),
          ("55–60分鐘","總結同回家任務：重溫重點，講回家小任務")]

def teacher(theme, lessons):
    b = [cover(theme, "導師手冊", "4堂教案・示範講稿・卡位處理・評估結業")]
    # 總覽
    rows = "".join(f"<tr><td>第{l['num']}堂</td><td><b>{e(l['title'])}</b><br>{e(l['subtitle'])}</td><td>{e('；'.join(l['objectives']))}</td></tr>" for l in lessons)
    b.append(f"""<div class="pb"></div><h2>單元總覽：{e(theme['name'])}</h2>
<p>{e(theme['intro'])}</p>
<h3>適合對象</h3><p>{e(theme['audience'])}</p>
<h3>課前物資</h3><p>{e(theme['materials'])}</p>
<div class="box"><b class="t">主題安全界線（導師同義工都要守）：</b>{e(theme['boundary'])}</div>
<h3>四堂一覽</h3><table><tr><th style="width:16%">堂次</th><th style="width:40%">堂題</th><th>學習目標</th></tr>{rows}</table>
<h3>帶領原則</h3><p>一步一件事；唔代學員撳手機，指位置講步驟俾佢自己做；答錯先肯定再補充；有人跟唔上就放慢，寧願少教一個功能；唔肯定嘅問題記低查證後回覆，唔好亂答。</p>
""")
    # 每堂教案
    for l, (script, stuck, answer) in zip(lessons, theme['lessons']):
        timing = "；".join(f"<b>{t}</b> {e(d.split('：')[0])}" for t, d in TIMING)
        flow = " → ".join(s[0] for s in l['steps'])
        stuck_rows = "".join(f"<tr><td style='width:42%'>{e(p)}</td><td>{e(h)}</td></tr>" for p, h in stuck)
        b.append(f"""<div class="pb"></div><h2>第{l['num']}堂教案：{e(l['title'])}</h2>
<p>{e(l['subtitle'])}</p>
<p><b>學習目標：</b>{e('；'.join(l['objectives']))}</p>
<p><b>時間分配（約60分鐘）：</b>{timing}。</p>
<p><b>教學流程：</b>{e(flow)}</p>
<p class="small">課前準備：{e('；'.join(l['prep']))}</p>
<div class="box-teal"><b class="t">示範講稿重點：</b>{e(script)}</div>
<h3>常見卡位同處理</h3><table><tr><th>卡位</th><th>處理方法</th></tr>{stuck_rows}</table>
<div class="box"><b class="t">練習答案要點：</b>{e(answer)}<br><span class="small">課堂練習：{e('；'.join(l['practice']))}</span></div>
<p class="small">回家小任務：{e(l['homework'])}　｜　安全提醒：{e('；'.join(l['safety']))}</p>
""")
    # 評估 + 結業
    assess = "".join(f"<tr><td>第{l['num']}堂 {e(l['title'])}</td><td>{e(l['objectives'][0])}</td><td>☐做到　☐提示後做到　☐未做到</td></tr>" for l in lessons)
    b.append(f"""<div class="pb"></div><h2>評估表</h2>
<p>評估以觀察學員課堂表現為準，唔考試、唔排名、唔收集個人資料。記錄只寫學員暱稱或編號，唔寫證件、電話、帳戶資料。</p>
<table><tr><th style="width:28%">堂次</th><th>評估項目（對應學習目標）</th><th style="width:34%">表現</th></tr>{assess}
<tr><td>整體</td><td>安全意識：講得出本主題至少一項安全守則</td><td>☐做到　☐提示後做到　☐未做到</td></tr>
<tr><td>整體</td><td>獨立操作：唔使義工代撳，自己完成主要步驟</td><td>☐做到　☐提示後做到　☐未做到</td></tr></table>
<h3>評估跟進</h3>{lis(['「未做到」唔係失敗，安排義工陪練或下一期重讀嗰一堂','多人同一項目未做到，檢討係咪示範太快或步驟太多','學員情緒或健康狀況影響表現，記錄原因唔好硬評'])}
<div class="pb"></div><h2>結業準則</h2>
<div class="box-teal"><b class="t">結業實作：</b>{e(theme['final'])}</div>
{lis(['出席至少3堂（缺席堂次可補讀或義工陪練補回）','完成結業實作，或喺提示下完成','講得出本主題安全守則至少一項','未達準則者可繼續陪練，唔設淘汰，鼓勵下一期再試'])}
<p>結業證書只寫學員自願提供嘅稱呼，唔寫證件號碼。影相留念要先得學員同意，唔同意唔好影。</p>
<h3>結業後跟進</h3>{lis(['俾學員一份回家練習清單，鼓勵每星期練一次','介紹相關進階主題或重讀安排，唔好硬銷課程','收集課程意見只問教學內容，唔收集個人資料','義工陪練名額優先俾未達準則同學員'])}
""")
    return doc(f"{theme['name']}導師手冊", "".join(b))

ENCOURAGE = ["「慢慢嚟，唔使急，我喺度陪你。」","「你啱啱嗰步做得好啱，繼續。」",
 "「唔明好正常，我哋一齊睇多次。」","「撳錯唔緊要，返轉頭就得，唔會壞機。」",
 "「你自己做到啦，記住呢個感覺。」","「今日學到呢度已經好叻，唔使一次過學晒。」"]

def volunteer(theme, lessons):
    b = [cover(theme, "義工陪學包", "陪學步驟卡・檢查清單・安全界線・進度記錄")]
    b.append(f"""<div class="pb"></div><h2>陪學原則同安全界線</h2>
<h3>義工角色</h3>{lis(['陪伴同提示，唔代做：學員自己撳、自己決定','講步驟唔好搶手機；真係要示範，先問准學員','一次講一步，等佢做到先講下一步','唔肯定點答就話「我幫你問導師」，唔好亂教'])}
<div class="box"><b class="t">安全界線（任何情況都唔可以）：</b>
{lis(['唔代入、唔睇、唔問學員密碼同驗證碼','唔代辦帳戶（開戶、登入、改密碼、綁付款方式）','唔掂金錢：唔代付款、唔代落單、唔代叫車、唔借錢俾學員','健康數據唔作判斷：唔解讀血壓心率、唔建議改藥停藥，有疑問叫學員問醫護','唔記錄學員個人資料（證件、電話、住址、帳戶）','學員講出密碼驗證碼，即刻提醒唔好再講，並通知導師'], '⚠')}</div>
<div class="box-teal"><b class="t">本主題特別界線：</b>{e(theme['boundary'])}</div>
<h3>遇到以下情況即刻搵導師</h3>{lis(['學員情緒激動、喊、身體唔舒服','學員懷疑自己受騙或已經俾咗錢/資料','學員要求你代辦帳戶、代付款或代入密碼','你唔肯定嘅操作，驚整亂學員手機設定'])}
""")
    # 步驟卡 2頁，每頁2張
    for start in (0, 2):
        b.append('<div class="pb"></div><h2>陪學步驟卡</h2>')
        for l, (script, stuck, answer) in zip(lessons[start:start+2], theme['lessons'][start:start+2]):
            steps = "".join(f"<li><span class='mark'>{i}.</span><b>{e(t)}：</b>{e(d)}</li>" for i, (t, d) in enumerate(l['steps'][:6], 1))
            watch = "；".join(p for p, h in stuck)
            b.append(f"""<div class="card"><h3>第{l['num']}堂：{e(l['title'])}</h3>
<p class="small">目標：{e('；'.join(l['objectives']))}</p>
<ol style="list-style:none;padding:0;margin:0">{steps}</ol>
<p style="margin-top:8px"><b>留意卡位：</b>{e(watch)}。處理唔到就舉手搵導師，唔好硬推學員。</p>
<p><b>陪學提示：</b>練習「{e(l['practice'][0])}」時，俾學員自己做，你只喺旁邊提示下一步。</p></div>""")
    # 檢查清單 + 鼓勵說話
    checks = ["學員手機有電、畫面光度夠","學員坐得舒服，睇到投影","今日步驟卡同紙筆準備好","知道今日安全界線（唔代入密碼等）","學員完成練習，唔係我代做","回家小任務已經講清楚","學員情緒穩定先離開課室"]
    rows = "".join(f"<tr><td>☐</td><td>{e(c)}</td></tr>" for c in checks)
    b.append(f"""<div class="pb"></div><h2>陪學檢查清單</h2>
<p>每堂開始前同完結後，逐項剔一剔。</p>
<table class="check">{rows}</table>
<h2>鼓勵說話範例</h2>
{lis(ENCOURAGE,'♥')}
<div class="box"><b class="t">唔好咁講：</b>「咁簡單都唔識？」「我幫你撳啦，快啲。」「你記性差啫。」——呢啲說話會令學員唔敢再試。改講：「呢步係有啲難，我哋慢慢嚟。」</div>
<p>學員做錯時先肯定佢肯試，再提示正確一步；做啱時具體讚邊一步做得好，唔好只講「好叻」。</p>
""")
    # 進度記錄
    rows = "".join(f"<tr><td>第{l['num']}堂<br>{e(l['title'])}</td><td>☐出席</td><td>☐自己做到<br>☐提示後做到<br>☐未做到</td><td></td></tr>" for l in lessons)
    b.append(f"""<div class="pb"></div><h2>進度記錄表</h2>
<p>學員暱稱/編號：＿＿＿＿＿＿　　義工：＿＿＿＿＿＿　　（唔好寫證件、電話、帳戶資料）</p>
<table><tr><th style="width:30%">堂次</th><th style="width:16%">出席</th><th style="width:26%">表現</th><th>備註（卡位/跟進）</th></tr>{rows}</table>
<h3>結業實作記錄</h3>
<div class="box-teal">{e(theme['final'])}<br>結果：☐完成　☐提示下完成　☐未完成，安排陪練</div>
<p>記錄表交返導師保管，唔好影相傳去私人手機或群組。學員資料只作課程跟進，唔作其他用途。</p>
""")
    return doc(f"{theme['name']}義工陪學包", "".join(b))

def main():
    made = []
    for theme in THEMES:
        mod = importlib.import_module(theme['mod'])
        lessons = mod.LESSONS
        assert len(lessons) == 4 and len(theme['lessons']) == 4, theme['name']
        outdir = os.path.join(BASE, theme['name']); os.makedirs(outdir, exist_ok=True)
        t = os.path.join(outdir, f"{theme['name']}-導師手冊.pdf")
        v = os.path.join(outdir, f"{theme['name']}-義工陪學包.pdf")
        HTML(string=teacher(theme, lessons)).write_pdf(t)
        HTML(string=volunteer(theme, lessons)).write_pdf(v)
        z = os.path.join(outdir, f"lok-ling-life-{theme['id']}-teacher-volunteer.zip")
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(t, os.path.basename(t)); zf.write(v, os.path.basename(v))
        made += [t, v, z]; print("made", theme['name'], flush=True)
    print("DONE", len(made))

if __name__ == "__main__":
    main()
