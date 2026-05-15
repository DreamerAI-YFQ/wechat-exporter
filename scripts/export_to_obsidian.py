"""
批量导出微信公众号文章到 Obsidian，自动清理垃圾 + 添加 frontmatter。

用法：在 execute_code 中调用 export_articles(articles, output_dir)

articles 格式：
[
    {"title": "文章标题", "url": "https://mp.weixin.qq.com/s/xxx", "date": "2026-05-06"},
    ...
]
"""

from hermes_tools import terminal, write_file
import os


def clean_wechat_markdown(raw_content):
    """清理微信导出 markdown 的垃圾内容"""
    lines = raw_content.split("\n")
    clean_lines = []
    found_title = False
    j = 0

    while j < len(lines):
        line = lines[j].strip()

        # 跳过 CSS 行（第一行）
        if j == 0 and "max-width" in line:
            j += 1
            continue

        # 跳过封面图片
        if line.startswith("![cover_image]"):
            j += 1
            continue

        # 跳过标题和 ====
        if not found_title and line and not line.startswith("!") and not line.startswith("[") and "小说阅读器" not in line and "原创" not in line:
            if j + 1 < len(lines) and lines[j + 1].strip().startswith("===="):
                found_title = True
                j += 2
                continue

        # 跳过作者行（含 javascript 链接）
        if line.startswith("原创") and "javascript" in line:
            j += 1
            continue

        # 跳过小说阅读器相关
        if "小说阅读器" in line or line == "去阅读":
            j += 1
            continue

        clean_lines.append(lines[j])
        j += 1

    # 去掉开头空行
    while clean_lines and clean_lines[0].strip() == "":
        clean_lines.pop(0)

    return "\n".join(clean_lines)


def build_frontmatter(title, author, source, date, url, tags=None):
    """构建 Obsidian YAML frontmatter"""
    if tags is None:
        tags = ["wechat"]
    tags_str = ", ".join(tags)
    return f"""---
title: "{title}"
author: {author}
source: "{source}"
date: {date}
url: {url}
tags: [{tags_str}]
---

"""


def safe_filename(title):
    """生成安全文件名"""
    for ch in ['/', '\\', ':', '*', '?', '"', '<', '>', '|']:
        title = title.replace(ch, '-')
    return title + ".md"


def export_articles(articles, output_dir, author="lencx", source="微信公众号 - 浮之静"):
    """
    批量导出文章到指定目录。
    
    articles: [{"title": str, "url": str, "date": str}, ...]
    output_dir: 目标目录路径
    """
    os.makedirs(output_dir, exist_ok=True)
    results = []

    for i, article in enumerate(articles, 1):
        title = article["title"]
        url = article["url"]
        date = article["date"]

        r = terminal(f'curl -s -H "X-Auth-Key: $WECHAT_API_KEY" "https://down.mptext.top/api/public/v1/download?url={url}&format=markdown"')
        raw = r["output"]

        if not raw or len(raw) < 100:
            results.append(f"[{i}/{len(articles)}] FAIL: {title} (empty response)")
            continue

        cleaned = clean_wechat_markdown(raw)
        frontmatter = build_frontmatter(title, author, source, date, url)
        final = frontmatter + cleaned

        filename = safe_filename(title)
        filepath = os.path.join(output_dir, filename)
        write_file(filepath, final)
        results.append(f"[{i}/{len(articles)}] OK: {title} -> {filename}")

    return results
