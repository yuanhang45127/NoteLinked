"""NoteLink MCP · 联网搜索服务器（Kimi 搜索源）。

把 NoteLink 的联网搜索 / 网页抓取剥成独立 stdio MCP，任何 MCP 客户端
（ZCode / Claude Desktop / Kimi Code…）都能直接挂载：
    python3 kimi_web_search_mcp.py

环境变量（同 nl_mcp 约定）：
- NOTELINK_BASE_URL  NoteLink 地址，默认 http://127.0.0.1:8020
- NOTELINK_TOKEN     站点访问令牌（服务器开启访问令牌时必填）
- NOTELINK_SESSION   用户会话令牌（多用户模式下必填，请求头 X-Session；
                     30 天有效，过期后在服务器上重新生成）
- NOTELINK_TIMEOUT   单请求超时秒数，默认 300

依赖 NoteLink 的「设置 → 联网搜索」配置（建议选 Kimi 搜索源，复用
Kimi Code 订阅，无需额外 API Key）。
"""
import os

import nl_mcp

# 多用户模式：把用户会话令牌注入每个请求（nl_mcp 默认只带站点令牌）
_SESSION = os.environ.get("NOTELINK_SESSION", "")
_orig_headers = nl_mcp._headers


def _headers_with_session(extra=None):
    h = _orig_headers(extra)
    if _SESSION and "X-Session" not in h:
        h["X-Session"] = _SESSION
    return h


nl_mcp._headers = _headers_with_session

from nl_mcp import MCPServer, NUM, P, STR, api_get, api_post, health_tool, main  # noqa: E402

server = MCPServer(
    "notelink-websearch",
    "NoteLink 联网搜索服务器：web_search 联网搜索（Kimi 搜索源）+ fetch_webpage 抓取网页正文。",
)
health_tool(server)


@server.tool("web_search", "联网搜索最新资料，返回标题、链接与摘要列表。", {
    "q": P(STR, "搜索关键词"),
    "max_results": P(NUM, "返回条数上限（1-20，缺省用 NoteLink 设置值）"),
}, ["q"])
def web_search(q, max_results=None):
    return api_get("/api/web/search", q=q, max_results=max_results)


@server.tool("fetch_webpage", "抓取一个网页的正文文本（标题 + 正文），用于展开搜索结果里的链接。", {
    "url": P(STR, "网页地址（http/https）"),
}, ["url"])
def fetch_webpage(url):
    return api_post("/api/web/fetch", {"url": url})


if __name__ == "__main__":
    main(server)
