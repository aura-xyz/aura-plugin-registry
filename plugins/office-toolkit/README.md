# 办公工具箱（office-toolkit）

Aura 官方插件，面向 **Aura Work** 的办公增强：不是单纯 Skill，而是向宿主注册**原生工具**与设置分区，工具走统一校验、权限、审批与结果裁剪链路。

## 功能

- **批量文档摘要**（`office_batch_summary`，只读）：对选定/拖入的 `.md / .txt / .docx / .xlsx / .pdf` 或目录内文档批量解析（复用本地 `docparse`，单文件 8 秒超时、大小/字符上限、整批 45 秒预算），按设置的摘要长度输出 Markdown 或纯文本摘要；逐文件失败原因明确列出，全部失败返回可读错误。
- **批量表格提取**（`office_batch_tables`，只读）：从 `.xlsx` 工作表或 Markdown 文档表格批量提取数据并输出 Markdown 表格；docx/pdf 未识别到结构化表格时附正文节选并注明。
- **周报 / 会议纪要生成**（`office_compose_report`，写入）：结合 `notes`、参考文档（`source_paths` 或按 `dir` 扫描）与插件包内模板（`templates/weekly-report.md` / `templates/meeting-notes.md`）生成固定结构文档；默认自动写入当前工作区的产物目录（如 `outputs/`），文件会出现在右侧「文档产物」面板。
- **设置分区**：设置 → **办公工具箱**，可配置默认输出格式（Markdown / 纯文本）、批量文件上限（1–20）、摘要长度、默认模板、是否自动写入产物目录、产物目录、忽略目录；设置持久化到后端 DB，保存后下一次工具调用立即生效。

## 权限

| 权限 | 用途 |
| --- | --- |
| `tools:register` | 向模型注册插件原生工具 |
| `workspace:write` | 通过插件工具向工作区写入产物文件 |

## 模式与审批

- 清单 `modes: ["work"]`：只在 **Aura Work** 注册工具、显示设置分区与命令面板入口；**Aura Code** 下不注册工具、不显示不适用入口，不越权。
- 不引入 `run_script` 等命令执行能力；读类工具只访问工作区与授权目录（`AccessScope`）。
- 写类工具 `office_compose_report` 在工作区写入产物前会弹出审批确认（不提供“记住”，每次确认），拒绝或超时不写入。

## 资源与接入方式

| 资源 | 作用 |
| --- | --- |
| `plugin.json` | 声明工具（名称/说明/参数示例/handler/kind）、设置分区（`panel: "settings"`）、`settingsSchema`、模板 `resources`、命令（打开设置）与权限、模式 |
| `settings.json` | 通用设置表单 schema（分区 + 字段类型/范围/选项/默认值） |
| `templates/weekly-report.md`、`templates/meeting-notes.md` | 周报 / 会议纪要固定结构模板（支持 `{{title}}`、`{{date}}` 等占位符） |

主应用提供通用能力：清单校验、按启用插件与当前应用模式同步动态工具、工具注册表/schema/提示词/审批/裁剪复用现有链路、按 schema 渲染通用设置面板并读写插件设置。所有文案、工具声明、模板与设置项都在插件包内，主包不硬编码本插件内容。

## 状态保留与清理

- **禁用**：清空动态工具表（模型立即看不到也调不动插件工具）、设置分区与命令入口从界面消失；已保存设置保留，重新启用即恢复。
- **卸载**：删除插件目录与注册行，清理 DB 中 `plugin_settings.office-toolkit` 设置记录。
- **更新**：设置不存放在插件安装目录内，覆盖更新不会丢失；安装目录中的用户文件按宿主保留集策略保留。

## 本地开发预览

本地开发目录默认指向 `aura-plugin-registry/plugins`（debug 构建），修改插件文件后在插件市场或设置→插件中重载即可直扫预览；正式发布通过 `scripts/pack.py` 打包 zip 并在 `recommended.json` 登记 version 与 sha256。
