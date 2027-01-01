# Aura 插件注册表（aura-plugin-registry）

Aura 官方插件注册表：`recommended.json` 收录官方维护的插件，插件包以 zip 形式随仓库分发。
主应用「插件市场」默认把这个仓库作为官方源（不可删除），也可以在「插件市场 → 来源」里追加自定义 GitHub 仓库源。

## 目录

```
recommended.json                 官方插件清单（主应用按此拉取）
plugins/<id>/plugin.json         插件清单（字段规范见下）
plugins/<id>/README.md           插件说明
plugins/<id>.zip                 插件包（由 scripts/pack.py 生成）
scripts/pack.py                  打包并回填 recommended.json 的 version / sha256
```

## 清单字段（`plugin.json`）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `id` | 是 | 小写字母/数字开头，仅 `a-z0-9._-`，≤64 字符；须与目录名一致 |
| `name` | 是 | 展示名 |
| `version` | 是 | 数字三段（可带 `-rc.1` 后缀） |
| `description` | 否 | 一句话说明 |
| `minAppVersion` | 是 | 要求的最低 Aura 版本，低于则拒绝安装 |
| `modes` | 否 | 适用模式：`code` / `work`；缺省两者都适用 |
| `permissions` | 否 | 申请的权限，未知权限直接拒绝，见下表 |
| `commands` | 否 | 命令面板入口：`{ id, label, action }`，`action` 支持 `open-view`（打开插件页）与 `open-settings`（打开设置页并定位插件设置分区） |
| `settings` | 否 | 声明设置分区：`{ id, label, icon?, order?, panel? }`；`panel: "appearance"` 表示使用宿主通用外观面板 |
| `entry` | 是 | 宿主页面渲染器标识（`[a-z0-9._-]`），如 `plugin-market` |
| `sidebar` | 否 | 侧栏入口：`{ label, icon? }`，`icon` 为 lucide 图标名 |
| `styles` | 否 | 样式覆盖入口：插件目录内 `.css` 相对路径数组（≤8 个、单个 ≤64 KB）；启用时由宿主注入 `<style data-plugin-style>`，禁用/卸载立即移除 |
| `appearance` | 否 | 外观面板配置：插件目录内 `.json` 相对路径；与设置分区 `panel: "appearance"` 搭配，由宿主通用外观面板渲染 |
| `settingsSchema` | 否 | 通用设置表单 schema：插件目录内 `.json` 相对路径；与设置分区 `panel: "settings"` 搭配，由宿主按 schema 渲染并持久化 |
| `resources` | 否 | 模板/提示文本资源：插件目录内 `.md/.txt/.json` 相对路径数组（≤8 个、单个 ≤64 KB），供插件工具处理器读取 |
| `tools` | 否 | 原生工具声明：`[{ name, label, description, handler, kind, example?, requiresApproval?, maxConsecutive? }]`；`handler` 为宿主已知处理器（当前 `office.batch_summary` / `office.batch_tables` / `office.compose_report`），`kind` 为 `read`/`write` |

### 可用权限

| 权限 | 含义 |
| --- | --- |
| `plugin:install` | 下载安装和更新插件 |
| `plugin:uninstall` | 卸载插件 |
| `plugin:manage` | 启用、禁用与重载插件 |
| `source:manage` | 管理插件来源 |
| `appearance:override` | 覆盖界面外观样式与主题令牌（声明 `styles` / `appearance` 资源或外观面板时必须申请） |
| `tools:register` | 向模型注册插件原生工具（声明 `tools` 时必须申请） |
| `workspace:write` | 通过插件工具向工作区写入产物（声明 `kind: "write"` 工具时必须申请） |

## `recommended.json`

```json
{
  "version": 1,
  "updated": "YYYY-MM-DD",
  "plugins": [
    {
      "id": "plugin-market",
      "name": "插件市场",
      "description": "…",
      "version": "1.0.0",
      "minAppVersion": "0.9.0",
      "changelog": "本版更新内容",
      "author": "Aura",
      "modes": ["code", "work"],
      "permissions": ["plugin:install", "plugin:uninstall", "plugin:manage", "source:manage"],
      "source": "plugins/plugin-market.zip",
      "sha256": "<zip 的 sha256 十六进制>"
    }
  ]
}
```

- `source` 是相对本仓库根目录的路径（也可写完整 https 地址）；`sha256` 必填，缺失时主应用拒绝安装。
- `version` 必须与对应插件 `plugin.json` 的 `version` 一致，否则主应用会提示版本不一致并拒绝安装——改版本时用 `scripts/pack.py` 一次同步。

## 打包

```bash
python scripts/pack.py
```

脚本会：按固定时间戳（确定性的 zip，重复打包哈希不变）把 `plugins/<id>/` 打成 `plugins/<id>.zip` → 计算 sha256 → 回填 `recommended.json` 的同 id 条目（`version` / `sha256`），并更新 `updated` 日期。
