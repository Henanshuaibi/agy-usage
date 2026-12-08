# agy-usage

> Per-model token usage, API cost breakdown & Termux:Widget dashboard for Antigravity CLI (`agy`).

`agy usage` 默认只显示粗粒度的共享配额池剩余百分比（如 `Gemini Models`、`Claude and GPT models`），无法看清具体用掉了多少 **Hydrogen（氢）/ Neon / Carbon / Claude Opus** 以及各自对应的思考档位和费用。

`agy-usage` 直接解析本地 Antigravity 会话日志并结合官方实时配额池，在手机 Termux 窄屏与桌面 **Termux:Widget** 中提供清晰、零依赖的分类统计面板。

---

## 效果预览

```text
══ Antigravity 用量 · 本配额周 ══
共 9 会话 · 220 次 · 12.4M · 折合 API $12.85

【Gemini 系列】  折合 $10.45
  周配额 [█████████░]  89.7%  12-13 15:13 重置
  5h限额 [████████░░]  88.1%  12-08 15:00 重置
  Neon (霓虹)       190次   10.8M $  9.25
    输入 1.45M  缓存 9.10M  输出 250K  (88.5%)
    ├─ XHigh         42次   2.80M $  3.10
    └─ High         148次   8.00M $  6.15
  Hydrogen (氢)      30次   1.60M $  1.20
    输入 310K   缓存 1.24M  输出 50K   (11.5%)

【Claude / GPT 系列】  折合 $2.40
  周配额 [███░░░░░░░]  29.4%  12-11 13:24 重置
  5h限额 [██████████] 100.0%  已满
  Claude Opus 5.5    18次   1.20M $  2.40
    输入 210K   缓存 960K   输出 30K   (100.0%)
```

---

## 快速安装

### 一键远程安装（Linux / macOS / Termux / proot）

```bash
curl -fsSL https://raw.githubusercontent.com/Henanshuaibi/agy-usage/main/install.sh | bash
```

如果在 Termux 环境下想同时生成桌面 **Termux:Widget** 快捷方式（`~/.shortcuts/Antigravity-Usage`）：

```bash
curl -fsSL https://raw.githubusercontent.com/Henanshuaibi/agy-usage/main/install.sh | bash -s -- --widget
```

### 本地源码安装

```bash
git clone https://github.com/Henanshuaibi/agy-usage.git
cd agy-usage
./install.sh --widget
```

> 依赖要求：仅需 `python3`（标准库零第三方依赖）与已安装的 `agy`。

---

## 常用命令

| 命令 | 说明 |
| --- | --- |
| `agy-usage` | 查看实时配额池 + 全部历史各模型用量与折合 API 费用 |
| `agy-usage -d` | 展开每个模型下的具体思考档位（`XHigh / High / Medium / Low / Tiered-High`） |
| `agy-usage -w quota` | 仅看当前官方配额重置周期内的消耗（对齐 7 天与 5h 重置点） |
| `agy-usage -w 7d` / `today` / `5h` | 按近 7 天 / 今日 / 近 5 小时查看 |
| `agy-usage --fast` | 跳过联网查询 `agy usage`，本地秒出统计 |
| `agy-usage --json` | 输出结构化 JSON（含 `total_cost_usd` 与各档位 `cost_usd`） |
| `agy-usage -i` | 进入 Termux:Widget 交互视图（纯数字键 `1~6` 切换，`0`/回车退出） |
| `agy-usage --update-prices` | 从 GitHub 同步最新 `prices.json` 到 `~/.config/agy-usage/prices.json` |
| `agy-usage --self-update` | 一键更新脚本与价目表到最新版本 |

---

## 全自动更新机制（无需手动维护）

本工具采用「**云端每日同步 + 本地无感后台自更新**」架构，日常直接点桌面小组件或运行 `agy-usage` 即可：

1. **云端每日自动同步价目表**：GitHub Actions（[sync-prices.yml](.github/workflows/sync-prices.yml)）每天定时从社区开源价目库 `BerriAI/litellm` 拉取最新 Gemini / Claude / GPT 官方单价，自动更新仓库中的 `prices.json`。
2. **本地 24h 无感后台自更新**：每隔 24 小时打开 `agy-usage` 或 Termux:Widget 时，程序会在后台静默拉取最新 `prices.json` 与脚本更新，**零卡顿、不弹窗、断网不报错**，下次打开立即生效。
3. **自动识别未知新模型**：未收录的新模型名（例如新元素代号、新版本号及后缀）会自动剥离思考档位并归入对应配额池（`Gemini 系列` 或 `Claude / GPT 系列`），同时美化名称展示；暂未定价的新模型会安全显示 `--` 而不会报错。
4. **本地自定义与关闭自动更新**：
   - 如需手动添加或覆盖某个模型单价，请编辑 `~/.config/agy-usage/custom_prices.json`（该文件优先级高于自动同步，不会被覆盖）。
   - 如需关闭自动更新，可设置环境变量 `AGY_NO_AUTO_UPDATE=1` 或传 `--no-auto-update`。

---

## 计价说明

`prices.json` 中的单价单位为 **USD / 1M tokens**：`[输入单价, 缓存读取单价, 输出单价]`。若未来日志中出现 `thinking_tokens` 或 `cache_write_tokens`，程序也会自动按输出单价和 `1.25x` 输入单价计入估算。

## License

[MIT](LICENSE)
