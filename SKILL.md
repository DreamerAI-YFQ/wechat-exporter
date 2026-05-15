---
name: wechat-exporter
description: "微信公众号文章搜索、下载导出为 Markdown"
tags: [wechat, weixin, export, markdown]
---

# WeChat Article Exporter

Use the wechat-article-exporter API to search, list, and download WeChat public account articles.

## Authentication
All API requests require header: `X-Auth-Key: <API_KEY>`
API Key is stored in environment variable `WECHAT_API_KEY`.
Base URL: https://down.mptext.top

## API Endpoints

### Search public account
GET /api/public/v1/account?keyword=<keyword>

### Get article list (paginated)
GET /api/public/v1/article?fakeid=<fakeid>&begin=<offset>&size=<pagesize>

### Download article content
GET /api/public/v1/download?url=<article_url>&format=<html|markdown|text|json>

### Get account info by article URL
GET /api/public/v1/accountbyurl?url=<article_url>

### Verify API key
GET /api/public/v1/authkey

## Typical Workflow
1. Search account by keyword → get fakeid
2. Loop article list with pagination (begin=0, size=20, then begin=20, etc.) → collect all article URLs
3. Download each article with format=markdown → get content
4. Save to Obsidian vault at /mnt/c/Users/60920/Documents/Obsidian Vault/Formatted/

## Pitfalls
- **中文关键词必须 URL 编码**：curl 传 keyword 时中文要 encode（如 `keyword=%E5%8D%8A%E4%BD%9B%E4%BB%99%E4%BA%BA`），否则返回空结果。直接传 UTF-8 中文不行。
- **execute_code 中调用 hermes_tools 需显式 import**：`from hermes_tools import terminal, write_file`，不会自动注入。
- **download 接口返回纯文本，不是 JSON**：`/api/public/v1/download?format=markdown` 返回的是原始 markdown 内容（Content-Type: text/plain），不要尝试 `json.loads()`，直接把 response body 当字符串用。
- **个别文章的 markdown/text 导出会失真**：实测有些文章 `format=markdown` 只返回一段 CSS，`format=text` 甚至为空；这不是文章本身无内容。遇到这种情况应 fallback 到 `format=json`，优先使用 `content_noencode` / `desc` 作为正文，并从 `picture_page_info_list[*].cdn_url` 回填图片，避免把空壳文件写进 Obsidian。
- **导出内容前部有垃圾需要清理**：返回的 markdown 开头包含：
  - 第1行：微信 CSS 样式代码（`#js\_row\_immersive\_stream\_wrap { ... }`）
  - 封面图片 `![cover_image](...)`
  - 标题 + `====` 下划线
  - 作者行 `原创 lencx lencx [浮之静](javascript:void\(0\);)`（含 javascript 链接）
  - 微信阅读器 UI 元素："在小说阅读器读本章" / "去阅读" / "在小说阅读器中沉浸阅读"
  
  建议清理后加上 Obsidian frontmatter（见下方模板）。
- **文章日期应从 API 返回的 update_time（Unix 时间戳）转换**，不要手动填写，避免年份写错。示例：`datetime.fromtimestamp(1778136259).strftime("%Y-%m-%d")`。
- **Python 字符串中的中文引号（""）会导致 SyntaxError**：在 execute_code 的 Python 代码中，文章标题若含中文引号（如"认知投降"），需改用不含引号的写法或转义。

## Notes
- API Key expires every 4 days, re-scan QR to refresh
- Use `curl` or Python `requests` to call these APIs
- `GET /api/public/v1/authkey` 不能单独作为可用性判定：有时即使 authkey 接口可访问，后续 `/account` 仍会返回 `{"base_resp":{"ret":200003,"err_msg":"invalid session"}}`。实际批量导出前，至少再调用一次 `/account` 或其他业务接口确认 session 真的有效。
- 如果 `/account` / `/article` 返回 `ret=200003`、`err_msg=invalid session`，根因通常是 API key/session 已失效，不要继续重试下载接口，直接提示用户重新扫码刷新 key。
- 导出到 Obsidian 时建议使用标准 frontmatter 模板（见 templates/obsidian-frontmatter.md）
