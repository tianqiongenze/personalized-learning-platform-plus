# -*- coding: utf-8 -*-
"""IP 蓝图 PPTX 生成器 (v2.0 · 2026-12-03):
融合 IP_STRATEGY_PLAN (v2.0) + deliverables/{patents,software-copyright,paper} + plpp-dual-education-course
12 页, 16:9, python-pptx 原生矢量(可编辑), 蓝图风配色与 HTML 版保持一致。
运行: /Users/joelgong/miniforge3/bin/python3 docs/ip-deck/build_pptx.py → docs/ip-deck/千人千面知识产权蓝图.pptx
"""
import os

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "千人千面知识产权蓝图.pptx")

# 蓝图配色 (与 ip-deck/index.html 保持一致)
BG = RGBColor(0xF0, 0xEA, 0xE0)
INK = RGBColor(0x1A, 0x1A, 0x1A)
INK2 = RGBColor(0x4F, 0x4F, 0x4F)
INK3 = RGBColor(0x8E, 0x89, 0x80)
RUST = RGBColor(0xB5, 0x39, 0x2A)
RUST_SOFT = RGBColor(0xF3, 0xDF, 0xDB)
CORAL = RGBColor(0xD9, 0x63, 0x4F)
LINE = RGBColor(0xCE, 0xC8, 0xBE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x4A, 0x61, 0x2B)
GREEN_SOFT = RGBColor(0xE8, 0xEE, 0xE2)
BLUE = RGBColor(0x3D, 0x5A, 0x73)
BLUE_SOFT = RGBColor(0xE6, 0xEC, 0xF1)
BROWN = RGBColor(0x8B, 0x73, 0x55)
TAN = RGBColor(0xE8, 0xA8, 0x7C)
TAN_INK = RGBColor(0x7A, 0x3C, 0x1E)

FONT_CN = "PingFang SC"
TOTAL_SLIDES = 12

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def add_slide():
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    r.fill.solid()
    r.fill.fore_color.rgb = BG
    r.line.fill.background()
    r.shadow.inherit = False
    # 顶部极细装饰线
    top = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, Pt(4))
    top.fill.solid()
    top.fill.fore_color.rgb = RUST
    top.line.fill.background()
    top.shadow.inherit = False
    return s


def txt(slide, x, y, w, h, text, size=16, bold=False, color=INK, align=PP_ALIGN.LEFT,
        font=FONT_CN, line_spacing=1.2, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(3)
    tf.margin_right = Pt(3)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln
        p.alignment = align
        p.line_spacing = line_spacing
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color
            run.font.name = font
    return tb


def kicker(slide, text, y=Inches(0.38)):
    txt(slide, Inches(0.75), y, Inches(11.8), Inches(0.35), text,
        size=11.5, bold=True, color=RUST)


def title(slide, text, y=Inches(0.72), size=32):
    txt(slide, Inches(0.75), y, Inches(11.8), Inches(0.72), text,
        size=size, bold=True, color=INK)


def footer(slide, left: str, idx: int):
    # 底部分隔细线
    ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(6.95), Inches(11.83), Pt(0.75))
    ln.fill.solid()
    ln.fill.fore_color.rgb = LINE
    ln.line.fill.background()
    ln.shadow.inherit = False
    txt(slide, Inches(0.75), Inches(7.02), Inches(8.5), Inches(0.32), left,
        size=10.5, color=INK3)
    txt(slide, Inches(11.4), Inches(7.02), Inches(1.18), Inches(0.32), f"{idx:02d} / {TOTAL_SLIDES:02d}",
        size=10.5, bold=True, color=INK3, align=PP_ALIGN.RIGHT)


def box(slide, x, y, w, h, fill=WHITE, line=INK, line_w=1.2, radius=True):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, x, y, w, h)
    if radius:
        try:
            shp.adjustments[0] = 0.04
        except Exception:
            pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    return shp


def card(slide, x, y, w, h, head, body, head_size=14.5, body_size=11.5,
         fill=WHITE, line=INK, head_color=INK, body_color=INK2, line_spacing=1.25):
    box(slide, x, y, w, h, fill=fill, line=line)
    txt(slide, x + Inches(0.22), y + Inches(0.14), w - Inches(0.44), Inches(0.38),
        head, size=head_size, bold=True, color=head_color)
    txt(slide, x + Inches(0.22), y + Inches(0.56), w - Inches(0.44), h - Inches(0.68),
        body, size=body_size, color=body_color, line_spacing=line_spacing)


def pipeline(slide, y, steps, hero_idx=None, h=Inches(1.65)):
    n = len(steps)
    gap = Inches(0.18)
    w = (SW - Inches(1.5) - gap * (n - 1)) / n
    x = Inches(0.75)
    for i, (num, name, body) in enumerate(steps):
        hero = (i == hero_idx)
        f = RUST if hero else WHITE
        box(slide, x, y, w, h, fill=f, line=RUST if hero else INK, line_w=1.3)
        txt(slide, x + Inches(0.16), y + Inches(0.12), w - Inches(0.32), Inches(0.28),
            num, size=10, bold=True, color=RGBColor(0xF6, 0xDF, 0xD9) if hero else RUST)
        txt(slide, x + Inches(0.16), y + Inches(0.42), w - Inches(0.32), Inches(0.38),
            name, size=15, bold=True, color=WHITE if hero else INK)
        txt(slide, x + Inches(0.16), y + Inches(0.84), w - Inches(0.32), h - Inches(0.94),
            body, size=10.8, color=RGBColor(0xFA, 0xEC, 0xE8) if hero else INK2,
            line_spacing=1.22)
        x += w + gap


def stat_card(slide, x, y, w, h, num, label, sub, accent=RUST, fill=WHITE):
    box(slide, x, y, w, h, fill=fill, line=accent, line_w=1.3)
    txt(slide, x + Inches(0.18), y + Inches(0.08), w - Inches(0.36), Inches(0.46),
        num, size=22, bold=True, color=accent)
    txt(slide, x + Inches(0.18), y + Inches(0.54), w - Inches(0.36), Inches(0.28),
        label, size=12, bold=True, color=INK)
    txt(slide, x + Inches(0.18), y + Inches(0.84), w - Inches(0.36), h - Inches(0.9),
        sub, size=10.2, color=INK2, line_spacing=1.18)


def add_table(slide, x, y, w, h, headers, rows, col_widths, highlight_rows=None, font_size=10.8):
    highlight_rows = highlight_rows or set()
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, x, y, w, h)
    tbl = tbl_shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = cw

    def style_cell(cell, text, bg_rgb, fg_rgb, bold=False, sz=font_size, align=PP_ALIGN.LEFT):
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg_rgb
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.1)
        cell.margin_right = Inches(0.1)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = text
        p.alignment = align
        p.line_spacing = 1.15
        for r in p.runs:
            r.font.size = Pt(sz)
            r.font.bold = bold
            r.font.color.rgb = fg_rgb
            r.font.name = FONT_CN

    for ci, hd in enumerate(headers):
        style_cell(tbl.cell(0, ci), hd, INK, WHITE, bold=True, sz=font_size + 0.5)

    for ri, row in enumerate(rows):
        is_hl = ri in highlight_rows
        bg = RUST_SOFT if is_hl else (WHITE if ri % 2 == 0 else RGBColor(0xF8, 0xF5, 0xEF))
        for ci, val in enumerate(row):
            fg = RUST if (is_hl and ci == len(row) - 1) else INK
            style_cell(tbl.cell(ri + 1, ci), val, bg, fg, bold=(is_hl and ci in (0, len(row) - 1)), sz=font_size)
    return tbl_shape


# ================= 1. 封面 =================
s = add_slide()
kicker(s, "重庆市教委科学技术研究计划重点项目 · 千人千面", y=Inches(0.58))
txt(s, Inches(0.75), Inches(1.02), Inches(8.4), Inches(1.75),
    "个性化智能课程资源系统的\n知识产权蓝图", size=40, bold=True, color=INK, line_spacing=1.15)
txt(s, Inches(0.75), Inches(2.85), Inches(8.3), Inches(0.9),
    "学习世界模型 × 记忆金字塔 × 33618 产业图谱 × 深度交互\n—— 23 份核心 IP 交付物全量落地与 2026–2028 申报执行路线",
    size=14.5, color=INK2, line_spacing=1.35)

box(s, Inches(9.35), Inches(1.02), Inches(3.23), Inches(2.55), fill=RUST, line=None)
txt(s, Inches(9.6), Inches(1.18), Inches(2.75), Inches(0.32),
    "LANDED · 2026-12-03", size=11, bold=True, color=RGBColor(0xF6, 0xDF, 0xD9))
txt(s, Inches(9.6), Inches(1.56), Inches(2.75), Inches(1.9),
    "• 3 项核心发明专利正式申请稿\n"
    "• 2 套免费自办软著全套申报包\n"
    "• 1 篇顶刊投稿版论文（1.48万词）\n"
    "• 64 课时双元制教材载体闭环\n"
    "• 市教委批复总经费 10 万元",
    size=11.8, bold=True, color=WHITE, line_spacing=1.35)

kicker(s, "FOUR PILLARS · 四类核心知识产权产出", y=Inches(4.15))
pipeline(s, Inches(4.55), [
    ("PATENT · 3 项定稿", "发明专利", "P0×2 + P1×1 全套申请稿\n各 11 项权 · 85% 减缴 1,680 元"),
    ("COPYRIGHT · 2 套包", "软件著作权", "主平台 V8.5 + 生成子系统 V1.0\n源码零重叠 60 页 · 0 元自办"),
    ("PAPER · 顶刊投稿版", "学术论文", "12,097 纯中文字 · 24 篇前沿文献\n对标刚性 1 篇 + 4 篇梯队储备"),
    ("TEXTBOOK · 64 课时", "教材与专著", "双元制实战课程全套资源闭环\n16 教案/任务单/PPT + 12 章专著"),
], hero_idx=2, h=Inches(1.85))
footer(s, "重庆现代制造职业学院 · 千人千面 IP Blueprint v2.0 · 2026-12-03", 1)


# ================= 2. 经费结构与考核对齐 =================
s = add_slide()
kicker(s, "BUDGET & KPI ALIGNMENT · 10 万元已批口径与任务书核查")
title(s, "经费升级与课题知识产权考核超额对齐")

stat_card(s, Inches(0.75), Inches(1.52), Inches(3.8), Inches(1.56),
          "10.0 万元", "市教委已批复总经费（原 8 万调增）",
          "阶段Ⅰ 2.6 万 / 阶段Ⅱ 4.6 万 / 阶段Ⅲ 2.8 万\n复用校内 K8s，零固定资产购置",
          accent=RUST, fill=WHITE)
stat_card(s, Inches(4.76), Inches(1.52), Inches(3.8), Inches(1.56),
          "1.5 万元", "出版 / 文献 / 知识产权事务费全周期",
          "阶段Ⅰ 3,000 / 阶段Ⅱ 7,000 / 阶段Ⅲ 5,000\n精准覆盖文献、版面费与专利申报",
          accent=BLUE, fill=WHITE)
stat_card(s, Inches(8.77), Inches(1.52), Inches(3.81), Inches(1.56),
          "23 份交付物", "核心 IP 材料全量归档 deliverables/",
          "专利 8 文件 + 软著 12 文件 + 论文 3 文件\n外加 64 课时双元制实战课程仓",
          accent=GREEN, fill=WHITE)

add_table(
    s, Inches(0.75), Inches(3.3), Inches(11.83), Inches(3.36),
    headers=["IP 类别", "课题任务书刚性考核", "截至 2026-12-03 已落地成果", "对应 IP 预算与节省成效"],
    rows=[
        ["发明专利", "申请发明专利 ≥1 项（阶段Ⅲ）", "3 项核心发明专利正式全套申请稿（每项 11 项权利要求，含 .md/.docx）", "阶段Ⅲ 5,000 元；85% 减缴 3 件官费仅 1,680 元"],
        ["软件著作权", "软件著作权 1–2 项（阶段Ⅱ）", "2 套免费自办全套申报包（主平台 V8.5 ＋ 生成子系统 V1.0，源码零重叠）", "2026 版权中心 0 元自办，节省 1,000 元代理费"],
        ["学术论文", "国内科技期刊论文 1 篇（课程 0 篇）", "12,097 纯中文顶刊投稿版（引入 24 篇 2025–2026 文献，另有 4 篇储备）", "阶段Ⅱ版面费预留上限 6,000 元（按实支出）"],
        ["新形态教材", "新形态教材 1–2 部（阶段Ⅳ）", "64 课时双元制课程闭环（16 教案/16 任务单/16 PPT/45 Word/45 PDF）", "阶段Ⅲ/Ⅳ 教材出版与汇编经费统筹"],
    ],
    col_widths=[Inches(1.55), Inches(2.55), Inches(4.53), Inches(3.2)],
    highlight_rows={0, 1},
    font_size=10.5
)
footer(s, "Overview · Budget & KPI Alignment", 2)


# ================= 3. 创新点评级与落地状态矩阵 =================
s = add_slide()
kicker(s, "ASSESSMENT · 10 INNOVATIONS TO LANDED IP")
title(s, "10 项核心创新点 IP 评级与最新落地矩阵")

add_table(
    s, Inches(0.75), Inches(1.52), Inches(11.83), Inches(4.55),
    headers=["核心创新点（对应真实代码模块）", "新颖性", "目标 IP 类型", "优先级", "2026-12 落地状态"],
    rows=[
        ["① 学习世界模型（参数化动力学 + What-If 3 步推演选教案）", "★★★★★", "发明专利 1 + SCI 储备", "P0", "✅ 专利 1 全套定稿（11权）"],
        ["⑦ KT 记忆金字塔（L1→L3 + SM-2/Ebbinghaus + ZPD 桥接）", "★★★★", "发明专利 2 + 中文核心", "P0", "✅ 专利 2 全套定稿（11权）"],
        ["②③ 三层覆盖链 + 多教育层级深度交互状态机（Bloom/广度）", "★★★★", "发明专利 3 + 软著", "P0/P1", "✅ 专利 3 全套定稿（11权）"],
        ["⑧ 33618 产业图谱 + LangGraph 五节点六类教学资源生成", "★★★★", "软著 2 + 顶刊论文", "P1", "✅ 软著 2 + 顶刊论文定稿"],
        ["④ 多协议智能体开放层（MCP + A2A v1.0 + AG-UI）", "★★★☆", "储备专利 4 + EI 储备", "P1/P2", "🟡 源码已就绪，列为储备"],
        ["⑤⑥⑨⑩ 平台底座（TiDB/Pulsar+Outbox/学分互认/三端）", "★★★", "软著 1（主平台 V8.5）", "P1", "✅ 软著 1 全套申报包定稿"],
    ],
    col_widths=[Inches(4.78), Inches(1.05), Inches(2.15), Inches(0.95), Inches(2.9)],
    highlight_rows={0, 1, 2},
    font_size=10.5
)

box(s, Inches(0.75), Inches(6.22), Inches(11.83), Inches(0.55), fill=RUST_SOFT, line=RUST, line_w=1.2)
txt(s, Inches(0.95), Inches(6.31), Inches(11.4), Inches(0.38),
    "新颖性保护红线：P0/P1 三项核心发明专利必须先递交取得《专利申请受理通知书》（锁定申请日），再公开顶刊论文或开源代码！",
    size=11.5, bold=True, color=RUST)
footer(s, "Assessment · Innovation Matrix", 3)


# ================= 4. 专利 1：学习世界模型 =================
s = add_slide()
kicker(s, "P0 · PATENT 1（已定稿 · 11 项权利要求 · 摘要 276 字 · TRL 6–7）")
title(s, "专利 1：基于学习世界模型的教学资源生成方法及系统")
txt(s, Inches(0.75), Inches(1.42), Inches(11.8), Inches(0.52),
    "将「学生—知识—掌握度」建模为无需 GPU 的参数化动力学模拟器：在调用 LLM 生成资源前先执行 3 步 What-If 推演，择优生成并审核闭环。",
    size=13, color=INK2)

card(s, Inches(0.75), Inches(2.08), Inches(5.78), Inches(3.95),
     "核心转移函数与真实代码算例（world_model.py）",
     "• 状态转移：gain = G × k_a × (1 − m) × (1 + 0.35 × Pr)\n"
     "• 熟练激励：练习动作叠加 (0.5 + 0.5m) 增益调节项\n"
     "• 遗忘衰减：m × (1 − λ)^t（默认日遗忘率 λ = 0.06）\n"
     "• 期望奖励：R = gain − 0.05 × (duration_min / 20)\n\n"
     "【真实代码 What-If 3 步推演对比算例】\n"
     "  ▸ 教案 A（先巩固前置知识点再攻坚）：总奖励 +0.0976（胜出 +109%）\n"
     "  ▸ 教案 B（跳过前置直接盲目刷题）：总奖励 +0.0467\n"
     "  ▸ 单步推演纯参数化计算 < 1 ms，可解释、可审计",
     head_size=14, body_size=11.2, fill=WHITE, line=INK, body_color=INK, line_spacing=1.28)

card(s, Inches(6.8), Inches(2.08), Inches(5.78), Inches(3.95),
     "11 项权利要求骨架与三处创造性壁垒",
     "【完整权利要求布局（11 项）】\n"
     "  1 项方法独立权利要求（S1 状态构建→S2 动力学转移→S3 H 步推演选教案→S4 生成审核闭环）+ 7 项从属权利要求 + 系统 / 电子设备 / 存储介质独立权利要求各 1 项。\n\n"
     "【区别于现有技术（答审核心要点）】\n"
     "  ① 熟练激励项与前置知识传递系数显式入模，突破纯黑盒 DKT；\n"
     "  ② 推演结果直接驱动 LangGraph 五节点「资源生成」选教案，而非仅做题库推荐排序；\n"
     "  ③ 教育层级画像约束 Bloom 认知天花板 + fail-loud 一致性守卫。",
     head_size=14, body_size=11.2, fill=RUST_SOFT, line=RUST, head_color=RUST, body_color=INK, line_spacing=1.28)

txt(s, Inches(0.75), Inches(6.22), Inches(11.8), Inches(0.5),
    "交付文件：deliverables/patents/专利1_基于学习世界模型的个性化教学资源生成方法及系统.docx（含 5 幅附图说明与可复现实施例）",
    size=11, color=INK2)
footer(s, "Patent 1 · Learning World Model", 4)


# ================= 5. 专利 2：记忆金字塔与遗忘曲线 =================
s = add_slide()
kicker(s, "P0 · PATENT 2（已定稿 · 11 项权利要求 · 摘要 283 字 · TRL 6–7）")
title(s, "专利 2：基于记忆金字塔与遗忘曲线的掌握度追踪及调度")

# 清晰阶梯金字塔（无重叠裁剪）
layers = [
    (Inches(3.65), Inches(1.62), Inches(6.03), Inches(0.74), RUST,
     "L3 学习者画像层  ·  长期认知基线与学习风格向量", WHITE, 13.5),
    (Inches(2.35), Inches(2.48), Inches(8.63), Inches(0.78), CORAL,
     "L2 会话摘要层  ·  Bloom 认知层级加权掌握度聚合", WHITE, 13.5),
    (Inches(1.05), Inches(3.38), Inches(11.23), Inches(0.82), TAN,
     "L1 学习事件流  ·  逐条作答与交互日志（Pulsar 6 主题 + Outbox 事务落盘）", TAN_INK, 13.5),
]
for lx, ly, lw, lh, lf, label, tc, fs in layers:
    box(s, lx, ly, lw, lh, fill=lf, line=None, radius=True)
    txt(s, lx + Inches(0.2), ly + Inches(0.18), lw - Inches(0.4), lh - Inches(0.3),
        label, size=fs, bold=True, color=tc, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

box(s, Inches(0.75), Inches(4.36), Inches(11.83), Inches(0.46), fill=RUST_SOFT, line=RUST, line_w=1.0)
txt(s, Inches(0.9), Inches(4.42), Inches(11.53), Inches(0.35),
    "SM-2 × Ebbinghaus 双模型融合调度  ·  ZPD 桥接释放（前置 ≥ 0.7 且当前 ∈ [0.3, 0.7]）  ·  四类缺口差异化干预",
    size=12, bold=True, color=RUST, align=PP_ALIGN.CENTER)

card(s, Inches(0.75), Inches(5.02), Inches(5.78), Inches(1.7),
     "创造性突破（区别于 Anki / SuperMemo）",
     "突破传统单层 SM-2 闪卡调度：① L1→L2→L3 三级记忆压缩聚合避免事件爆炸；② SM-2 间隔与 Ebbinghaus 衰减率双模型融合；③ 联动 missing / partial / forgotten / misconception 四类知识缺口自动触发差异化复习干预。",
     head_size=13.5, body_size=11, fill=WHITE, line=INK)

card(s, Inches(6.8), Inches(5.02), Inches(5.78), Inches(1.7),
     "真实代码锚定与学术诚信披露",
     "核心代码对应 kt-service/serve/memory.py（11 项权利要求、摘要 283 字、5 幅附图说明）。说明书坚持数据真实性：诚实披露防泄漏协议下合成数据 DKT AUC=0.4713 / BKT AUC=0.5127，明确 2027 春季三专业试点真实数据重训计划。",
     head_size=13.5, body_size=11, fill=WHITE, line=BLUE, head_color=BLUE)

footer(s, "Patent 2 · Memory Pyramid & Review Scheduling", 5)


# ================= 6. 专利 3：深度交互控制 + 85% 官费减缴方案 =================
s = add_slide()
kicker(s, "P1 · PATENT 3（已定稿 · 11 项权利要求 · 摘要 285 字）& 阶段Ⅲ预算衔接")
title(s, "专利 3：多教育层级深度交互控制与 85% 费减方案")

pipeline(s, Inches(1.55), [
    ("STAGE 1 · probe", "探查阶段", "诊断初始掌握度\n识别前置与缺口类型"),
    ("STAGE 2 · deepen", "深化阶段", "沿 Bloom 层级爬升\n受层级天花板强约束"),
    ("STAGE 3 · branch", "拓展阶段", "按 33618 产业图谱\n控制广度分支扩展数"),
    ("STAGE 4 · consolidate", "巩固阶段", "记录 depth/breadth\n会话足迹回写 L2 摘要"),
], hero_idx=1, h=Inches(1.65))

card(s, Inches(0.75), Inches(3.48), Inches(5.78), Inches(3.22),
     "教育层级差异化答错策略（interaction.py / pedagogy.py）",
     "• 高职档（vocational）：连续答错 2 次即触发 remediate 支架式给答补救与案例拆解，防止高职生挫败流失；\n"
     "• 本科档（undergrad）：引导式提示结合变式迁移，平衡脚手架与独立推导；\n"
     "• 研究生档（graduate）：坚持苏格拉底式连续追问不直接给答，推动高阶批判与创新；\n"
     "• 三层覆盖链（教育层级画像 → 课程模型槽位 → 请求白名单）+ fail-loud Bloom 一致性守卫，防止越权降级。",
     head_size=12.5, body_size=11.2, fill=WHITE, line=INK, line_spacing=1.26)

card(s, Inches(6.8), Inches(3.48), Inches(5.78), Inches(3.22),
     "85% 官费减缴测算：精准衔接阶段Ⅲ 5,000 元预算",
     "重庆现代制造职业学院（公办高职院校）完成 CNIPA 年度费减备案后享 85% 官费减缴：\n"
     "• 单件发明专利官费：申请费 135 + 公布印刷费 50 + 实审费 375 = 560 元/件；\n"
     "• 3 件核心发明专利官费合计：仅需 1,680 元（仅占阶段Ⅲ 5,000 元预算的 33.6%）；\n"
     "• 剩余 3,320 元最优配置：用于专利 1 代理所精修/黑白绘图半代理（约 3,000 元），专利 2/3 依托定稿自主电子递交，实现 5,000 元内 3 件全量受理！",
     head_size=13.5, body_size=11.2, fill=RUST_SOFT, line=RUST, head_color=RUST, body_color=INK, line_spacing=1.26)

footer(s, "Patent 3 · Deep Interaction & CNIPA Fee Reduction", 6)


# ================= 7. 2 套软件著作权免费自办全套申报包 =================
s = add_slide()
kicker(s, "SOFTWARE COPYRIGHT · 2026 免费自办全套就绪（deliverables/software-copyright/ · 12 文件）")
title(s, "两套软件著作权申报包落地：源码零重叠、0 元官费")

card(s, Inches(0.75), Inches(1.55), Inches(5.78), Inches(4.32),
     "软著 1：千人千面个性化智能学习平台 Plus V8.5",
     "• 著作权人：重庆现代制造职业学院（原始取得 / 独立开发）\n"
     "• 开发完成日：2026-11-25（对齐主仓最新提交 4e85076）\n"
     "• 模块与代码规模：12 个主业务与多端模块（tenant/iam/course/teaching/kt/ops/graphql/三端等），510 个文件，精确 27,120 行有效源码\n"
     "• 源程序鉴别材料：提取 34 个核心源文件，精确 60 页 × 52 行 = 3,120 行（已去空行与密钥，含软件全称+版本页眉）\n"
     "• 技术特点：1,204 字（严控 500–1300 字平台区间）\n"
     "• 配套文档：申请表 + ≥15 页设计及操作说明书 + 源程序（.md/.docx）",
     head_size=13.8, body_size=11.2, fill=WHITE, line=INK, line_spacing=1.28)

card(s, Inches(6.8), Inches(1.55), Inches(5.78), Inches(4.32),
     "软著 2：基于33618产业图谱的AI课程资源智能生成子系统 V1.0",
     "• 著作权人：重庆现代制造职业学院（与软著 1 源码交集为 0）\n"
     "• 开发完成日：2026-11-25（核心目录完全隔离，零重复审查风险）\n"
     "• 模块与代码规模：5 个 AI 核心模块（ai-service / agent-service / vector-reranker / data/kg33618 / evals），38 个文件，精确 6,663 行有效源码\n"
     "• 源程序鉴别材料：提取 15 个核心源文件，精确 60 页 × 52 行 = 3,120 行（前 30 页 + 后 30 页完整达标）\n"
     "• 技术特点：1,075 字（聚焦 33618 图谱、Milvus 重排与 LangGraph）\n"
     "• 配套文档：申请表 + ≥15 页设计及操作说明书 + 源程序（.md/.docx）",
     head_size=11.8, body_size=11.2, fill=RUST_SOFT, line=RUST, head_color=RUST, body_color=INK, line_spacing=1.28)

box(s, Inches(0.75), Inches(6.05), Inches(11.83), Inches(0.72), fill=GREEN_SOFT, line=GREEN, line_w=1.2)
txt(s, Inches(0.95), Inches(6.14), Inches(11.43), Inches(0.55),
    "2026 中国版权保护中心（ccopyright.com.cn）免费自办规范就绪：0 元官费（直接节省 1,000 元代理费）；发表状态统一选「未发表」避免与发明专利冲突；已内置 2026 新规手抄《软件著作权登记诚信承诺书》标准模板与零补正自查表。",
    size=11, bold=True, color=GREEN, line_spacing=1.25)
footer(s, "Software Copyright · 2 Zero-Overlap Packages", 7)


# ================= 8. 顶刊投稿版学术论文 =================
s = add_slide()
kicker(s, "ACADEMIC PAPER · 顶刊投稿版升级重写完成（deliverables/paper/ · 3 文件）")
title(s, "顶刊投稿版论文：100% 锚定阶段 13 真实工程数据")

# 顶部 4 个紧凑指标卡
metrics = [
    ("1 篇刚性", "课题正式考核要求", "课程 0 篇强制要求\nIP 拓展储备 4 篇", RUST),
    ("12,097 字", "纯中文字符（1.48万词）", "精炼替代 5.4 万字初稿\n契合国内顶刊篇幅规范", INK),
    ("24 篇前沿", "2025–2026 国内外文献", "含 CAE:AI / IEEE TLT\nLAK / EDM / 中国电化教育", BLUE),
    ("51/51 E2E", "阶段 13 全量真实指标", "清除虚构实验数据\n严守学术诚信底线", GREEN),
]
mx = Inches(0.75)
mw = Inches(2.82)
for num, lb, sub, col in metrics:
    box(s, mx, Inches(1.52), mw, Inches(1.36), fill=WHITE, line=col, line_w=1.2)
    txt(s, mx + Inches(0.16), Inches(1.62), mw - Inches(0.32), Inches(0.38), num, size=20, bold=True, color=col)
    txt(s, mx + Inches(0.16), Inches(2.02), mw - Inches(0.32), Inches(0.26), lb, size=11.5, bold=True, color=INK)
    txt(s, mx + Inches(0.16), Inches(2.3), mw - Inches(0.32), Inches(0.5), sub, size=9.8, color=INK2, line_spacing=1.15)
    mx += mw + Inches(0.18)

card(s, Inches(0.75), Inches(3.12), Inches(5.78), Inches(3.55),
     "完整融入阶段 13 真实系统架构与实测指标",
     "• 分布式数据中台：完成 CRDB → TiDB v8.5.8 迁移与增量同步，落地 Apache Pulsar 6 主题 + Outbox 事务发件箱事件流；\n"
     "• 产教融合知识底座：NebulaGraph 重庆 33618 现代制造业图谱（14 产业 / 50 岗位 / 271 知识点 / 590 边）+ Milvus 向量检索 Recall@5 = 1.0（MRR 0.933 / nDCG 0.951）；\n"
     "• 高并发与完全学分制：51/51 全平台 E2E 全绿（2.44s）、K6 网关稳态 280–3,498 r/s、Locust 业务接口 p95 = 15 ms；学分互认 190 条规则 / 288 万条模拟记录；\n"
     "• 目标期刊：《中国电化教育》《电化教育研究》《计算机应用》等。",
     head_size=13.5, body_size=11, fill=WHITE, line=INK, line_spacing=1.26)

card(s, Inches(6.8), Inches(3.12), Inches(5.78), Inches(3.55),
     "学术诚信底线：诚实披露局限性与实证闭环路线",
     "• 彻底清除历史风险：完全剔除原 2026-06 初稿中无代码支撑的虚构初中生 RCT 与高估指标；\n"
     "• 如实披露 KT 防泄漏负结果：明确报告修复答案泄漏后合成数据实测 DKT AUC = 0.4713、BKT AUC = 0.5127，剖析合成分布失真根因；\n"
     "• 明确生成评测边界：客观界定当前 6 类资源生成 0.967 通过率属离线确定性模板评测；\n"
     "• 闭环增强路径：依托 64 课时双元制课程与 2027 春季三专业真实教学试点采集脱敏数据，在论文二审/修订期及后续 SCI/EI 拆分稿中回填实证增益。",
     head_size=13.5, body_size=11, fill=RUST_SOFT, line=RUST, head_color=RUST, body_color=INK, line_spacing=1.26)

footer(s, "Paper · Top-Journal Ready Manuscript", 8)


# ================= 9. 新形态教材载体与开放协议生态 =================
s = add_slide()
kicker(s, "TEXTBOOK CARRIER & OPEN PROTOCOLS · 提前闭环与长线延伸")
title(s, "64 课时双元制教材载体提前闭环 & 三大开放协议")

card(s, Inches(0.75), Inches(1.55), Inches(5.78), Inches(5.12),
     "新形态教材载体：plpp-dual-education-course 全面闭环",
     "依托德国双元制行动导向教学法（LF1–LF8 学习领域），已提前建成 64 课时完整实战课程仓库：\n\n"
     "• 16 份标准教学设计（覆盖 8 大学习领域、每课 4 课时）\n"
     "• 16 份契约式学生学习任务单（嵌入真实产业岗位情境）\n"
     "• 16 份配套课堂教学课件 PPT\n"
     "• 45 份规范排版 Word 文档 + 45 份可打印 PDF 交付件\n\n"
     "【双重战略价值】\n"
     "① 教材产出：大幅超前奠定阶段Ⅳ「新形态教材 1–2 部」书稿底座，并与长线 12 章专著《人工智能赋能职业教育》形成阶梯出版体系；\n"
     "② 实证载体：2027 春季直接用于三专业实班教学，为 KT 重训与 A/B 评测提供真实行为数据。",
     head_size=13.5, body_size=11.2, fill=WHITE, line=GREEN, head_color=GREEN, body_color=INK, line_spacing=1.28)

txt(s, Inches(6.8), Inches(1.55), Inches(5.78), Inches(0.35),
    "三大智能体开放协议落地（储备专利 4 + EI 论文 C 底座）", size=13.5, bold=True, color=INK)

proto_cards = [
    ("MCP · 智能体 ↔ 工具（2026-06-18 协议版）",
     "落地 streamable-http /mcp 端点，支持 initialize / tools/list / tools/call 标准调用，统一封装 33618 图谱与教学工具。",
     WHITE, INK, INK),
    ("A2A v1.0 · 智能体 ↔ 智能体（核心互操作层）",
     "实现 AgentCard 能力发现、JSON-RPC 必选传输、message/stream SSE 流式推送、Push Notification 与 Pulsar 异步任务队列。",
     RUST_SOFT, RUST, RUST),
    ("AG-UI · 智能体 ↔ 多端前端（统一事件流）",
     "落地 /agui/runs 标准事件流（RUN_* / TEXT_MESSAGE_*），驱动 web-student（Vue3）、edu-app（uni-app）、ops-web（React）三端一致消费。",
     BLUE_SOFT, BLUE, BLUE),
]
py = Inches(2.02)
for phead, pbody, pfill, pline, phc in proto_cards:
    card(s, Inches(6.8), py, Inches(5.78), Inches(1.42), phead, pbody,
         head_size=12.8, body_size=10.8, fill=pfill, line=pline, head_color=phc, body_color=INK, line_spacing=1.2)
    py += Inches(1.62)

footer(s, "Textbook Carrier & Multi-Protocol Ecosystem", 9)


# ================= 10. 防提前公开红线与申报时序 =================
s = add_slide()
kicker(s, "ANTI-DISCLOSURE & ROADMAP · 2026-12 至 2028-06")
title(s, "新颖性保护红线与全资产联动申报路线图")

box(s, Inches(0.75), Inches(1.48), Inches(11.83), Inches(0.62), fill=RUST, line=None)
txt(s, Inches(0.95), Inches(1.57), Inches(11.43), Inches(0.45),
    "铁律红线：必须先递交专利 1–3 取得《专利申请受理通知书》（锁定申请日），再向期刊投稿或开源代码！普通期刊/预印本/GitHub 不适用 6 个月宽限期。",
    size=12, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

# 甘特时间刻度
marks = [(Inches(2.15), "2026-12"), (Inches(4.75), "2027-02"), (Inches(7.35), "2027-06"), (Inches(9.95), "2027-12"), (Inches(12.25), "2028-06")]
for mx, ml in marks:
    txt(s, mx - Inches(0.5), Inches(2.22), Inches(1.1), Inches(0.28), ml, size=10.5, bold=True, color=INK2, align=PP_ALIGN.CENTER)
    vline = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, mx, Inches(2.52), Pt(0.8), Inches(3.48))
    vline.fill.solid()
    vline.fill.fore_color.rgb = LINE
    vline.line.fill.background()
    vline.shadow.inherit = False

gantt_rows = [
    ("T0 · 内部终审", Inches(2.15), Inches(2.55), INK, "专利 1–3 复核 + 85% 费减备案", WHITE),
    ("T1 · 硬门禁", Inches(2.55), Inches(2.65), RUST, "递交专利 1+2 拿《受理通知书》", WHITE),
    ("T2 · 并行申报", Inches(3.65), Inches(2.95), CORAL, "专利 3 受理 + 2 套软著 0 元自办", WHITE),
    ("T3 · 论文解锁", Inches(4.75), Inches(3.85), BLUE, "顶刊投稿（晚于专利申请日）+ 三专业试点", WHITE),
    ("T4 · 实审拓展", Inches(5.75), Inches(6.5), BROWN, "专利 1–3 实审答复 OA + SCI/EI 论文 A–D 拓展投稿", WHITE),
    ("T5 · 教材开源", Inches(7.35), Inches(4.9), GREEN, "双元制新形态教材出版 + 12 章专著 + 非涉密模块开源", WHITE),
]
gy = Inches(2.6)
for tag, bx, bw, bf, blabel, btc in gantt_rows:
    txt(s, Inches(0.75), gy + Inches(0.05), Inches(1.32), Inches(0.36), tag, size=10.5, bold=True, color=INK, anchor=MSO_ANCHOR.MIDDLE)
    box(s, bx, gy, bw, Inches(0.45), fill=bf, line=None, radius=False)
    txt(s, bx + Inches(0.08), gy + Inches(0.04), bw - Inches(0.14), Inches(0.37), blabel,
        size=10.2, bold=True, color=btc, anchor=MSO_ANCHOR.MIDDLE)
    gy += Inches(0.56)

txt(s, Inches(0.75), Inches(6.18), Inches(11.83), Inches(0.58),
    "合规要点：① 软著申报统一勾选「未发表」，与发明专利并行无冲突；② 专利 1–3 附图须转 300 DPI 纯黑白线框图；③ 学生实证数据全量 SHA-256 脱敏（GB/T 35273）。",
    size=11, color=INK2, line_spacing=1.25)
footer(s, "Roadmap · 2026-12 to 2028-06", 10)


# ================= 11. 诚实缺口与下一阶段精准补齐 =================
s = add_slide()
kicker(s, "HONEST GAPS & ACTION PLAN · 钱与活精准对齐")
title(s, "当前 4 项真实技术缺口与 10 万元经费闭环")

gaps = [
    (Inches(0.75), Inches(1.62), "缺口 1 · KT 真实数据重训（攻克 AUC ≥ 0.75）",
     "现状：防泄漏协议下合成数据 DKT AUC=0.4713、BKT AUC=0.5127。\n"
     "闭环动作：启用阶段Ⅰ/Ⅱ RTX 4090 云算力（450 + 1,485 元）与教育数据清洗标注，结合 2027 春季三专业真实作答数据重训并补齐 LIME/SHAP 可解释输出。",
     RUST, RUST_SOFT),
    (Inches(6.8), Inches(1.62), "缺口 2 · 在线多模型 LLM 评测（≤30s / ≥85%）",
     "现状：当前 6 类资源生成通过率 0.967 属离线确定性模板模式。\n"
     "闭环动作：立即采购百炼/智谱 API（阶段Ⅰ 600 元 + 阶段Ⅱ 5,500 元）与在线推理 GPU，完成真实多模型在线耗时 ≤30s 与教师可用率 ≥85% 实测。",
     BLUE, BLUE_SOFT),
    (Inches(0.75), Inches(4.28), "缺口 3 · 外部校园接入与 33618 图谱扩容",
     "现状：数据中台 Pulsar+Outbox 已通，但外部 6+ 校园业务系统 Adapter 尚未编写，33618 岗位仅 50 个种子节点。\n"
     "闭环动作：依托阶段Ⅰ 33618 文献采购（1,339 元）与学生助研团队，将岗位图谱扩充至 ≥300 条并完成教务/超星等接口适配。",
     GREEN, GREEN_SOFT),
    (Inches(6.8), Inches(4.28), "缺口 4 · 官方递交受理与三专业实班试点",
     "现状：23 份 IP 交付物与 64 课时课程仓均已定稿，但官方受理与实班 A/B 试点待启动。\n"
     "闭环动作：2026-12 完成专利 1+2 递交锁日 → 2027-01 完成专利 3 与 2 套软著 0 元自办 → 2027 春季开展三专业 A/B 试点并正式投稿顶刊。",
     INK, WHITE),
]
for gx, gy, ghead, gbody, gline, gfill in gaps:
    card(s, gx, gy, Inches(5.78), Inches(2.38), ghead, gbody,
         head_size=13.5, body_size=11.2, fill=gfill, line=gline, head_color=gline, body_color=INK, line_spacing=1.28)

footer(s, "Readiness · Transparent Gap Closure", 11)


# ================= 12. 结尾 =================
s = add_slide()
kicker(s, "END · 千人千面 IP BLUEPRINT v2.0", y=Inches(1.65))
txt(s, Inches(0.75), Inches(2.2), Inches(11.83), Inches(2.1),
    "先专利受理，后论文开源\n让每一项真实创新，都沉淀为硬核 IP",
    size=42, bold=True, color=INK, align=PP_ALIGN.CENTER, line_spacing=1.25)

box(s, Inches(1.55), Inches(4.55), Inches(10.23), Inches(1.38), fill=WHITE, line=LINE, line_w=1.2)
txt(s, Inches(1.8), Inches(4.72), Inches(9.73), Inches(1.05),
    "核心交付物目录：deliverables/patents/（8 文件） · deliverables/software-copyright/（12 文件） · deliverables/paper/（3 文件）\n"
    "配套教材载体：plpp-dual-education-course/（64 课时全套）   ｜   策略总纲：docs/IP_STRATEGY_PLAN.md（v2.0）\n"
    "承担单位：重庆现代制造职业学院   ｜   更新日期：2026 年 12 月 3 日",
    size=11.8, color=INK2, align=PP_ALIGN.CENTER, line_spacing=1.45)

footer(s, "Thanks · 千人千面课题组", 12)

prs.save(OUT)
print(f"saved: {OUT} ({os.path.getsize(OUT)//1024} KB, {len(prs.slides)} slides)")
