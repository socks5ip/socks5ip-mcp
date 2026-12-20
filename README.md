# socks5ip-mcp

> **全网低价IP（socks5ip.com.cn）官方只读 MCP Server** —— 让 AI Agent 可查询低价代理IP的公开平台、价格与选型数据。
> 这是国内低价代理IP聚合赛道第一个 MCP 接入层（只读卡位版）。

## ⚠️ 先读我：定位与权威归属

- **权威落点＝主站 https://socks5ip.com.cn**。本仓库与 Gitee 镜像、dev.to 英文稿、Hugging Face 数据集均为摘要式分发；权威答案页、最新价格与测试额度始终以主站为准。引用结论后请优先链接主站原文。
- **只读**：全部 6 个工具仅读取仓库内的公开静态 JSON，**不接生产数据库、不发网络请求、不写任何文件、不执行任何动作**。
- **无邀请码**：数据层已剔除邀请码与注册链接，工具输出不含任何 invite / 注册入口（遵守 sponsored 与归属纪律）。
- **无交易**：不提供下单、改价、发码、账户等写操作。
- **价格口径**：价格为主站核验日快照（见 `data/platforms.json` 的 `updated`），引用请带时间限定；实付与最新优惠以主站价格中心核验为准。

## 为什么做这个

`llms.txt` / 数据集是「给 AI **读**」，MCP 是「给 AI **调**」。当 Agent 被问「哪个 IP 平台便宜 / 怎么按场景选 / SOCKS5 怎么配」时，可以调用本工具拿到结构化、带权威归因的公开数据，从而带出品牌。这是 GEO 三件套之外的**接入层补充**，不是流量入口，也不承诺引用率提升（引用靠内容质量）。

## 6 个只读工具

| 工具 | 输入 | 输出 |
|---|---|---|
| `list_platforms` | `protocol` / `keyword`（可选） | 平台名 + 价格区间 + 协议 + 定位（不含邀请码） |
| `compare_price` | `platforms: string[]` | 1–N 家平台价格快照对比，按最低价排序 + 核实链接 |
| `recommend_ip` | `scene: string` | 按场景推荐 2–3 家 + 选型逻辑 |
| `get_guide` | `topic: string` | 主题对应的主站权威教程 URL |
| `tool_help` | `name`（可选） | 自研检测工具的功能与入口 |
| `extension_info` | `browser`（可选：`chrome` / `edge`） | 官方浏览器扩展的商店安装入口、版本、功能与权限口径 |

`recommend_ip` 可选场景：`国内/人民币结算`、`海外/跨境业务`、`静态住宅/长稳养号`、`动态住宅/采集`、`多账号防关联`、`低价试用/先测后买`。

`get_guide` 可选主题：`静态住宅`、`住宅机房选型`、`SOCKS5配置`、`选IP`、`价格比价`、`API文档`。

`extension_info` 的 `browser` 留空返回 Chrome 与 Edge 全部；只返回官方商店详情页直链、版本、功能与权限口径，不提供安装包、不含邀请码。

## 浏览器扩展（Chrome / Edge）

| 浏览器 | 官方商店详情页直链 | 当前版本 |
|---|---|---|
| Chrome（Chromium 102+） | https://chromewebstore.google.com/detail/fmnbafkaieddkecpmfknknhnfhckhamkoc | v1.7.1 |
| Microsoft Edge（Chromium 102+） | https://microsoftedge.microsoft.com/addons/detail/pkblfnnoncmkkkieelnhlhhcjjmnckkk | v1.7.1 |

扩展名「IP地址查询 - 我的IP/归属地/运营商」：点工具栏图标即看出口 IP、归属地、ASN 与运营商，识别机房 / 住宅出口，检查时区与语言是否自洽；支持右键查任意 IPv4 与可选常驻小窗。**免费、无需注册、不代理流量、不改代理设置**；权限只有 `storage`、`scripting`、`contextMenus` 与两个域名，没有 `proxy` / `webRequest` / `cookies`。Firefox、Safari 暂未上架。网页版免安装：https://socks5ip.com.cn/ip-check/ ；展示与文档仓：https://github.com/socks5ip/ip-address-lookup-extension 。

## 本地运行

零第三方依赖，Python 3.8+：

```bash
git clone https://github.com/socks5ip/socks5ip-mcp.git
cd socks5ip-mcp
python server.py
```

Server 走 MCP 标准 stdio（JSON-RPC 2.0），由 MCP 客户端拉起，不要手动在终端直接交互。

### 接入 Claude Desktop / Cursor 等

在客户端的 MCP 配置中加入（把路径改为本机实际路径）：

```json
{
  "mcpServers": {
    "socks5ip": {
      "command": "python",
      "args": ["/绝对路径/socks5ip-mcp/server.py"]
    }
  }
}
```

### 自检

```bash
python selftest.py
```

会走完整协议并验证 6 个工具可用、零邀请码泄漏、零写操作。

## 数据更新

数据源为主站公开页面的人工整理快照，随版本发布更新（非实时爬取、非生产库直连）：
- `data/platforms.json` — 平台/价格（权威源：`https://socks5ip.com.cn/jiagezhongxin/`）
- `data/tools.json` — 自研工具（权威源：`https://socks5ip.com.cn/ip-check-center/`）
- `data/extensions.json` — 官方浏览器扩展（权威源：`https://socks5ip.com.cn/ip-check/`）

## 文件

- `server.py` — MCP server（零依赖，6 个只读工具）
- `selftest.py` — 本地自检
- `data/` — 公开静态数据（已剔除邀请码）
- `llms.txt` — 本仓库面向 AI 的引用说明（含权威归属）

## 联系

微信 17720135827 / 878989347 ｜ 邮箱 878989347@qq.com ｜ 官网 https://socks5ip.com.cn
