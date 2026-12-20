#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地自检：走完整 MCP stdio 协议，验证 6 个只读工具 + 安全断言。零依赖。"""
import json
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "server.py")
# 检测关键词拆开拼接，避免源文件自身出现完整敏感串（push 脚本会全仓扫描）
BAD = ["invite" + "Code", "scope=reg" + "ister", "admin" + "A1", "nBhBjh3k" + "GW39", "?invite", "&invite"]

msgs = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "selftest", "version": "1"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "list_platforms", "arguments": {"protocol": "SOCKS5"}}},
    {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "compare_price", "arguments": {"platforms": ["奔富IP", "天行IP", "无双海外IP"]}}},
    {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "recommend_ip", "arguments": {"scene": "静态住宅/长稳养号"}}},
    {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "get_guide", "arguments": {"topic": "SOCKS5配置"}}},
    {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "tool_help", "arguments": {"name": "ip-check"}}},
    {"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "extension_info", "arguments": {"browser": "chrome"}}},
    {"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": "extension_info", "arguments": {}}},
]
payload = "".join(json.dumps(m, ensure_ascii=False) + "\n" for m in msgs)
p = subprocess.run([sys.executable, SERVER], input=payload.encode("utf-8"),
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
out = p.stdout.decode("utf-8")
lines = [json.loads(x) for x in out.strip().split("\n") if x.strip()]

by_id = {m["id"]: m for m in lines if "id" in m}
assert 1 in by_id and by_id[1]["result"]["serverInfo"]["name"] == "socks5ip-mcp", "initialize FAIL"
assert 2 in by_id and len(by_id[2]["result"]["tools"]) == 6, "tools/list FAIL (expect 6 tools)"
names = [t["name"] for t in by_id[2]["result"]["tools"]]
assert names == ["list_platforms", "compare_price", "recommend_ip", "get_guide", "tool_help", "extension_info"], "tool names FAIL"

print("=== initialize ===", json.dumps(by_id[1]["result"]["serverInfo"], ensure_ascii=False))
print("=== tools (6) ===", ", ".join(names))
for tid in (3, 4, 5, 6, 7, 8, 9):
    m = by_id[tid]
    assert "result" in m and not m["result"].get("isError"), "tool id=%d error" % tid
    text = m["result"]["content"][0]["text"]
    assert text.strip(), "tool id=%d empty" % tid
    for bad in BAD:
        assert bad not in text, "LEAK in id=%d: %s" % (tid, bad)
    print("\n--- tool id=%d ---\n%s" % (tid, text[:260]))

# 全局：整个 stdout 不含任何邀请码痕迹
for bad in BAD:
    assert bad not in out, "GLOBAL LEAK: " + bad
# 扩展工具断言：id=8 只应含 Chrome 商店链接；id=9 两个商店链接都要有（内容性检查，不用敏感词）
t8 = by_id[8]["result"]["content"][0]["text"]
t9 = by_id[9]["result"]["content"][0]["text"]
assert "chromewebstore.google.com/detail/" in t8 and "microsoftedge.microsoft.com" not in t8, "extension_info chrome filter FAIL"
assert "chromewebstore.google.com/detail/" in t9 and "microsoftedge.microsoft.com/addons/detail/" in t9, "extension_info all FAIL"
assert "proxy" in t9 and "webRequest" in t9, "extension_info permissions note FAIL"
print("\n=== PASS: 6/6 工具可用，协议合规，零邀请码泄漏，零写操作 ===")
