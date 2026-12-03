# -*- coding: utf-8 -*-
# 糖糖大亂鬥 — AI 遊戲開發 Playbook（中文書面語版 + 英文版）
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.oxml.ns import qn

INK    = RGBColor(0x2B, 0x1B, 0x4E)
PINK   = RGBColor(0xFF, 0x5C, 0x9D)
YELLOW = RGBColor(0xFF, 0xD2, 0x3E)
GRAY   = RGBColor(0x55, 0x55, 0x66)
LIGHT  = RGBColor(0xF6, 0xF2, 0xFC)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
SOFT   = RGBColor(0xDD, 0xD0, 0xF5)
A = 'ppt-assets/'
CJK = '微軟正黑體'

def set_font(run, size=24, bold=False, color=INK, latin=CJK, italic=False):
    f = run.font
    f.size = Pt(size); f.bold = bold; f.italic = italic
    f.color.rgb = color; f.name = latin
    rPr = run._r.get_or_add_rPr()
    for tag in ('a:ea', 'a:cs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set('typeface', CJK)   # CJK fallback stays JhengHei even in EN deck

def box(slide, x, y, w, h):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    return tb, tf

def put(tf, lines, size=22, color=INK, bold=False, space=8):
    first = True
    for txt in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        r = p.add_run(); r.text = txt
        set_font(r, size, bold, color)
        p.space_after = Pt(space)
    return tf

def title_bar(slide, text, sub=None, latin=CJK):
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.16))
    strip.fill.solid(); strip.fill.fore_color.rgb = PINK; strip.line.fill.background()
    tb, tf = box(slide, 0.55, 0.32, 12.2, 1.0)
    tf.text = text
    set_font(tf.paragraphs[0].runs[0], 34, True, INK, latin=latin)
    if sub:
        tb2, tf2 = box(slide, 0.58, 1.12, 12.2, 0.5)
        r = tf2.paragraphs[0].add_run(); r.text = sub
        set_font(r, 16, False, GRAY, latin=latin)

def footer(slide, n, latin=CJK):
    tb, tf = box(slide, 12.35, 7.05, 0.8, 0.4)
    r = tf.paragraphs[0].add_run(); r.text = str(n)
    set_font(r, 12, False, GRAY, latin=latin)
    tf.paragraphs[0].alignment = PP_ALIGN.RIGHT

def step_slide(prs, n, step_no, step_title, prompt, img, img_w, outcomes, latin=CJK):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, f'{step_no} · {step_title}', latin=latin)
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.75), Inches(4.9), Inches(2.6))
    card.fill.solid(); card.fill.fore_color.rgb = LIGHT
    card.line.color.rgb = PINK; card.line.width = Pt(1.5)
    tf = card.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.22); tf.margin_right = Inches(0.22); tf.margin_top = Inches(0.15)
    r = tf.paragraphs[0].add_run(); r.text = '💬 PROMPT'
    set_font(r, 15, True, PINK, latin=latin)
    p2 = tf.add_paragraph(); p2.space_before = Pt(6)
    r2 = p2.add_run(); r2.text = prompt
    set_font(r2, 15.5, False, INK, latin=latin)
    tb, tfb = box(s, 0.55, 4.55, 4.9, 2.3)
    put(tfb, ['✓ ' + o for o in outcomes], 16, INK, space=7)
    s.shapes.add_picture(A + img, Inches(5.75), Inches(1.75), width=Inches(img_w))
    footer(s, n, latin=latin)
    return s

def flow_slide(prs, n, title, sub, nodes, notes, latin=CJK):
    # nodes: list of (heading, line1, line2) left-to-right; arrows between
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, title, sub, latin=latin)
    k = len(nodes)
    gap = 0.42
    bw = (12.2 - gap * (k - 1)) / k
    x = 0.55
    for i, (h, a, b) in enumerate(nodes):
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.05), Inches(bw), Inches(2.25))
        card.fill.solid(); card.fill.fore_color.rgb = LIGHT if i % 2 == 0 else INK
        card.line.color.rgb = PINK; card.line.width = Pt(1.4)
        tf = card.text_frame; tf.word_wrap = True
        tf.margin_left = Inches(0.14); tf.margin_right = Inches(0.14); tf.margin_top = Inches(0.12)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = h
        set_font(r, 16.5, True, PINK if i % 2 == 0 else YELLOW, latin=latin)
        for ln in (a, b):
            size = 12.5
            if isinstance(ln, tuple): ln, size = ln        # (text, size) for a long model name
            pp = tf.add_paragraph(); pp.alignment = PP_ALIGN.CENTER
            rr = pp.add_run(); rr.text = ln
            set_font(rr, size, False, INK if i % 2 == 0 else SOFT, latin=latin)
        if i < k - 1:
            ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + bw + 0.07), Inches(2.95), Inches(gap - 0.14), Inches(0.45))
            ar.fill.solid(); ar.fill.fore_color.rgb = PINK; ar.line.fill.background()
        x += bw + gap
    tb, tf = box(s, 0.7, 4.75, 11.9, 2.4)
    put(tf, notes, 17, INK, space=10)
    footer(s, n, latin)

def prompt_rules_slide(prs, n, L, latin=CJK):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, L['pr_t'], L['pr_s'], latin=latin)
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.8), Inches(5.55), Inches(3.6))
    card.fill.solid(); card.fill.fore_color.rgb = LIGHT
    card.line.color.rgb = PINK; card.line.width = Pt(1.5)
    tf = card.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.25); tf.margin_right = Inches(0.22); tf.margin_top = Inches(0.16)
    r = tf.paragraphs[0].add_run(); r.text = L['pr_left_h']
    set_font(r, 18, True, PINK, latin=latin)
    for ln in L['pr_left']:
        p = tf.add_paragraph(); p.space_before = Pt(9)
        r2 = p.add_run(); r2.text = ln
        set_font(r2, 16.5, False, INK, latin=latin)
    bad = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.35), Inches(1.8), Inches(6.4), Inches(1.28))
    bad.fill.solid(); bad.fill.fore_color.rgb = LIGHT
    bad.line.color.rgb = GRAY; bad.line.width = Pt(1.2)
    tf = bad.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.22); tf.margin_right = Inches(0.2); tf.margin_top = Inches(0.1)
    r = tf.paragraphs[0].add_run(); r.text = L['pr_bad_h']
    set_font(r, 15, True, GRAY, latin=latin)
    p = tf.add_paragraph(); r2 = p.add_run(); r2.text = L['pr_bad']
    set_font(r2, 15.5, False, GRAY, latin=latin)
    good = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.35), Inches(3.28), Inches(6.4), Inches(2.12))
    good.fill.solid(); good.fill.fore_color.rgb = INK
    good.line.color.rgb = PINK; good.line.width = Pt(1.5)
    tf = good.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.22); tf.margin_right = Inches(0.2); tf.margin_top = Inches(0.1)
    r = tf.paragraphs[0].add_run(); r.text = L['pr_good_h']
    set_font(r, 15, True, YELLOW, latin=latin)
    p = tf.add_paragraph(); p.space_before = Pt(4); r2 = p.add_run(); r2.text = L['pr_good']
    set_font(r2, 15, False, WHITE, latin=latin)
    tb, tf = box(s, 0.7, 5.75, 11.9, 1.4)
    put(tf, L['pr_notes'], 17, INK, space=8)
    footer(s, n, latin)

def build_deck(L, fname):
    prs = Presentation()
    prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
    latin = L['_latin']

    # 1 cover — title lines sized to never orphan-wrap
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid(); bg.fill.fore_color.rgb = INK; bg.line.fill.background()
    s.shapes.add_picture(A + '00-cover.png', Inches(6.0), Inches(0.9), width=Inches(6.9))
    tb, tf = box(s, 0.7, L['cover_y'], 5.15, L['cover_th'])
    first = True
    for ln in L['cover_title_lines']:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        r = p.add_run(); r.text = ln
        set_font(r, L['cover_ts'], True, WHITE, latin=latin)
    tb2, tf2 = box(s, 0.7, L['cover_sy'], 5.15, 0.9)
    r = tf2.paragraphs[0].add_run(); r.text = L['cover_sub']
    set_font(r, L.get('cover_sub_ts', 24), True, YELLOW, latin=latin)
    tb3, tf3 = box(s, 0.7, L['cover_by'], 5.15, 2.4)
    put(tf3, L['cover_lines'], 18, SOFT, space=10)

    # 2 intro
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, L['intro_t'], L['intro_s'], latin=latin)
    tb, tf = box(s, 0.6, 1.9, 5.3, 5.0)
    put(tf, L['intro_b'], 20, INK, space=14)
    s.shapes.add_picture(A + '01-menu.png', Inches(6.15), Inches(1.9), width=Inches(6.75))
    footer(s, 2, latin)

    # 3 dev loop
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, L['loop_t'], L['loop_s'], latin=latin)
    x = 0.55
    for i, st in enumerate(L['loop_steps']):
        ch = s.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(2.6), Inches(2.42), Inches(1.15))
        ch.fill.solid(); ch.fill.fore_color.rgb = PINK if i % 2 == 0 else INK
        ch.line.fill.background()
        tf = ch.text_frame; tf.word_wrap = False
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = st
        set_font(r, 16, True, WHITE, latin=latin)
        x += 2.54
    tb, tf = box(s, 0.7, 4.3, 11.9, 2.2)
    put(tf, L['loop_b'], 20, INK, space=12)
    footer(s, 3, latin)

    # 3b app-dev flow: the whole loop from idea to ship
    flow_slide(prs, 4, L['appflow_t'], L['appflow_s'], L['appflow_nodes'], L['appflow_notes'], latin=latin)

    # 3c how the prompts are written
    prompt_rules_slide(prs, 5, L, latin=latin)

    # 4 local AI engine
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, L['engine_t'], latin=latin)
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.9), Inches(10.9), Inches(1.7))
    card.fill.solid(); card.fill.fore_color.rgb = INK; card.line.fill.background()
    tf = card.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = L['engine_card']
    set_font(r, 28, True, WHITE, latin=latin)
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run(); r2.text = L['engine_card_sub']
    set_font(r2, 17, False, SOFT, latin=latin)
    tb, tf = box(s, 1.0, 4.0, 11.3, 2.8)
    put(tf, L['engine_b'], 20, INK, space=13)
    footer(s, 6, latin)

    # 5 tech stack
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, L['tech_t'], L['tech_s'], latin=latin)
    x0, y0, cw, chh, gx, gy = 0.55, 1.85, 4.05, 1.62, 0.12, 0.16
    for i, (t, d) in enumerate(L['tech_cards']):
        cx = x0 + (i % 3) * (cw + gx); cy = y0 + (i // 3) * (chh + gy)
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx), Inches(cy), Inches(cw), Inches(chh))
        card.fill.solid(); card.fill.fore_color.rgb = LIGHT
        card.line.color.rgb = PINK; card.line.width = Pt(1.2)
        tf = card.text_frame; tf.word_wrap = True
        tf.margin_left = Inches(0.18); tf.margin_top = Inches(0.08)
        r = tf.paragraphs[0].add_run(); r.text = t
        set_font(r, 18, True, PINK, latin=latin)
        for ln in d.split('\n'):
            p = tf.add_paragraph(); r2 = p.add_run(); r2.text = ln
            set_font(r2, 13.5, False, INK, latin=latin)
    footer(s, 7, latin)

    # steps (as many as the language pack lists)
    for i, (no, tt, pr, img, iw, outs) in enumerate(L['steps']):
        step_slide(prs, 8 + i, no, tt, pr, img, iw, outs, latin=latin)

    # AI analytics architecture (flow diagram), then results
    pn = 8 + len(L['steps'])
    flow_slide(prs, pn, L['flow_t'], L['flow_s'], L['flow_nodes'], L['flow_notes'], latin=latin)

    pn += 1
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title_bar(s, L['res_t'], L['res_s'], latin=latin)
    x = 0.55
    for v, t in L['res_cards']:
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.8), Inches(2.32), Inches(1.35))
        card.fill.solid(); card.fill.fore_color.rgb = LIGHT; card.line.color.rgb = PINK; card.line.width = Pt(1.2)
        tf = card.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = v
        set_font(r, 30, True, PINK, latin=latin)
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run(); r2.text = t
        set_font(r2, 14, False, INK, latin=latin)
        x += 2.44
    cd = CategoryChartData()
    cd.categories = L['res_chart_cats']
    cd.add_series(L['res_chart_series'], L['res_chart_vals'])
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.8), Inches(3.45), Inches(8.4), Inches(3.6), cd)
    chart = gf.chart
    chart.has_legend = False
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.font.size = Pt(13)
    plot.data_labels.font.bold = True
    ser = plot.series[0]
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = PINK
    tb, tf = box(s, 9.5, 3.7, 3.4, 3.0)
    put(tf, L['res_note'], 16, INK, space=6)
    footer(s, pn, latin)

    prs.save(fname)
    print('saved:', fname, '| slides:', len(prs.slides._sldIdLst))

# ==================== 中文書面語版 ====================
ZH = {
 '_latin': CJK,
 'cover_title_lines': ['AI 遊戲開發實戰手冊'],
 'cover_y': 1.5, 'cover_th': 1.0, 'cover_ts': 34, 'cover_sy': 2.55, 'cover_by': 3.8,
 'cover_sub': '糖糖大亂鬥 SUGAR RUSH ROYALE',
 'cover_sub_ts': 21,          # at 24 the last word wrapped onto its own line
 'cover_lines': ['一個提示 → 一款完整 3D 網頁遊戲', '全程本地 AI 推理開發', '2026 年 12 月'],
 'intro_t': '這是一款怎樣的遊戲？',
 'intro_s': 'Fall Guys 式 3D 糖果賽跑 · 純網頁技術，開啟瀏覽器即玩',
 'intro_b': [
   '• 5 大主題關卡：糖果街 / 泡泡工廠 / 果凍峽谷 / 蜂蜜危機 / 糖霜風暴',
   '• 20+ 種動態機關：風車、滾球、塌落地板、拳套、風扇、旋轉圓盤……',
   '• 本地 4 人鍵盤對戰，AI 機器人補位至 10 人混戰',
   '• 直式分屏：每位玩家擁有獨立跟蹤鏡頭',
   '• 一條賽道約 60–75 秒完成，限時 115–135 秒'],
 'loop_t': '如何做到？人機協作開發流程',
 'loop_s': '每個環節都是「提示 → 生成 → 實測 → 修正」的循環',
 'loop_steps': ['提示詞', 'AI 生成', '瀏覽器實測', 'AI 除錯', '發佈'],
 'loop_b': [
   '• 開發者角色：明確表達需求（關卡設計、手感、難度），試玩後給予反饋',
   '• AI 角色：生成代碼與關卡數據，並自行編寫測試模擬器進行驗證',
   '• 循環極快：一項改動從提示到可玩，通常在數分鐘內完成'],
 'appflow_t': 'App 開發全流程：由構思到上線',
 'appflow_s': '六個階段一個循環——每圈數分鐘，全程本地 AI 推理',
 'appflow_nodes': [
   ('構思需求', '玩法・關卡', '手感・難度'),
   ('撰寫提示詞', '目標・限制', '驗收可量度'),
   ('AI 生成', ('GLM-5.3-Flash-FP8', 9.0), '本地推理'),
   ('瀏覽器實測', '試玩手感節奏', '記錄問題'),
   ('自動化回歸', '整套測試守門', '一鍵重跑'),
   ('修正迭代', '數分鐘一圈', '滿意即發佈')],
 'appflow_notes': [
   '• 開發者提出需求、實際試玩並給反饋；AI 生成代碼、關卡數據與測試腳本',
   '• 所有生成都在 ZGX NANO 上以 GLM-5.3-Flash-FP8 本地推理完成，數據不出機房',
   '• 每項修改都須通過整套自動化回歸測試，防止改好一處、弄壞另一處'],
 'pr_t': '提示詞撰寫守則',
 'pr_s': 'Step 1 至 13 的提示詞，全部依照同一套公式撰寫',
 'pr_left_h': '好提示詞的四個要素',
 'pr_left': [
   '① 目標 —— 做甚麼、怎樣才算做好',
   '② 限制 —— 技術、性能與風格的硬約束',
   '③ 驗收 —— 可以量度的完成標準',
   '④ 上下文 —— 相關檔案與現有代碼'],
 'pr_bad_h': '✗ 優化前',
 'pr_bad': '「幫我做一個跳躍系統，要手感好。」',
 'pr_good_h': '✓ 優化後',
 'pr_good': '「實現跳躍：初速 11.2m/s、重力 34；輸入緩衝 0.15 秒、土狼時間 0.12 秒。驗收：全速跳距 4.1m±0.2；落地前 0.1 秒內按跳躍，落地瞬間起跳、不吃輸入。」',
 'pr_notes': [
   '• 提示詞越明確，AI 第一次生成的結果就越接近可用',
   '• 每個開發循環結束時，把驗收標準寫成自動測試，成為永久回歸防護'],
 'engine_t': '開發引擎：全程本地 AI 推理',
 'engine_card': 'ZGX NANO（GB10 AI 超級電腦）× GLM-5.3-Flash-FP8',
 'engine_card_sub': 'vLLM 本地推理服務 · 對話式開發 · 數據不出機房',
 'engine_b': [
   '• ZGX NANO：桌面級 AI 超級電腦，FP8 量化大模型即開即用',
   '• GLM-5.3-Flash-FP8：整個遊戲的代碼、關卡數據、AI 對手與測試腳本均由其生成',
   '• 無需雲端 API：零數據外洩、無 Token 費用、內網延遲低，迭代速度快'],
 'tech_t': '遊戲技術棧',
 'tech_s': '純網頁標準技術，無需安裝任何插件',
 'tech_cards': [
   ('3D 渲染', 'three.js 0.160\nACES 色調映射\nUnrealBloom 泛光'),
   ('物理引擎', '自研 120Hz 固定步長\n膠囊 vs AABB 碰撞\n40m/s 極速零穿牆'),
   ('關卡系統', '程序化生成\n20+ 種機關 builder\n數據驅動（JSON 式）'),
   ('AI 對手', '反應式威脅場評分\n彈道跳距計算\n與玩家同一套物理'),
   ('多人分屏', '4 鍵盤即插即玩\n直式分屏渲染\n獨立跟蹤鏡頭'),
   ('AI 即時分析', '勝率統計模型\n事件優先級摘要\n本地 vLLM 評述'),
   ('品質保障', 'Node 冒煙測試\nAI 全場模擬驗證\n217 情況軟糖柱測試矩陣')],
 'steps': [
   ('Step 1', '玩法與關卡研究',
    '「角色：遊戲企劃。整理《糖豆人》經典關卡機關，篩出可用 3D 賽跑實現的十種以上；輸出設計準則：每 6 至 10 秒一個新挑戰，難度遞增。」',
    '02-l1-gameplay.png', 7.0,
    ['整理出風車、滾球、擺錘等 10 種經典機關', '訂立賽道節奏準則：每 6–10 秒一個新挑戰', '第一條賽道即時生成，開局即可遊玩']),
   ('Step 2', '五大關卡藍圖',
    '「任務：以數據驅動重寫 levels.js，五個主題關卡各 140 至 172 米。限制：所有缺口跳距不得超過跳躍射程 4.1 米。驗收：一般玩家 60 至 75 秒完成。」',
    '03-l2-factory.png', 7.0,
    ['5 條賽道全數據驅動，改難度只需改一個檔案', '每關擁有獨立主題色、天空、水面與裝飾', '自動校驗：所有缺口跳距 ≤ 玩家跳躍射程']),
   ('Step 3', '機關工廠',
    '「任務：在 build.js 實現 20 種以上機關 builder——風車、滾球、塌落地板、旋轉圓盤、風扇、加速帶等。限制：機關＝外觀＋碰撞體＋動畫，只在地板上方掃過。」',
    '04-l3-canyon.png', 7.0,
    ['每種機關 = 外觀模型 + 碰撞體 + 每幀動畫', '所有機關都在地板上方掃過，絕不穿板', '主題裝飾：棒棒糖森林、蜂蜜巢、風暴晶柱']),
   ('Step 4', '物理與操作手感',
    '「任務：120Hz 固定步長膠囊物理，逐步解算。限制：四組鍵盤同時操作，最高速 6.2m/s、跳距 4.1m。驗收：40 至 60m/s 撞牆測試零穿透、零異常彈跳。」',
    '05-l4-honey.png', 7.0,
    ['40–60 m/s 極速撞牆：零穿透、零異常彈跳', '糖豆人跌倒→爬起→撲倒全套動作', '操作手感反覆調校：速度上限 6.2 m/s']),
   ('Step 5', 'AI 機器人對手',
    '「任務：bots.js 反應式 AI——方向採樣評分避開機關，彈道計算跳過斷橋，掃臂位破局計時。限制：與玩家共用同一套物理。驗收：每關 9 隻全數完成，永不卡死。」',
    '06-l5-storm.png', 7.0,
    ['10 隻機器人各有性格（速度 0.72–1.05 倍）', '懂得跳缺口、搭渡輪、藉風扇氣流升空過牆', '永遠不會卡死：多層破局安全網']),
   ('Step 6', '本地 4 人對戰＋分屏',
    '「任務：四人鍵盤本地對戰，直式分屏——每人一個全高欄位配獨立跟蹤鏡頭。限制：按鍵即加入，機器人補位至十人。驗收：一至四人畫面自動重排，各欄獨立 HUD。」',
    '07-split4.png', 7.0,
    ['按鍵即加入：P2 方向鍵／P3 IJKL／P4 TFGH', '1P 全屏 → 2P/3P/4P 自動直式分屏', '每欄有自己的名牌、名次、提示與按鍵']),
   ('Step 7', 'AI 生成遊戲封面',
    '「任務：以實機截圖做參考，AI 圖像模型生成遊戲封面——糖果豆人賽跑，棒棒糖與風車背景，大標題。限制：派對風格。驗收：商業級完成度，兼作主選單背景。」',
    '00-cover.png', 7.0,
    ['以遊戲實際畫面截圖作為參考圖', '生成商業級封面：標題、角色、場景一次到位', '封面同時用作主選單背景']),
   ('Step 8', '自動化測試與除錯',
    '「任務：內置同步模擬器，每關九隻機器人快進跑完全程，再加 40 至 60m/s 穿牆極限測試。驗收：五關全部 9/9 完成、零運行時錯誤，一條指令可重跑。」',
    '08-results.png', 7.0,
    ['內置同步模擬器：一條指令跑完整場比賽', '機關穿板、AI 卡死、平台縫隙等 30+ 個 bug 自動捕捉', '最終狀態：5 關全部 9/9 完成、零運行時錯誤']),
   ('Step 9', '操作手感精修',
    '「任務：以真實鍵盤事件建立測試床，逐項量度操作。修正：加速帶前起跳 0/5 變 5/5；撲倒可空中使用，落地 0.17 秒還原控制（原 1.13 秒）。驗收：每項手感有數據。」',
    '14-jump.png', 7.0,
    ['飛過加速帶上方亦會觸發，提前起跳不再必跌', '撲倒保留前進動量，頭 0.25 秒位移是純行走的 2 倍', '每個斷橋前加入全路寬流動箭頭提示帶']),
   ('Step 10', '渲染升級：環境光與材質',
    '「任務：以 RoomEnvironment 加 PMREM 環境光，材質升級糖衣 clearcoat，加入 SSAO 接觸陰影與菲涅耳水面。限制：不新增任何下載資產，畫面與碰撞保持一致。」',
    '10-water-ssao.jpg', 7.0,
    ['糖豆人有頭頂高光與邊緣糖衣反光', 'SSAO 使豆子、柱腳、滾球底部貼地有重量感', '水面由密集條紋改為遠處反映天空、近處深色']),
   ('Step 11', '玩家描邊與分屏後處理',
    '「任務：以反向外殼為人類玩家加白色描邊，每個分屏視角都看得見。限制：後處理鏈不得互相干擾。驗收：四人分屏 96 FPS（RTX 5070 Ti），一眼認出自己。」',
    '11-split4-post.png', 7.0,
    ['描邊在 4 個分屏同時生效，一眼認出自己', '2 人分屏保留 SSAO 與泛光，3 至 4 人自動只保留泛光', '4 人分屏實測 96 FPS（顯卡 RTX 5070 Ti）']),
   ('Step 12', '以測試矩陣根治卡死',
    '「任務：把軟糖柱測試矩陣保存為自動回歸——所有軟糖柱各撞 24 個角度，共 217 種情況。驗收：零卡死、零跌落，改動後一鍵重跑；附成因報告。」',
    '13-bumpers.png', 7.0,
    ['軟糖柱改為圓形碰撞，正面撞擊不再卡死', '找出成因：7 個柱子嵌入路邊，拉回即解決', '217 種情況零卡死、零跌落，並已納入 npm test 自動驗證']),
   ('Step 13', 'AI 即時勝率與本地 LLM 評述',
    '「任務：analytics.js 以 softmax 即時計算勝率；commentator.js 每 12 秒送賽況摘要到本地 vLLM，生成一句粵語評述。限制：經伺服器代理，模型名不寫入前端。驗收：勝率總和恆為 100%。」',
    '12-ai-commentary.png', 7.0,
    ['勝率加總恆為 100%，領先變化、跌落水、逆轉即時反映', '本地模型 deepseek-v4.1-flash 生成評述，延遲 1.2 至 1.6 秒', '連續 5 句句式無重複，並以「你」稱呼玩家'])],
 'flow_t': 'AI 即時分析架構',
 'flow_s': '遊戲狀態 → 勝率評分 → 事件摘要 → 本地大模型 → 畫面評述，全程不經雲端',
 'flow_nodes': [
   ('遊戲狀態', '每 0.25 秒採樣', '位置、速度、跌落'),
   ('勝率引擎', '領先幅度＋節奏', 'softmax → 100%'),
   ('事件摘要', '優先級＋冷卻', '只留關鍵事件'),
   ('本地 vLLM', ('deepseek-v4.1-flash', 10.5), '區域網路內推理'),
   ('畫面評述', '每 12 秒一句', '粵語現場評述')],
 'flow_notes': [
   '• 勝率評分是純統計模型（領先幅度隨剩餘賽程加重、近期跌落扣分），即時且可解釋',
   '• 大模型只負責「講得好不好」：收到的是幾十個 token 的摘要，不是原始畫面數據',
   '• 由伺服器端代理轉發請求，區網位址與模型名稱不寫入前端程式'],
 'res_t': '開發成果',
 'res_s': '全部指標為真實遊戲內自動化測試數據',
 'res_cards': [('5','主題關卡'),('20+','動態機關'),('10','人混戰'),('0','卡死情況'),('217/217','柱陣測試')],
 'res_chart_cats': ['L1 糖果街','L2 泡泡工廠','L3 果凍峽谷','L4 蜂蜜危機','L5 糖霜風暴'],
 'res_chart_series': 'AI 最快完成時間（秒）',
 'res_chart_vals': (20, 23, 37, 31, 28),
 'res_note': ['每關 AI 最快', '20 至 37 秒', '（人類約 60–80 秒完成）', '5 關全部 9/9 達陣'],
}

# ==================== English version ====================
EN = {
 '_latin': 'Segoe UI',
 'cover_title_lines': ['AI Game Development', 'Playbook'],
 'cover_y': 1.35, 'cover_th': 2.0, 'cover_ts': 30, 'cover_sy': 3.5, 'cover_by': 4.6,
 'cover_sub': 'SUGAR RUSH ROYALE',
 'cover_lines': ['One prompt → a complete 3D web game', 'Built with fully local AI inference', 'December 2026'],
 'intro_t': 'What is this game?',
 'intro_s': 'Fall Guys-style 3D candy racing · Pure web tech, runs in any browser',
 'intro_b': [
   '• 5 themed levels: Candy Street / Bubble Factory / Jelly Canyon / Honey Crisis / Sugar Storm',
   '• 20+ dynamic obstacles: windmills, rollers, collapsing tiles, fans, discs…',
   '• Local 4-player keyboard versus, AI bots fill up to 10 racers',
   '• Vertical split-screen: an independent follow camera per player',
   '• Each track clears in ~60–75s, time limit 115–135s'],
 'loop_t': 'How was it built? The human-AI development loop',
 'loop_s': 'Every step is a "Prompt → Generate → Test → Fix" cycle',
 'loop_steps': ['Prompt', 'AI builds', 'Playtest', 'AI fixes', 'Ship'],
 'loop_b': [
   '• Developer role: express requirements clearly (levels, game feel, difficulty) and give feedback after playtesting',
   '• AI role: generates code and level data, then writes its own test simulators for verification',
   '• Extremely fast loop: from prompt to playable usually within minutes'],
 'appflow_t': 'The App Dev Flow: idea to shipped',
 'appflow_s': 'Six stages, one loop — minutes per lap, all inference local',
 'appflow_nodes': [
   ('Scope', 'gameplay', 'levels & feel'),
   ('Prompt', 'goal + limits', 'acceptance'),
   ('AI builds', ('GLM-5.3-Flash-FP8', 9.0), 'on-LAN only'),
   ('Playtest', 'feel & pacing', 'note issues'),
   ('Regression', 'full suite', 'one command'),
   ('Fix & ship', 'minutes / loop', 'publish')],
 'appflow_notes': [
   '• Developer states needs, playtests, gives feedback; AI writes code, levels and tests',
   '• Every generation runs locally on ZGX NANO with GLM-5.3-Flash-FP8 — data stays in the room',
   '• Every change must pass the full regression suite before it counts as done'],
 'pr_t': 'Writing Effective Prompts',
 'pr_s': 'Every prompt in Steps 1-13 follows the same formula',
 'pr_left_h': 'Four elements of a good prompt',
 'pr_left': [
   '① Goal — what to build, what good means',
   '② Constraints — hard technical limits',
   '③ Acceptance — measurable criteria',
   '④ Context — files and existing code'],
 'pr_bad_h': '✗ Before',
 'pr_bad': '"Make me a jump system that feels good."',
 'pr_good_h': '✓ After',
 'pr_good': '"Jump: launch 11.2m/s, gravity 34; 0.15s input buffer, 0.12s coyote time. Accept: full-speed jump 4.1m±0.2; a press within 0.1s before landing fires on touchdown, never lost."',
 'pr_notes': [
   '• The clearer the prompt, the closer the first generation is to usable',
   '• At the end of every loop, acceptance criteria become automated tests — permanent regression'],
 'engine_t': 'The development engine: fully local AI inference',
 'engine_card': 'ZGX NANO × GLM-5.3-Flash-FP8',
 'engine_card_sub': 'vLLM local inference · Conversational development · Data never leaves the machine room',
 'engine_b': [
   '• ZGX NANO: desktop-class GB10 AI supercomputer running FP8-quantized LLMs',
   '• GLM-5.3-Flash-FP8: generated all of the game\'s code, level data, AI opponents and test scripts',
   '• No cloud APIs: zero data leakage, no token costs, low-latency LAN, faster iteration'],
 'tech_t': 'Technology Stack',
 'tech_s': 'Pure web-standard technologies — nothing to install',
 'tech_cards': [
   ('3D rendering', 'three.js 0.160\nACES tone mapping\nUnrealBloom glow'),
   ('Physics engine', 'Custom 120Hz fixed-step\nCapsule vs AABB collisions\nZero tunneling at 40m/s'),
   ('Level system', 'Procedural generation\n20+ obstacle builders\nData-driven (JSON-style)'),
   ('AI opponents', 'Reactive threat-field scoring\nBallistic jump-range math\nSame physics as players'),
   ('Split-screen', '4 keyboards plug-and-play\nVertical split rendering\nIndependent follow cams'),
   ('Live AI analytics', 'Statistical win model\nPriority event summary\nLocal vLLM commentary'),
   ('Quality assurance', 'Node smoke tests\nAI full-race simulation\n217-case bumper matrix')],
 'steps': [
   ('Step 1', 'Gameplay & level research',
    '"Role: game designer. Research the classic Fall Guys obstacles, shortlist 10+ implementable in a 3D racer, and output design rules: a fresh challenge every 6-10 seconds, difficulty rising."',
    '02-l1-gameplay.png', 7.0,
    ['Compiled 10+ classic obstacle archetypes: windmills, rollers, pendulums…', 'Established a pacing rule: a new challenge every 6–10 seconds', 'The first track was generated immediately — playable from the start']),
   ('Step 2', 'Five level blueprints',
    '"Task: rewrite levels.js data-driven — 5 themed levels of 140-172m. Constraint: every gap within the 4.1m jump range. Accept: a casual player clears each level in 60-75 seconds flat."',
    '03-l2-factory.png', 7.0,
    ['All 5 tracks are data-driven — difficulty tuning touches one file', 'Each level has its own palette, sky, water and decorations', 'Automated validation: every gap ≤ the player jump range']),
   ('Step 3', 'The obstacle factory',
    '"Task: build 20+ obstacle makers in build.js — windmills, rollers, collapsing tiles, spin discs, fans, boost pads. Constraint: each = mesh + collider + animation, sweeping above the floor only."',
    '04-l3-canyon.png', 7.0,
    ['Every obstacle = visual mesh + collider + per-frame animation', 'All hazards sweep above the floor — never clip through (verified one by one)', 'Themed decor: lollipop forests / honeycomb clusters / storm crystals']),
   ('Step 4', 'Physics & game feel',
    '"Task: 120Hz fixed-step capsule physics with stepped resolution. Constraints: 4 keyboard layouts at once, top speed 6.2m/s, 4.1m jump. Accept: 40-60m/s wall slams cause zero tunneling."',
    '05-l4-honey.png', 7.0,
    ['40–60 m/s wall-slam tests: zero tunneling, zero abnormal bounces', 'Bean animation: trip → get up → dive', 'Game feel iterated repeatedly: top speed tuned from 7.2 down to 6.2 m/s']),
   ('Step 5', 'AI bot opponents',
    '"Task: reactive bots — direction sampling to dodge hazards, ballistic math for gaps, escape timers at sweepers. Constraint: the exact same physics as players. Accept: 9/9 finish on every level, never stuck."',
    '06-l5-storm.png', 7.0,
    ['10 bots with individual personalities (0.72–1.05× speed)', 'They jump gaps, ride ferries and hover in fan columns to clear walls', 'Never permanently stuck: layered escape safety nets']),
   ('Step 6', 'Local 4-player + split-screen',
    '"Task: 4-player local versus with vertical splits — one full-height column and follow camera each. Constraints: join by pressing your keys, bots fill to 10. Accept: 1-4 players re-tile automatically."',
    '07-split4.png', 7.0,
    ['Press your keys to join instantly (P2 arrows / P3 IJKL / P4 TFGH)', '1P fullscreen → 2P/3P/4P automatic vertical splits', 'Each column carries its own player tag, standing, hint and key lights']),
   ('Step 7', 'AI-generated cover art',
    '"Task: generate the cover with an AI image model using real screenshots as reference — candy bean racers, lollipops and windmills, big title. Accept: commercial-grade, doubles as the menu background."',
    '00-cover.png', 7.0,
    ['In-game screenshots were fed to the model as reference images', 'Commercial-grade cover: title, characters and scene in one pass', 'Also the main-menu background art']),
   ('Step 8', 'Automated testing & debugging',
    '"Task: a synchronous simulator fast-forwards 9 bots through every level, plus 40-60m/s tunneling stress tests. Accept: all 5 levels 9/9, zero runtime errors, one command to re-run."',
    '08-results.png', 7.0,
    ['Built-in synchronous simulator: run a whole race with one command', 'Auto-caught 30+ bugs: obstacle clipping, stuck AI, platform seams…', 'Final state: all 5 levels finished 9/9, zero runtime errors']),
   ('Step 9', 'Game feel, measured',
    '"Task: measure every control on real keyboard events. Fixes: jumping before a boost pad 0/5 to 5/5; the dive works mid-air and hands control back in 0.17s (was 1.13s). Accept: every number recorded."',
    '14-jump.png', 7.0,
    ['Boost pads also trigger while you fly over them, so an early jump is no longer fatal', 'The dive keeps its momentum: 2x the distance of plain running in the first 0.25s', 'A full-width streaming chevron lane now marks every drop']),
   ('Step 10', 'Rendering: lighting and materials',
    '"Task: image-based lighting with RoomEnvironment + PMREM, candy-clearcoat materials, SSAO contact shadows and Fresnel water. Constraints: no new downloads; visuals always match collision."',
    '10-water-ssao.jpg', 7.0,
    ['Sugar-shell sheen with rim highlights', 'SSAO seats beans, posts and rollers onto the floor with soft contact shadows', 'Water goes from busy stripes to sky reflection far out and deep colour up close']),
   ('Step 11', 'Player outlines and split-screen post FX',
    '"Task: outline human players with an inverted-hull shell, visible in every split view. Constraint: post chains must not interfere. Accept: 96 FPS in 4-way split (RTX 5070 Ti)."',
    '11-split4-post.png', 7.0,
    ['The outline shows in all four split views at once: spot your own bean instantly', '2-way split keeps SSAO + bloom; 3-4 views drop to bloom only', '96 FPS in 4-way split (RTX 5070 Ti)']),
   ('Step 12', 'Killing the wedge with a test matrix',
    '"Task: keep the bumper matrix as an automated regression — every bumper hit from 24 angles, 217 cases. Accept: zero wedged, zero falls, one command to re-run, plus a root-cause report."',
    '13-bumpers.png', 7.0,
    ['Bumpers now collide as circles, so a head-on hit slides you off', 'Root cause found: 7 bumpers stuck out past the rail; pulling them in fixed it', '217 cases, zero wedged, zero falls — and now part of npm test']),
   ('Step 13', 'Win probability and LLM commentary',
    '"Task: score win chances live with softmax in analytics.js; commentator.js sends a 12-second summary to a local vLLM for one Cantonese line. Constraints: server-side proxy; model name stays out of the client. Accept: win chances sum to 100%."',
    '12-ai-commentary.png', 7.0,
    ['Win chances always sum to 100% and react to lead changes, falls and comebacks', 'The local deepseek-v4.1-flash model answers in 1.2-1.6s', 'Five consecutive lines with no repeated phrasing; it addresses the player as you'])],
 'flow_t': 'Live AI analytics architecture',
 'flow_s': 'Game state -> win scoring -> event summary -> local LLM -> on-screen commentary, with nothing leaving the LAN',
 'flow_nodes': [
   ('Game state', 'sampled 4x a second', 'position, pace, falls'),
   ('Win scoring', 'lead + pace', 'softmax to 100%'),
   ('Key events', 'priority + cooldown', 'only what matters'),
   ('Local vLLM', 'deepseek-v4.1-flash', 'on-LAN inference'),
   ('Commentary', 'one line / 12s', 'live Cantonese')],
 'flow_notes': [
   '• Win chance is a plain statistical model (lead weighted by track remaining, recent falls penalised): instant and explainable',
   '• The LLM only decides how to say it: it receives a few dozen tokens of summary, never raw game data',
   '• A server-side proxy forwards the request, so LAN addresses and model names stay out of client code'],
 'res_t': 'Results',
 'res_s': 'All metrics come from real in-game automated tests',
 'res_cards': [('5','Themed levels'),('20+','Dynamic obstacles'),('10','Racers per race'),('0','Wedged cases'),('217/217','Bumper matrix')],
 'res_chart_cats': ['L1 Candy St.', 'L2 Bubble Fac.', 'L3 Jelly Cyn.', 'L4 Honey Cr.', 'L5 Sugar St.'],
 'res_chart_series': 'AI fastest clear time (s)',
 'res_chart_vals': (20, 23, 37, 31, 28),
 'res_note': ['AI fastest per level:', '20-37s', '(humans finish in ~60-80s)', '9/9 finish on all 5 levels'],
}

build_deck(ZH, '糖糖大亂鬥_AI開發Playbook.pptx')
build_deck(EN, 'AI_Game_Development_Playbook_EN.pptx')
