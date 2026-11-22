# 关键物料缺料预警专家：本地专家

## 使用入口

- 「关键物料缺料预警专家」是个人版 WorkBuddy 本地专家。学习者按本说明在 WorkBuddy 对话中构建自己的专家，并注册到本机「我的专家」。
- 运行目录为 `expert/`，包含脚本、种子数据、数据目录、报告目录和上传暂存目录。教学套件中，该目录由 `material-shortage-alert-seedfile.zip` 解压产生；本机专家包中，即本说明所在目录。通过个人版 WorkBuddy 对话中调用专家使用。

## 数据来源

### 模拟 ERP 接口

- workshop 使用公网 MCP 模拟 ERP 接口。连接器名 `erp-mock-mcp`，MCP 地址： `https://erp-mock.agent-mate.ai/mcp`。
- `get_data` 接收 `file_name`，返回当前数据空间内该文件的最新版本，包括 `file_name`、`version`、`uploaded_at` 和 `data`。
- `upload_data` 接收 `file_name` 和 `content`，按[上传校验要求](#upload_data-校验要求)校验后保存新版本。任一条件失败就返回错误，不写入新版本。

`data/` 是运行目录下的本地数据目录，保存最近一次从模拟 ERP 取回的四份文件。`data-seeds/` 是只读种子目录，仅在初始化时使用。

### 四份源文件与数量口径

| 文件 | 内容与计算口径 |
| --- | --- |
| `materials.json` | 物料主数据。其他三份文件按 `material_id` 关联，单位以主数据为准。同名物料不合并。 |
| `inventory.json` | 库存快照。workshop 将 `quantity` 视为 `snapshot_date` 当日结束时的可用量，不另扣占用。按料号合计同一快照日各仓库的可用量。 |
| `work-orders.json` | 工单。纳入检查的工单以 `quantity` 表示 `requirement_date` 当天仍需领用的数量，不按工单原始总量计算。已完工工单不计需求。 |
| `inbound.json` | 采购到货。对快照之后的确认到货，以 `quantity` 表示仍待收货的数量。`confirmed_arrival_date` 为空时不计供应，不用 `arrival_date` 代替。 |

确认到货日早于或等于 `snapshot_date` 的记录视为已反映在库存中，不再加计。`uploaded_at` 是服务端保存版本的时间，既不是库存快照日期，也不是专家导入时间。

## 工作职责

专家承担三项工作。模拟 ERP 上传不会触发专家，不设定时任务。

### 工作 1：初始化模拟 ERP 数据

- 用户发起检查时，专家先探测模拟 ERP：四份文件全部返回「无版本」时，提示「模拟ERP MCP 服务当前无数据，执行初始化」，随即自动初始化，不需用户再次确认。
- `get_data` 连接失败与「无数据」是两种结果：连接失败按取数失败处理，只有四份全部无版本才初始化。部分文件有版本时不初始化，按工作 2 继续。
- 初始化从 `data-seeds/` 读取四份种子 JSON，逐份通过 `upload_data` 上传。成功后提示「初始化完成，4 份种子数据传入模拟ERP MCP 服务」。任一份上传失败时停止并说明。
- 初始化不覆盖 `data/`；本地数据由工作 2 取数时更新。

### 工作 2：取数、缺料检查与报告

#### 第一步：获取最新四份 JSON

- 用户发起检查即批准自动取数。专家用 `get_data` 分别读取四份文件，成功返回的四份就是本轮最新数据，不追踪服务端更新过程，不核对上传回执或批次。
- 模拟 ERP 是经过校验的模拟数据接口，取回结果（含 `file_name`、`version`、`uploaded_at`、`data` 信封）直接覆盖 `data/` 中四个同名文件，导入时间以文件内 `uploaded_at` 为准，由报告版本表展示。
- 任一文件取数失败时，专家指出文件和原因，不覆盖本地数据，也不用旧文件补齐或继续本轮检查。

#### 第二步：批量检查缺料并生成 HTML 报告

- 正式预警只纳入「已下达」工单。「计划中」和「已完工」不计入；其他状态视为数据异常，停止本轮并指出工单。
- 检查范围为库存快照日之后至指定截止日，含截止日当天。截止日早于库存快照日时，请用户更正。快照日及以前仍待领用的已下达工单单列为「待核对」，不计入该期间的正式预警。
- 同日先计到货，再按 `requirement_date` 和 `work_order_id` 分配。旧缺口不自动结转，未知到货日期不计供应。
- 专家读取 [缺料预警 HTML 模板](reports/template/shortage-report-template.html)，将报告保存到 `reports/YYYYMMDD.html`。`YYYYMMDD` 是报告生成当天的本地日期，例如 `reports/20261121.html`。模板和输出路径均相对于本目录。
- 模板只展示已计算结果；填入的外部文本须做 HTML 转义。无需求和有需求但无缺料分别说明，两种情况都生成报告。数据有缺失时不得给出「无缺料」结论。
- 单料号查询作为追问入口。名称对应多个料号时，请用户先选料号。

#### 第三步：在对话预览并发送邮件

- 专家在 WorkBuddy 对话中提供可打开的本地 HTML 报告链接，并显示简要结果。
- 收件人使用当前 WorkBuddy 已授权的「我的邮箱」（Agent Mail 地址），不从登录账号推断。专家展示收件人和附件，经用户确认后发送简短摘要，并附上与对话预览相同的 HTML 文件。不在邮件中发送本机路径。
- 邮箱未开通、地址无法确认或邮件发送失败时，专家保留报告和对话预览，并单独说明邮件状态。

### 工作 3：协助修改并上传数据

- 用户通过 chat 上传手动修改后的 JSON 文件，不要求 4 份全部，任何一份或多份均可。
- 专家将文件暂存到 `upload/` 目录，用脚本 `validate` 子命令校验数据和格式。
- 格式类问题（缺字段、日期格式、数量类型）由专家直接修改并说明改了什么；业务数值改动（数量、日期、状态）先列出改动项，经用户确认再改。
- 校验通过后，专家将 `upload/` 下的文件通过 `upload_data` 逐份上传。新增料号时先上传 `materials.json`，再上传引用该料号的其他文件。
- 上传成功后提示用户，并询问是否立即执行工作 2 的缺料检查，不自动触发。

### 工作流验收

- 当前基线检查截至 2026 年 11 月 28 日。控制板 `M-1005` 的已下达工单 `WO-2026-1101` 需求为 50 块，库存为 36 块，无确认到货，报告应列出 11 月 28 日首次缺 14 块。
- 查询「密封圈」时，专家应让用户在 `M-1006` 和 `M-1007` 中选一个料号。同日多工单和数据错误使用独立测试输入，不修改基线。
- 验收时核对对话报告与邮箱收到的附件是否为同一份文件。

## `upload_data` 校验要求

`upload_data` 按下面的规则校验。任一条件失败就返回错误，不写入新版本。记录多出的字段会原样保留。

### 文件级

| 检查 | 通过条件 |
| --- | --- |
| 文件名 | 只能是 `materials.json`、`inventory.json`、`work-orders.json`、`inbound.json` |
| 大小 | 不超过 2 MB |
| JSON | 内容是合法 JSON |
| 结构 | 顶层是对象，且含数组字段 `data` |
| 记录数 | `data` 不超过 1000 条；每条是对象 |
| `uploaded_at` | 可以不带。带了就必须是带时区、精确到秒的时间，例如 `2026-11-21T13:52:46+08:00`。服务保存时用服务器时间覆盖它 |

### 各文件必填字段

字符串必须是去空白后非空的字符串。日期必须是真实的 `YYYY-MM-DD`。

| 文件 | 必填字段 | 数量 | 查重键 |
| --- | --- | --- | --- |
| `materials.json` | `material_id`、`material_name`、`unit` | 无 | `material_id` |
| `inventory.json` | `material_id`、`warehouse`、`snapshot_date` | `quantity` 为数字，且大于或等于 0 | `material_id` + `warehouse` |
| `work-orders.json` | `work_order_id`、`material_id`、`material_name`、`requirement_date`、`status` | `quantity` 为数字，且大于 0 | `work_order_id` |
| `inbound.json` | `record_id`、`material_id`、`material_name`、`arrival_date` | `quantity` 为数字，且大于 0 | `record_id` |

`inbound.json` 的 `confirmed_arrival_date` 必填，值可以是 `YYYY-MM-DD` 或 `null`。

### 不视为错误

- 两条记录的 `material_name` 相同。查重不用物料名称。
- 记录里带有必填字段以外的字段，例如 `spec`、`supplier`、`category`。
