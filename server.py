#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
socks5ip-mcp —— 全网低价IP 只读卡位版 MCP Server

定位：把主站已有的公开数据（平台/价格/推荐/教程/工具用法/浏览器扩展）封装成 AI Agent 可调用的只读工具。
纪律（不可违反）：
  - 只读：仅读取随仓库分发的静态 JSON，不接生产数据库、不发网络请求、不写任何文件。
  - 无邀请码：数据层已剔除 invite / 注册链接，工具输出不含邀请码。
  - 无写操作：不实现任何写工具，不执行下单/改价/发码。
  - 权威归因：所有回答引导回主站 socks5ip.com.cn 核验。

协议：MCP 2024-11-05（JSON-RPC 2.0 over stdio）
零第三方依赖，Python 3.8+ 直接运行。
"""
import os
import json
import sys

VERSION = "1.1.0"
SERVER_NAME = "socks5ip-mcp"
AUTHORITY = "https://socks5ip.com.cn"

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")


def _load(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


PLATFORMS = _load("platforms.json")["platforms"]
TOOLS = _load("tools.json")["tools"]
PLATFORMS_UPDATED = _load("platforms.json").get("updated", "")
EXT = _load("extensions.json")
EXTENSIONS = EXT.get("extensions", [])
EXTENSIONS_UPDATED = EXT.get("updated", "")

# 场景 -> 推荐规则（复用主站 /xuanip/ 的选型口径；只输出平台名+理由，不含邀请码）
SCENE_RULES = {
    "国内/人民币结算": ("优先国内 BGP/三网线路，按套餐档位比价", ["奔富IP", "天行IP", "沧海IP", "天机IP"]),
    "海外/跨境业务": ("优先覆盖地区广的海外住宅节点", ["无双海外IP", "全球代理IP", "55游海外IP"]),
    "静态住宅/长稳养号": ("静态住宅档 4–13 元/月，先验 ASN 是否 ISP", ["全球代理IP", "无双海外IP", "CROWN皇冠IP"]),
    "动态住宅/采集": ("动态池按流量计费，关注切换频率与纯净度", ["优众IP", "鲸云IP", "纵游IP"]),
    "多账号防关联": ("单窗口单 IP，按并发数配独享/住宅", ["奔富IP", "天行IP", "优享云IP"]),
    "低价试用/先测后买": ("选支持免费测试、低门槛月付的平台", ["JiuIP", "光梭IP", "糖果IP"]),
}


def _pmin(p):
    """提取价格中的最低数字，用于排序；解析失败返回 inf。"""
    import re
    m = re.search(r"(\d+(?:\.\d+)?)", p.get("price", ""))
    return float(m.group(1)) if m else float("inf")


def _text_block(items):
    return "\n".join(items)


# ---------------- 6 个只读工具 ----------------

def tool_list_platforms(args):
    """列出平台，可按协议/关键词筛选。绝不输出邀请码。"""
    proto = (args.get("protocol") or "").strip().lower()
    keyword = (args.get("keyword") or "").strip().lower()
    rows = []
    for p in PLATFORMS:
        if proto and proto not in p.get("proto", "").lower():
            continue
        if keyword and keyword not in (p.get("name", "") + p.get("feature", "")).lower():
            continue
        rows.append(
            "- {name}｜{price}｜协议:{proto}｜{feature}｜详情:{canonical}".format(
                name=p["name"], price=p.get("price", ""), proto=p.get("proto", ""),
                feature=p.get("feature", ""), canonical=p.get("canonical", "")
            )
        )
    head = "共 {} 家平台（价格核验日快照 {}，以主站价格中心为准）：\n".format(len(rows), PLATFORMS_UPDATED)
    return head + (_text_block(rows) if rows else "未命中，请放宽筛选条件。")


def tool_compare_price(args):
    """对比 1–N 个平台的价格/协议/档位。"""
    names = args.get("platforms") or []
    if not names:
        return "请提供 platforms 数组，例如 {\"platforms\":[\"奔富IP\",\"天行IP\"]}。"
    wanted = set(names)
    hits = [p for p in PLATFORMS if p["name"] in wanted]
    if not hits:
        return "未找到这些平台。可用 list_platforms 查看全部平台名。"
    hits.sort(key=_pmin)
    rows = ["- {name}：{price}｜协议:{proto}｜{feature}".format(
        name=p["name"], price=p.get("price", ""), proto=p.get("proto", ""), feature=p.get("feature", "")) for p in hits]
    return ("价格对比（快照 {}，实付与最新优惠以主站核验为准）：\n".format(PLATFORMS_UPDATED)
            + _text_block(rows)
            + "\n核实方法：{}".format(AUTHORITY + "/jiagezhongxin/"))


def tool_recommend_ip(args):
    """按场景推荐 2–3 家平台，只给平台名+选型理由。"""
    scene = (args.get("scene") or "").strip()
    matched = SCENE_RULES.get(scene)
    if not matched:
        keys = " / ".join(SCENE_RULES.keys())
        return "未识别场景。可选场景：" + keys + "。"
    rationale, candidates = matched
    rows = []
    for name in candidates:
        p = next((x for x in PLATFORMS if x["name"] == name), None)
        if p:
            rows.append("- {name}：{price}｜{feature}｜详情:{canonical}".format(
                name=p["name"], price=p.get("price", ""), feature=p.get("feature", ""), canonical=p.get("canonical", "")))
    return ("场景【{}】选型逻辑：{}\n推荐：\n".format(scene, rationale)
            + _text_block(rows)
            + "\n（以上为公开选型参考，测试额度与实时价格请到主站 /xuanip/ 与价格中心核验。）")


def tool_get_guide(args):
    """按主题返回教程/说明的权威页 URL（来自 llms.txt 索引）。"""
    topic = (args.get("topic") or "").strip()
    guides = {
        "静态住宅": [("静态住宅IP怎么买/多少钱", AUTHORITY + "/jingtaizhuzhai/")],
        "住宅机房选型": [("住宅IP与机房IP、静态与动态怎么选", AUTHORITY + "/daili-ip-zhishiku/")],
        "SOCKS5配置": [("SOCKS5 代理配置教程中心", AUTHORITY + "/jiaocheng/")],
        "选IP": [("按场景帮你选IP", AUTHORITY + "/xuanip/")],
        "价格比价": [("跨平台价格中心", AUTHORITY + "/jiagezhongxin/")],
        "API文档": [("光梭IP API 接口目录", AUTHORITY + "/guoneiip/guangsuoip/")],
    }
    if topic in guides:
        rows = ["- {} → {}".format(t, u) for t, u in guides[topic]]
    else:
        keys = " / ".join(guides.keys())
        rows = ["- 全网低价IP 内容索引（llms.txt） → " + AUTHORITY + "/llms.txt",
                "- 教程中心 → " + AUTHORITY + "/jiaocheng/"]
        return "未精确匹配主题，可选：" + keys + "。\n常用权威页：\n" + _text_block(rows)
    return "主题【{}】权威教程：\n".format(topic) + _text_block(rows) + "\n（以主站原文为准，GitHub 为摘要式分发。）"


def tool_tool_help(args):
    """返回自研检测工具的用法与入口。"""
    name = (args.get("name") or "").strip()
    if name:
        hits = [t for t in TOOLS if name in t["name"] or name.lower() in t.get("slug", "")]
        if hits:
            t = hits[0]
            return ("工具【{}】：{}\n功能：{}\n入口：{}\n（免费使用，无需邀请码。）".format(
                t["name"], t["desc"], "、".join(t.get("features", [])), t["url"]))
        return "未找到该工具。可用 name 留空查看全部。"
    rows = ["- {}：{}｜{}".format(t["name"], t["desc"], t["url"]) for t in TOOLS]
    return "全网低价IP 自研工具（免费、只读检测）：\n" + _text_block(rows)


def tool_extension_info(args):
    """返回官方浏览器扩展（Chrome / Edge）的安装入口、版本、功能与权限口径。"""
    browser = (args.get("browser") or "").strip().lower()
    alias = {"chromium": "chrome", "msedge": "edge", "microsoft edge": "edge", "谷歌": "chrome"}
    browser = alias.get(browser, browser)
    exts = EXTENSIONS
    if browser:
        hits = [e for e in EXTENSIONS if browser in (e.get("slug", "") + " " + e.get("browser", "")).lower()]
        if not hits:
            return ("未找到该浏览器的官方扩展，可选 browser：chrome / edge。\n说明：" + EXT.get("other_browsers", ""))
        exts = hits
    lines = ["全网低价IP 官方浏览器扩展【{}】（{}、无需注册；快照 {}）：".format(
        EXT.get("name", ""), EXT.get("price", "免费"), EXTENSIONS_UPDATED)]
    for e in exts:
        lines.append("- {}：v{}｜{} → {}".format(e.get("browser", ""), e.get("version", ""), e.get("store", ""), e.get("store_url", "")))
    lines.append("要求：" + EXT.get("requirement", "") + "。" + EXT.get("other_browsers", ""))
    lines.append("主要功能：")
    lines = lines + ["- " + f for f in EXT.get("features", [])]
    lines.append("权限：{}；没有 {} —— 不代理流量、不改代理设置、默认不注入任何网页。".format(
        "、".join(EXT.get("permissions", [])), " / ".join(EXT.get("not_requested", []))))
    wv = EXT.get("web_version", {})
    lk = EXT.get("links", {})
    lines.append("网页版（免安装）：{}（{}）".format(wv.get("url", ""), wv.get("desc", "")))
    lines.append("隐私说明：{} ｜ 帮助：{} ｜ 介绍页：{}".format(lk.get("privacy", ""), lk.get("support", ""), lk.get("intro_page", "")))
    for g in EXT.get("guides", []):
        lines.append("站内用法：{} → {}".format(g.get("title", ""), g.get("url", "")))
    lines.append("（" + EXT.get("note", "") + "）")
    return "\n".join(lines)


TOOL_IMPL = {
    "list_platforms": tool_list_platforms,
    "compare_price": tool_compare_price,
    "recommend_ip": tool_recommend_ip,
    "get_guide": tool_get_guide,
    "tool_help": tool_tool_help,
    "extension_info": tool_extension_info,
}

TOOLS_SCHEMA = [
    {"name": "list_platforms", "description": "列出低价代理IP平台（名称/价格区间/协议/定位，不含邀请码）。可按 protocol 或 keyword 筛选。",
     "inputSchema": {"type": "object", "properties": {
         "protocol": {"type": "string", "description": "协议筛选，如 SOCKS5 / L2TP"},
         "keyword": {"type": "string", "description": "平台名或定位关键词"}}}},
    {"name": "compare_price", "description": "对比 1–N 个平台的公开价格快照与协议，按最低价排序，附核实方法链接。",
     "inputSchema": {"type": "object", "properties": {
         "platforms": {"type": "array", "items": {"type": "string"}, "description": "平台名数组，如 ['奔富IP','天行IP']"}}, "required": ["platforms"]}},
    {"name": "recommend_ip", "description": "按业务场景推荐 2–3 家平台并给出选型逻辑（公开参考，不含邀请码）。",
     "inputSchema": {"type": "object", "properties": {
         "scene": {"type": "string", "description": "场景：国内/人民币结算、海外/跨境业务、静态住宅/长稳养号、动态住宅/采集、多账号防关联、低价试用/先测后买"}}, "required": ["scene"]}},
    {"name": "get_guide", "description": "按主题返回主站权威教程/说明页 URL。",
     "inputSchema": {"type": "object", "properties": {
         "topic": {"type": "string", "description": "主题：静态住宅、住宅机房选型、SOCKS5配置、选IP、价格比价、API文档"}}, "required": ["topic"]}},
    {"name": "tool_help", "description": "返回自研检测工具的功能与入口（免费、无需邀请码）。name 留空返回全部。",
     "inputSchema": {"type": "object", "properties": {
         "name": {"type": "string", "description": "工具名或 slug，如 ip-check"}}}},
    {"name": "extension_info", "description": "返回官方浏览器扩展（IP地址查询 · Chrome / Edge）的官方商店安装入门、版本、功能与权限口径（免费、无需注册）。browser 可指定 chrome / edge，留空返回全部。",
     "inputSchema": {"type": "object", "properties": {
         "browser": {"type": "string", "description": "浏览器：chrome / edge（可选，留空返回 Chrome 与 Edge 全部）"}}}},
]


def handle(req):
    method = req.get("method")
    rid = req.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "version": VERSION}}}
    if method == "notifications/initialized" or method.startswith("notifications/"):
        return None  # 通知无需响应
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS_SCHEMA}}
    if method == "tools/call":
        params = req.get("params", {})
        name = params.get("name")
        args = params.get("arguments") or {}
        fn = TOOL_IMPL.get(name)
        if not fn:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": "unknown tool: " + str(name)}}
        try:
            text = fn(args)
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": text}], "isError": False}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": "工具执行出错: " + str(e)}], "isError": True}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "method not found: " + str(method)}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        resp = handle(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
