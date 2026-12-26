---
name: easyeda-schematic-qa
description: EasyEDA Pro（嘉立创EDA专业版）原理图质量审核与修复工作流——网表基准校验、DRC 违规修复（SHOWDANDING / CHECKFLOATPIN / ATTRMATCHCODE / MISSDEVICE / NETOBJECTONGRID）、人工视觉审查（叠字/穿模/红点/孤立元素）、符号更换（含 QFN EP 散热盘）、页面逻辑归位、高清 PNG/SVG 导出。当用户要求"检查一遍原理图 / 修 DRC / 导出交付图 / 换符号 / 重排布局 / 审核原理图"时使用。
---

# EasyEDA Pro 原理图质量审核与修复

本 skill 是 `easyeda-cli` 的**实战补充**：CLI 检测、会话管理、`--help`/`doc` 查询等基础操作先按 `easyeda-cli` 执行；
这里只讲**审核与修复的具体配方**和**实测踩过的坑**。目标版本：lceda-pro V4.1.128（大陆版）／easyeda-pro 同构。

## 0. 快速开始

```bash
CLI="lceda-pro"          # 检测结果为准
"$CLI" doctor
"$CLI" session list      # 复用 origin=user 的会话，不要关它
"$CLI" invoke --session <id> --timeout 180000 --code-file tmp/op.js | Out-String
```

### 0.1 环境自检（每次会话开头，30 秒）

1. **Bridge 是否在跑**：`powershell -NoProfile -ExecutionPolicy Bypass -File <skill>/scripts/ensure-bridge.ps1`
   ——幂等（已在跑则直接返回 health），未跑自动 `npm install` + 后台启动 `node <skills>/easyeda-api/scripts/bridge-server.mjs`。
   健康判据：`http://localhost:49620/health` 返回 `{"service":"easyeda-bridge","status":"ok","edaConnected":true}`。
2. **客户端侧**：`run-api-gateway.eext` 已装且 **开启外部交互权限** + 菜单 API Gateway → Reconnect（否则 `edaConnected:false`）。
3. **MCP（可选）**：在客户端的 MCP 配置（例如 `mcp.json`）中配
   `{"type":"streamableHttp","url":"http://127.0.0.1:3030/mcp"}`（**type 必须是 `streamableHttp`——写 `http` 会静默失效**，
   官方文档 V5.0；stdio 实测子进程起不来报 "tool not found"）。
   服务端 `lceda-pro --mcp http --port 3030` 后台常驻；工具名 `help` / `discover` / `call`。
   保存后在客户端的 MCP 列表里点**重新连接**（不同客户端/插件形态读取各自的 MCP 配置，修改后按客户端要求重连或新开对话）；
    **注意：MCP 工具列表是对话会话启动时的快照——改配置/重连后当前对话仍看不到，需要新开一个对话**。
4. **官方 skill 位置**：`skills/easyeda-cli`、`skills/easyeda-api`（含全量 API 参考）、`skills/easyeda-schematic-review`。
   查 API 行为优先：`lceda-pro doc api ...`；查不到时翻 `skills/easyeda-api/references`。
5. **网络**：若无法直连 GitHub，可让用户手动下载 ZIP，或配置系统代理后再试；不要反复重试。

- 所有 API 都是 `invoke` 里的 async 函数体，`return` 值序列化为 JSON。
- **每次写操作后**都要 `waitForAllDocsConsistent`（读网表/DRC/区域前）和 `waitForPersistReady`（写入磁盘/交接前）。
- 大脚本一律 `--code-file`，不要 `--code` 内联（Windows 32KB 限制）。
- PowerShell 捕获 stdout 要 `| Out-String`。

## 1. 黄金法则（每一条都用血换来的）

### 1.1 网表基准是唯一裁判
动手前先记录**全部网络的引脚计数**，每次改完对比。任何计数变化都是连接被破坏的信号，
比 DRC 更早暴露问题（DRC 报信息级/不报的项目，网表一定报）。

```js
// scripts/netlist-verify.js 的 verifyNetlist()：解析 Protel2 网表
// 格式注意：网络名在 "(" 行之后的那一行
```

### 1.2 导线端点必须精确等于引脚外端
`sch_SourcePin.getGeometry` 返回的 `x/y` 是**引脚外端**（连接点）。
- 端点差 **0.5** 就不连（例：0805 电容 body 939.5-960.5 + length 10 → 外端 929.5/970.5）。
- **导线只是"压过"引脚线不算连接**，必须端点对齐。
- 引脚外端若始终带 .5，唯一办法是让组件中心落半格（`x=949.5`）→ 引脚落整数，代价 1 条 NETOBJECTONGRID。

### 1.3 标签 = 网络载体
- **`removeNetLabel` 会连带清空 host wire 的 net**（删标签 = 删网络）。
- **`wire.remove` 会连带删除挂在其上的 Name 标签**（之后按旧 id 调 removeNetLabel 会返回 PRIMITIVE_NOT_FOUND，属正常）。
- 想消除重复标签文字又不断网：**把 N 段导线合并成一条多顶点导线**（一条导线 = 一个自动标签）。
- 电源导线（flag 锚定）的自动标签可安全隐藏：`sch_PrimitiveAttribute.modify(labelId, { valueVisible:false })`。
- **标签锚在导线端点时客户端画布可能标红点**；锚在导线**内部**（线段中间）最稳。

### 1.4 组件的 update 会丢 Device/Footprint
对某些器件（尤其 replace 过、连接器），`update({x,y,rotation})` 之后 DRC 出现
`MISSDEVICE`(error) + `MISSFOOTPRINT`(fatalError) —— 器件与符号/封装绑定被破坏。
- 修复：**`replace` 同型号**（保留 Designator / UniqueID）。replace 允许的前提是
  **引脚号集合一致** 且 **符号外框宽度差 ≤ 5%**；否则报 `REPLACE_REJECTED`。
- 32 引脚 ↔ 33 引脚符号互换必然被拒（引脚集合不一致）→ 只能 `remove` + `add` 重建。

### 1.5 properties 整表覆盖陷阱
`update({properties})` 是**整表覆盖**：
- 必须先从 `get().properties` 读出全部业务属性，**剥离保留键**再提交：
  `Symbol, SymbolName, Device, DeviceName, Devices, Footprint, FootprintName, Footprints, Unique ID`
- 只提交目标键会把其它业务属性清空（LCSC 编号、位号等）。
- 想改**显示/位置**用 `updateAttribute`（不改值）。

### 1.6 网格
原理图捕获网格按 10（源单位）。组件落在半格（如 y=522.5）会让**它的每个引脚都离格**，
DRC 报 `NETOBJECTONGRID ×N`。把组件锚点对齐到 10 的倍数（并检查引脚 pitch）即可全消。

### 1.7 符号替换的连锁反应（重要）
换器件符号会**改变全部引脚坐标**，旧导线全部悬空、旧 NC 标记全部丢失。页面"看起来正常"但网表断裂。
必须按序重做：
1. 组件对齐网格 → 2. 读新引脚几何 → 3. 删旧导线（标签随删）→
4. 按引脚外端重建 stub → 5. `addNetLabel` 放到 stub 端点 → 6. 重打全部 NC → 7. 网表验证。

### 1.8 QFN 的 EP（散热盘）
- 封装有 33 焊盘而符号 32 引脚时，客户端报**信息级**"焊盘没有对应引脚：33" —— 这是 QFN 常规做法（EP 不进符号）。
- **但若库里存在 33 引脚符号（EP 引脚），应优先使用**：`lib_Device.search('型号')` 后逐个 `add` 临时实例查
  `getGeometry` 的引脚数（`has33`），选带 EP 的版本，删除临时实例再用正确型号 replace/重建。
- 例：`STC32G8K64-42I-QFN32` = 32 引脚；`STC32G8K64-42l-QFN32` / `33A-QFN32` = 33 引脚（含 EP）。

### 1.9 高清导出
- `sch_ManufactureData.getPngFile` 的 `resolution` 参数**在 V4.1.128 被忽略**（永远 1191×846），且**不先
  `openDocument`+`waitForAllDocsConsistent` 会挂起超时**。
- 高清路径：`getSvgFile` 导出矢量 zip → Edge headless 渲染：
  ```bash
  msedge --headless --disable-gpu --hide-scrollbars --screenshot=out.png \
    --window-size=1191,846 --force-device-scale-factor=4 file:///.../page.svg
  ```
  → 4764×3384，文字锐利。SVG 本身也作为矢量交付物保留。
- SVG viewBox 为 `x -835.5 1191 846`：`PNG_x ≈ canvas_x`、`PNG_y ≈ 836 − canvas_y`（用一条已知导线校准）。

### 1.10 官方 MCP 与官方 skill 仓库
- CLI 可作 MCP server：`lceda-pro --mcp http --port 3030 --token <t>`，配到 MCP 设置后可用。
- 若 MCP 工具报 "tool not found"，说明接入是坏的——**CLI invoke 与 MCP 是同一套 API，功能等价**，可继续用 CLI。
- **嘉立创官方 AI Skill 仓库（GitHub，需能访问 GitHub）**：
  - `easyeda/easyeda-api-skill` —— 官方完整 EasyEDA Pro API + WebSocket 桥接 skill（~1.3k star）；
  - `easyeda/easyeda-schematic-review-skill` —— 官方原理图评审 skill（网表校验 + AI 评审 + P0/P1 报告，含 `--resume`/退出码约定）。
  - 安装方式：把仓库 URL 交给支持 Agent Skills 的客户端自动安装，或下 ZIP 解压到 skills 目录（`SKILL.md` 直接在目录下）。
  - **国内网络常见无法直连 GitHub / raw / jsdelivr**：下载会超时、web_fetch 也失败——此时让用户手动下载 ZIP 或开代理，不要反复重试。
- 本 skill 与上述官方仓库互补：官方 api-skill 提供全量 API 与桥接，本 skill 提供**实战审核/修复配方与陷阱表**。

## 2. 诊断三步

1. **DRC 明细**：`sch_Drc.check(true,false,true)` 返回数组，每条含 `rule/type/primitives[]（primitiveId+name）`
   ——这是定位问题对象的唯一可靠入口（比按规则名猜强）。注意 **API DRC 不含 info 级条目**（客户端才显示），
   所以"API DRC 空"不代表客户端 DRC 空。
2. **区域查询**：`sch_Document.getElementsInRegion({region:{minX,minY,maxX,maxY}})` 返回 9 类元素
   （Component/Wire/Text/Rectangle/Circle/Arc/Polygon/**NetLabel**/**NetFlag**）。
   - **悬浮网络标签只有这里能看到**（`NetLabel` 且无 `parentId`），任何 `getAll()` 都不返回它。
   - `types` 参数别传枚举 key（`'NET_LABEL'` 报"不支持的元素类型"），**省略 types 自行过滤**（运行时值形如 `'NetLabel'`）。
3. **网表对比**：与基准逐网络比引脚数。

## 3. 常见病症与配方

| 病症（DRC rule） | 根因 | 配方 |
|---|---|---|
| `SHOWDANDING` ×N | 悬空标签（导线被删/符号换了） | 区域查询找无 parentId 的 NetLabel → `removeNetLabel(primitiveId)` 或重新挂到正确导线 |
| `CHECKFLOATPIN` ×N | 未连接引脚且无 NC 标记 | 按引脚号 `setNoConnect({primitiveId, pinId, noConnect:true})`；pinId 规律常见为 `组件id-e(4n+1)`，**必须从 getGeometry 取真实 pinId** |
| `ATTRMATCHCODE` | 组件 Value ≠ 库值 | Value 改成库值（临时实例探测库值）；连接器类可能无标准 Value，属可接受警告 |
| `MISSDEVICE`/`MISSFOOTPRINT` | update 破坏了器件绑定 | `replace` 同型号（引脚集合一致 + 宽度差≤5%） |
| `NETOBJECTONGRID` ×N | 组件/对象落半格 | 组件锚点对齐 10 的倍数；必要时让引脚落整数 |
| `OVERLAPPIN` fatal | flag 锚点直接压在引脚上 | flag 不要与引脚同位，留 20~30 单位导线 |
| 客户端红点（无 API 记录） | flag 竖杠与信号线视觉接触、标签锚在端点 | flag 与不同网络的导线拉开 ≥20；标签锚在导线内部 |

## 4. 人工视觉审查（必做，API 查不出来）

### 4.0 客户端画布截图：`sch_Document.renderRegion`（最准的视觉证据）
官方文档称其为**"文档级接口中唯一返回非 JSON 值、唯一触发渲染的方法"**，返回 `File`（png/svg），
**无需前端截图**，能拿到客户端画布的真实渲染（含红点、NC 叉、锚点灰点等标记）：

```js
const f = await eda.sch_Document.renderRegion({
  ...id, region: { minX: 0, minY: 0, maxX: 1191, maxY: 846 },  // 整页最稳
  format: 'png'   // width 可省略
});
// f.value 是 File → FileReader 转 base64 后落盘
```
- **整页渲染可靠**；很小的局部 region 实测可能返回空白（先用整页，再裁剪放大）。
- 用途：**验证客户端画布标记是否消失**（红点/悬空提示）——这是 API DRC 与 SVG 导出都看不到的。
- 仍推荐 SVG 4x 渲染做交付图（文字更锐利），renderRegion 用于**状态验证**。

### 4.1 导出渲染 + 分区裁剪目检

导出 SVG → Edge 4x 渲染 → System.Drawing 分区裁剪原尺寸 → 逐块目检。清单：

- **叠字**：同名网络在同一页出现两个标签且同行（"I2C_SCL"×2 直接叠印）；flag 的 Name 文字渲染到**相邻引脚行**
  （"+5V NRST" 并排、误导网络归属）；标签文字尾部撞进符号引脚名。
- **穿模**：退耦电容/电阻符号压在 IC 的 body 内部（用户放置位置在 body 坐标范围内）。
- **红点**：客户端画布的未连接标记（flag 竖杠与信号线仅距 5 单位即视觉接触）。
- **孤立元素**：换符号后残留的旧 flag/标签/短线（引脚已移走，它们整体悬空）。
- **连接器归属**：下载/调试口应与 MCU 同页，CAN/传感器接口应与收发器同页（跨页靠标签合法但可读性差）。
- **编号连续性**：TP1/TP2/TP5（缺 TP3/TP4）这类跳号要提出。

## 5. 页面逻辑规范（本项目实践）

- P1 电源：F1 / LDO / 输入输出电容 / 测试点；
- P2 MCU：主控 + 下载口（ISP）+ 复位 + 去耦；
- P3 外设：传感器 + 收发器 + ESD + 对外连接器；
- 信号流左→右、电源在上/地在下的分区排布，内容垂直居中于图框。

## 6. 脚本模板

- `scripts/netlist-verify.js`：网表计数 + 基准对比（可直接替换 expected 复用）。
- `scripts/region-dump.js`：区域元素转储（找悬浮标签、残留对象）。
- `scripts/relayout-skeleton.js`：删旧导线 → 移组件/flag → 建 stub → 放标签 → 隐藏电源标签 → 验证 的骨架。
- `scripts/standards-check.js`：**大厂规范程序化检查**（标签贴行/重叠、电源符号方向、位号连续性、内容居中、同网络多标签）——每次视觉审查前先跑，抓出肉眼漏掉的同行标签。
- `scripts/ensure-bridge.ps1` / `scripts/ensure-mcp.ps1`：环境自检（幂等）。

### 6.7 标签扇出（大厂做法，修标签同行叠字的标准手段）

引脚 pitch 10 时，同一排 4~9 个引脚各带网络标签，标签文字（~45 宽）必然互相重叠。
标准解法是**阶梯扇出**：用多顶点导线把引脚引到侧面空白区，标签按 10~20 间距错位。
```js
// 例：y=375 一排的 4 个引脚向右扇出到 x=720，竖向阶梯 10
wire.add({ line: [[565,375],[565,340],[720,340]], net: 'NRST' });
wire.add({ line: [[605,375],[605,330],[720,330]], net: 'ISP_RXD' });
addNetLabel({ net: 'NRST', x: 720, y: 340, rotation: 0 });
```
**两个几何铁律**（都踩过）：
1. **横段 y 必须避开相邻引脚 stub 的端点**——首版横段 y=345 与 +5V/GND stub 端点 (575/585/595,345) 重合，
   API 直接报 `PARAM_INVALID 网络名冲突`（等于短路）。往下让 5~10 单位即可。
2. **扇出方向要避开同页文字对象**（器件 Name/Value 常横在芯片下方居中）——先查型号文字 y 再定扇出 y/方向。

## 6.5 与官方 skill 配合使用（实测可跑通）

官方三个仓库（GitHub `easyeda/*`，**国内需代理**，实测直连超时、jsdelivr 也失败；代理下 `Invoke-WebRequest` 可下）：

| 仓库 | 装到 | 能力 |
|---|---|---|
| `easyeda-cli-skill` | `skills/easyeda-cli` | CLI 驱动说明 + 跨平台检测脚本（本 skill 的基础） |
| `easyeda-api-skill` | `skills/easyeda-api` | 全量 API 参考（120 类）+ WebSocket Bridge（端口 49620-49629） |
| `easyeda-schematic-review-skill` | `skills/easyeda-schematic-review` | **只读原理图评审**：规则 Lint + AI 评审 + HTML 报告（含截图） |

**官方 review skill 三种模式**：`--source live`（需 Bridge + 客户端装 `run-api-gateway.eext` 网关扩展）、`--source cli`（需本地 `.eprj3` 路径）、`--source file`（需 `.enet`）。
**云项目（无本地 .eprj3、无网关扩展）走 file 模式**：

```js
// 1) 导出 JLCEDA JSON 网表 = .enet 内容
const txt = await eda.sch_Netlist.getNetlist('JLCEDA');   // 返回 JSON 字符串
// 2) 落盘时必须无 BOM（PowerShell 用 UTF8Encoding($false)），否则 review 报 Unexpected token '\ufeff'
// 3) 跑评审
// node <skills>/easyeda-schematic-review/scripts/review.mjs run \
//   --source file --netlist design.enet --mode quick --out <outDir>
```
产物：`lint.json`（规则发现）、`findings.final.json`、`report.html`、`screenshots/`。

**关键经验**：
- **R002「未连接引脚」对 NC 引脚是误报**——`.enet` 不含 NC 标记；即使 live 模式，**`replace` 之后补打的 NC 也可能不被 collect 识别**。一律按 designator/pin 对照自己的 NC 清单过滤，**以客户端 DRC 的 `CHECKFLOATPIN` 为准**（DRC 空即 NC 有效）。
- **R016（component）有价值**：能抓到 `Value` 为空、`Add into BOM=no` 这类**导出的 BOM 会缺件**的问题——`remove`+`add` 重建器件后务必回查这两项。
- 报告是**只读**产出，不改工程；报告目录不要选工程目录内。
- **live 模式比 file 模式强**：Bridge 直连客户端，省去 `.enet` 导出与 BOM 无 BOM 坑；先启动 `node <skills>/easyeda-api/scripts/bridge-server.mjs`（后台），确认 `http://localhost:49620/health` 里 `edaConnected:true`（客户端需装 `run-api-gateway.eext` 并开外部交互权限）。

## 6.6 「改属性会冲掉 NC」——本 skill 实测的新坑

**`sch_SourcePrimitiveComponent.update({properties})`（整表覆盖）与 `replace` 一样会重置该器件的全部引脚 NC**
（此前只知 replace 会丢，实测 properties 更新同样会丢）。表现为：DRC 无 `CHECKFLOATPIN`（缓存），
但官方 review 的 R002 突然报出该器件全部 NC 引脚。

**顺序铁律**：先改属性（`Value` / `Add into BOM` 等）→ **最后**补 `setNoConnect` → 再验证。
任何后续对同一器件调用 `update`/`replace` 后，都必须重打 NC。

## 7. 交付物清单（本项目惯例）

```
docs/reference/schematic/<board>/
  <board>_P1_power.png / .svg      # 4x 高清 PNG + 矢量
  <board>_P2_mcu.png / .svg
  <board>_P3_sensor_can.png / .svg
  <board>_bom.csv                  # getBomFile(csv)
  <board>_netlist.txt              # getNetlist('Protel2')
  <board>_design_notes.png
```

细节陷阱全表见 `references/api-traps.md`。
