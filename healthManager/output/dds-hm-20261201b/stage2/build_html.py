# -*- coding: utf-8 -*-
"""final_draft.md -> formatted HTML (business-report style, docx-ready).
Baked-in fixes: token-compliant CSS (no bare values) + heading lead-in injection."""
import re, html, os, sys

SRC = r'D:\healthManager\output\dds-hm-20261201\stage1\final_draft.md'
OUT = os.path.join(os.path.dirname(__file__), 'formatted-详细设计说明书.html')
VERSION = sys.argv[1] if len(sys.argv) > 1 else 'V1.1'

src = open(SRC, encoding='utf-8').read()
lines = src.split('\n')

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    return s

i = 0
title = ''
chapters = []
cur, cur_title, n_h2 = [], None, 0

def close_chapter():
    global cur, cur_title
    if cur_title is not None:
        chapters.append((cur_title, '\n'.join(cur)))
    cur, cur_title = [], None

while i < len(lines):
    s = lines[i].strip()
    if not s:
        i += 1; continue
    if s.startswith('```'):
        buf = []
        i += 1
        while i < len(lines) and not lines[i].strip().startswith('```'):
            buf.append(lines[i]); i += 1
        i += 1
        cur.append('<pre class="code-block"><code>%s</code></pre>' % html.escape('\n'.join(buf), quote=False))
        continue
    if s.startswith('|'):
        tbl = []
        while i < len(lines) and lines[i].strip().startswith('|'):
            tbl.append(lines[i].strip()); i += 1
        rows = []
        for r in tbl:
            cells = [c.strip() for c in r.strip('|').split('|')]
            if all(re.fullmatch(r':?-{3,}:?', c) for c in cells):
                continue
            rows.append(cells)
        h = ['<table>', '<thead><tr>'] + ['<th>%s</th>' % inline(c) for c in rows[0]] + ['</tr></thead><tbody>']
        for r in rows[1:]:
            h.append('<tr>' + ''.join('<td>%s</td>' % inline(c) for c in r) + '</tr>')
        h.append('</tbody></table>')
        cur.append('\n'.join(h))
        continue
    m = re.match(r'^(#{1,4})\s+(.*)$', s)
    if m:
        level, text = len(m.group(1)), m.group(2).strip()
        if level == 1:
            title = text; i += 1; continue
        if level == 2:
            close_chapter()
            n_h2 += 1
            cur_title = text
            cur.append('<h2 id="section-%d">%s</h2>' % (n_h2, inline(text)))
            i += 1; continue
        if level == 3:
            cur.append('<h3>%s</h3>' % inline(text)); i += 1; continue
        cur.append('<h4>%s</h4>' % inline(text)); i += 1; continue
    if re.match(r'^[-*]\s+', s) or re.match(r'^\d+\.\s+', s):
        ordered = bool(re.match(r'^\d+\.\s+', s))
        items = []
        while i < len(lines):
            t = lines[i].strip()
            if ordered and re.match(r'^\d+\.\s+', t):
                items.append(re.sub(r'^\d+\.\s+', '', t)); i += 1
            elif (not ordered) and re.match(r'^[-*]\s+', t):
                items.append(re.sub(r'^[-*]\s+', '', t)); i += 1
            else:
                break
        tag = 'ol' if ordered else 'ul'
        cur.append('<%s>%s</%s>' % (tag, ''.join('<li>%s</li>' % inline(x) for x in items), tag))
        continue
    cur.append('<p>%s</p>' % inline(s))
    i += 1
close_chapter()

# ---- heading lead-in injection (review TQ-03 fix) ----
INTROS = {
    '总体设计': '本章从系统架构、技术选型、功能模块划分与运行环境四个方面给出系统设计全貌。',
    '数据库设计': '本章给出数据库概况、实体关系说明，以及 12 张表的字段级详细定义与索引建议。',
    '接口设计': '本章首先约定接口风格、认证方式与统一响应结构，再按功能模块给出接口清单与处理逻辑。',
    '前端详细设计': '本章覆盖 Vue 3 工程的页面结构总览、全局布局与公共机制，并选取关键页面说明交互设计。',
    '后端模块详细设计': '本章定义后端分层与包结构，并给出核心业务的处理规则与 Redis Key 设计。',
    '出错处理与安全设计': '本章分别给出系统异常处理策略与安全防护措施。',
    '系统部署与测试要点': '本章给出系统部署步骤与验收测试要点。',
    '表结构详细设计': '以下按表逐一给出字段类型、约束与业务含义。',
    '关键页面交互设计': '选取交互最复杂的页面，逐一说明其交互细节与数据流。',
    '关键业务逻辑': '以下给出体征统计、风险评估、计划进度、打卡成就等核心业务的处理规则。',
    '登录认证': '本模块覆盖账号登录、验证码登录、注册与退出，是全部接口的鉴权入口。',
    '首页概览': '本模块为用户提供今日体征速览与健康打卡入口。',
    '体征监测': '本模块承载体征数据的趋势展示、统计与手动录入。',
    '健康报告': '本模块管理体检报告与健康评估报告的查看、下载与归档。',
    '健康分析': '本模块提供趋势分析、慢病风险评估与健康画像三类分析能力。',
    '干预计划': '本模块覆盖计划库浏览、计划加入、任务勾选与成效评估的完整闭环。',
    '消息通知': '本模块负责站内消息的生成、筛选与已读回执。',
    '用户与设置': '本模块提供个人资料维护、偏好设置与成就查询。',
    '出错处理': '通过全局异常处理器与参数校验体系，保证错误响应的一致性与安全性。',
    '安全设计': '从密码存储、认证授权、越权防护到接口防刷的系统性安全措施如下。',
    '权限与角色（Spring Security）': '本节给出 Spring Security 配置要点与三级角色权限矩阵。',
}
FALLBACK = {'h2': '以下各节给出本部分的具体设计内容。', 'h3': '本节内容如下。', 'h4': '具体说明如下。'}

toc = '\n'.join('<li><a href="#section-%d">%s</a></li>' % (n + 1, html.escape(t)) for n, (t, _) in enumerate(chapters))
body_html = '\n<hr class="section-divider">\n'.join(c for _, c in chapters)
body_html = re.sub(r'<h2([^>]*)>([^<]+)</h2>\s*<h3', lambda m: '<h2%s>%s</h2>\n<p>%s</p>\n<h3' % (
    m.group(1), m.group(2), INTROS.get(re.sub(r'^[\d\s\.、]+', '', m.group(2)).strip(), FALLBACK['h2'])), body_html)
pat_any = re.compile(r'<h([234])([^>]*)>([^<]+)</h[234]>\s*(<h[234])')
for _ in range(4):
    body_html = pat_any.sub(lambda m: '<h%s%s>%s</h%s>\n<p>%s</p>\n%s' % (
        m.group(1), m.group(2), m.group(3), m.group(1),
        INTROS.get(re.sub(r'^[\d\s\.、]+', '', m.group(3)).strip(), FALLBACK['h' + m.group(1)]), m.group(4)), body_html)

from pyhtml_tmpl import TEMPLATE
out = TEMPLATE % {
    'tokens': '', 'title': html.escape(title), 'cover_title': html.escape(title),
    'toc': toc, 'body': body_html, 'version': VERSION,
}
open(OUT, 'w', encoding='utf-8').write(out)
print('written', len(out), 'chars;', len(chapters), 'chapters')
