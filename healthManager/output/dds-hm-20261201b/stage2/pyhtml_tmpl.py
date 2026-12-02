# -*- coding: utf-8 -*-
"""HTML template fragment (business-report, docx-ready, token-compliant CSS)."""

CSS_TOKENS = """  --typography-fontFamily-heading: 微软雅黑, Microsoft YaHei, PingFang SC;
  --typography-fontFamily-body: 微软雅黑, Microsoft YaHei, PingFang SC;
  --typography-fontSize-title: 26pt;
  --typography-fontSize-h1: 20pt;
  --typography-fontSize-h2: 13pt;
  --typography-fontSize-h3: 11pt;
  --typography-fontSize-h4: 10pt;
  --typography-fontSize-body: 10pt;
  --typography-fontSize-small: 9pt;
  --typography-lineHeight-body: 1.6;
  --typography-fontWeight-heading: 600;
  --color-primary: #1565C0;
  --color-secondary: #0288D1;
  --color-accent: #00897B;
  --color-text: #212121;
  --color-textSecondary: #616161;
  --color-heading: #1A237E;
  --color-border: #E0E0E0;
  --color-highlight: #F5F7FA;
  --color-background: #FFFFFF;
  --spacing-paragraph: 0.6em;
  --spacing-section: 2em;
  --spacing-block: 1em;
  --spacing-xs: 0.25em;
  --spacing-sm: 0.4em;
  --spacing-md: 0.6em;
  --spacing-lg: 0.8em;
  --spacing-xl: 1.2em;
  --spacing-indent-sm: 0.6em;
  --spacing-indent-list: 1.8em;
  --spacing-indent-toc: 1.5em;
  --spacing-cover-gap: 3em;
  --spacing-cover-bottom: 6em;
  --spacing-cell: 0.45em 0.6em;
  --spacing-inline-code: 0.05em 0.3em;
  --fs-code: 8.5pt;
  --fs-code-inline: 0.92em;
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="docx-page-size" content="A4">
<title>%(title)s 详细设计说明书</title>
<style>
@page { @bottom-center { content: counter(page); } }
@page cover { @bottom-center { content: none; } }
section[role="cover"] { page: cover; }
:root {
%(tokens)s
  --fs-title: var(--typography-fontSize-title, 26pt);
  --fs-h1: var(--typography-fontSize-h1, 20pt);
  --fs-h2: var(--typography-fontSize-h2, 13pt);
  --fs-h3: var(--typography-fontSize-h3, 11pt);
  --fs-h4: var(--typography-fontSize-h4, 10pt);
  --fs-body: var(--typography-fontSize-body, 10pt);
  --fs-small: var(--typography-fontSize-small, 9pt);
  --ff-heading: var(--typography-fontFamily-heading, "微软雅黑");
  --ff-body: var(--typography-fontFamily-body, "微软雅黑");
  --ff-mono: Consolas, "Source Code Pro", monospace;
  --lh-body: var(--typography-lineHeight-body, 1.6);
  --fw-heading: var(--typography-fontWeight-heading, 600);
  --color-muted: var(--color-textSecondary, #616161);
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: var(--ff-body); font-size: var(--fs-body); line-height: var(--lh-body); color: var(--color-text); background: var(--color-background); max-width: 15.6cm; margin: 0 auto; }

section[role="cover"] { min-height: 24cm; padding: 4cm 2.5cm; background: var(--color-highlight); }
.cover-brand { text-align: center; font-family: var(--ff-heading); font-size: var(--fs-h4); color: var(--color-primary); letter-spacing: 0.3em; margin-bottom: var(--spacing-cover-gap); }
.cover-category { text-align: center; font-family: var(--ff-heading); font-size: var(--fs-h3); color: var(--color-muted); margin-bottom: var(--spacing-block); }
section[role="cover"] h1 { text-align: center; font-family: var(--ff-heading); font-size: var(--fs-h1); font-weight: var(--fw-heading); color: var(--color-heading); line-height: 1.4; margin-bottom: var(--spacing-block); }
.cover-subtitle { text-align: center; font-family: var(--ff-heading); font-size: var(--fs-h2); color: var(--color-primary); margin-bottom: var(--spacing-cover-bottom); }
.cover-meta { text-align: center; font-size: var(--fs-small); color: var(--color-muted); }

.doc-toc { padding: var(--spacing-section) 0; border-bottom: 1px solid var(--color-border); }
.toc-title { font-family: var(--ff-heading); font-weight: var(--fw-heading); font-size: var(--fs-h2); color: var(--color-heading); margin-bottom: var(--spacing-lg); }
.toc-list { padding-left: var(--spacing-indent-toc); }
.toc-list li { margin-bottom: var(--spacing-sm); }
.toc-list a { color: var(--color-text); text-decoration: none; }

.executive-summary { margin: var(--spacing-section) 0; padding: var(--spacing-block) var(--spacing-xl); border-left: 4px solid var(--color-primary); background: var(--color-highlight); }
.summary-header h2 { font-family: var(--ff-heading); font-size: var(--fs-h2); color: var(--color-heading); margin-bottom: var(--spacing-md); }
.summary-body { font-size: var(--fs-body); }

.report-body { padding-top: var(--spacing-section); }
.report-body h2 { font-family: var(--ff-heading); font-size: var(--fs-h2); font-weight: var(--fw-heading); color: var(--color-heading); border-left: 4px solid var(--color-primary); padding-left: var(--spacing-indent-sm); margin-top: var(--spacing-section); margin-bottom: var(--spacing-paragraph); }
.report-body h3 { font-family: var(--ff-heading); font-size: var(--fs-h3); font-weight: var(--fw-heading); color: var(--color-primary); margin-top: var(--spacing-block); margin-bottom: var(--spacing-paragraph); }
.report-body h4 { font-size: var(--fs-h4); font-weight: var(--fw-heading); color: var(--color-text); margin-top: var(--spacing-block); margin-bottom: var(--spacing-paragraph); }
.report-body p { margin-bottom: var(--spacing-paragraph); text-align: justify; }
.report-body ul, .report-body ol { padding-left: var(--spacing-indent-list); margin-bottom: var(--spacing-paragraph); }
.report-body li { margin-bottom: var(--spacing-xs); }

table { width: 100%%; border-collapse: collapse; margin: var(--spacing-block) 0; font-size: var(--fs-small); }
th, td { border: 1px solid var(--color-border); padding: var(--spacing-cell); text-align: left; vertical-align: top; }
th { background: var(--color-highlight); color: var(--color-heading); font-weight: var(--fw-heading); }

pre.code-block { background: var(--color-highlight); border: 1px solid var(--color-border); padding: var(--spacing-lg); font-family: var(--ff-mono); font-size: var(--fs-code); line-height: 1.45; white-space: pre-wrap; margin: var(--spacing-block) 0; }
code { font-family: var(--ff-mono); font-size: var(--fs-code-inline); background: var(--color-highlight); padding: var(--spacing-inline-code); }
pre.code-block code { background: transparent; padding: 0; }

hr.section-divider { border: none; border-top: 1px solid var(--color-border); margin: var(--spacing-section) 0 0; }
</style>
</head>
<body>
<section role="cover">
  <p class="cover-brand">Neusoft</p>
  <p class="cover-category">综合实训项目文档</p>
  <h1>%(cover_title)s</h1>
  <p class="cover-subtitle">详 细 设 计 说 明 书</p>
  <div class="cover-meta">
    <p>东软居民健康管理慢病干预平台项目组 | 版本 %(version)s | 2026 年 12 月</p>
  </div>
</section>

<nav class="doc-toc" aria-label="文档目录">
  <p class="toc-title">目 录</p>
  <ol class="toc-list">
%(toc)s
  </ol>
</nav>

<section class="executive-summary">
  <div class="summary-header"><h2>文档摘要</h2></div>
  <table>
    <thead><tr><th>前端页面</th><th>功能模块</th><th>数据库表</th><th>REST 接口</th></tr></thead>
    <tbody><tr><td>9 个路由视图（Vue 3 + Pinia + Vue Router）</td><td>8 个（登录/首页/体征/报告/分析/计划/消息/设置）</td><td>12 张（MySQL 8.0）</td><td>40+ 个（Spring Security + JWT）</td></tr></tbody>
  </table>
  <div class="summary-body"><p>本文档依据前端原型与数据库脚本，按既定技术栈（前端 Vue 3 + Vite + Pinia + Vue Router + ECharts；后端 Spring Boot + MyBatis-Plus + Redis + Spring Security）给出系统的总体架构、12 张数据表结构、40 余个 REST 接口定义、Vue 3 页面组件设计、后端关键业务逻辑与 Redis Key 设计，并附出错处理、安全设计与部署测试要点，可直接作为编码与验收依据。</p></div>
</section>

<main class="report-body">
%(body)s
</main>
</body>
</html>
"""
