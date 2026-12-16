# devilmaycry812839668.github.io

个人学术主页与博客的源码仓库，通过 GitHub Pages 直接托管：**https://devilmaycry812839668.github.io/**

## 这是什么

原仓库只有一份静态 README，内容停留在 2023 年且已停止维护。本版本重建为一个纯静态学术主页，
采用 GitHub 上最流行的学术主页主题（al-folio / Academic Pages）的版式：左侧固定个人栏、
右侧内容区、深色/浅色主题切换、响应式布局，并参考 GitHub Primer 的视觉令牌配色。
零构建、零依赖，推上去即可访问。

## 页面结构

```
.
├── index.html            # 主页：简介、研究方向、学术指标、代表论文、动态、开源项目、联系
├── publications.html     # 全部论文列表（5 篇）与统计
├── blog.html             # 博客：论文要点与工程笔记
├── 404.html              # 自定义 404
├── assets/
│   ├── css/style.css     # 全部样式（含深色模式变量、响应式断点）
│   ├── js/main.js        # 主题切换、章节滚动高亮、年份
│   └── favicon.svg       # 站点图标
└── .nojekyll             # 绕过 Jekyll，按原样发布静态文件
```

## 内容来源

学术信息取自中国知网学者档案：<https://au.cnki.net/author/personalInfo/000069547124>

- 单位/职称：大连理工大学，助理工程师；学科：软件工程；研究领域：自动化技术
- 发文 5 篇，总被引 147、总下载 3157、H 指数 3（知网排名见页面）
- 论文条目均链接至期刊官网或知网原文

指标为 2026 年 12 月的快照，知网数据每日更新，如需同步请修改 `index.html` 与
`publications.html` 中的 `.stat-value` 数值。

## 本地预览

```bash
python3 -m http.server 8000
# 打开 http://localhost:8000
```

## 相关链接

- 技术博客（博客园）：https://www.cnblogs.com/devilmaycry812839668/
- 知网学者主页：https://au.cnki.net/author/personalInfo/000069547124
- Google Scholar：https://scholar.google.co.kr/citations?user=jHvm-VAAAAAJ&hl=en
- 代码仓库镜像：https://gitee.com/devilmaycry812839668

## 使用方式

页面内容均为手工维护的静态 HTML。修改文字直接编辑对应 `.html`；调整配色、字号、间距改
`assets/css/style.css` 顶部的 CSS 变量即可，无需改动任何模板逻辑。
