# EasyEDA Pro 原理图 API 陷阱全表（V4.1.128 实测）

## 身份与寻址
```js
const id = { projectId, schematicName: 'Schematic1', pageName: 'P2-MCU' };
```
- `schematicName` 工程内唯一、`pageName` 页内唯一；**Source API 不需要目标页在前台打开**，画布 API（`sch_Primitive*`）只作用于活动页。
- 页 uuid 用 `dmt_Schematic.getAllSchematicsInfo()` 取；打开用 `dmt_EditorControl.openDocument(uuid)` + `waitForDocumentReady(tabId, 60000)`。

## 读取
| API | 返回 | 陷阱 |
|---|---|---|
| `sch_SourcePin.getGeometry({...id, primitiveId})` | `{ok,value:[{pinId,pinNumber,pinName,x,y,side,length,bodyBBox}]}` | **x/y 是引脚外端（连接点）**；`bodyBBox` 是符号本体；不同器件返回形状可能不是数组（有的在 `.value.pins`）——用兼容写法 |
| `sch_SourcePrimitiveComponent.get` | `{ok,value:{symbol,properties,rotation,x,y}}` | `properties` 含保留键；`symbol` 可能为 null 但绑定正常（以 DRC 为准） |
| `sch_SourcePrimitiveComponent.getAllPropertyNames` | 属性名数组 | 不含值 |
| `sch_Document.getElementsInRegion` | 9 类元素数组 | **类型值是 `'NetLabel'/'NetFlag'/'Component'/'Wire'`**，传 `types:['NET_LABEL']` 报"不支持的元素类型"；**省略 types** 最稳 |
| `sch_Netlist.getNetlist('Protel2')` | 文本 | 网络名在 `(` 行的**下一行** |
| `sch_Drc.check(strict, userInterface, verbose)` | 数组 | **不含 info 级**；`userInterface=true` 会弹客户端窗口 |

## 写入
| API | 陷阱 |
|---|---|
| `sch_SourcePrimitiveWire.add({line, net})` | `line` 支持多顶点 `[[x1,y1],[x2,y2],[x3,y3]]`；**自动创建一个可见 Name 标签**（在导线中点）；端点必须精确等于引脚外端 |
| `sch_SourcePrimitiveWire.remove` | **连带删除挂在其上的 Name 标签** |
| `sch_SourcePrimitiveComponent.update` | `properties` 整表覆盖（必须先 get + 剥保留键）；**可能丢 Device/Footprint**（尤其对 replace 过/连接器器件） |
| `sch_SourcePrimitiveComponent.replace` | 前提：**引脚号集合一致** + **符号宽度差 ≤5%**；否则 `REPLACE_REJECTED`（错误信息会给出宽度数值）；保留 Designator / UniqueID / 位置 / 旋转；**会重置属性与 NC** |
| `sch_SourcePrimitiveComponent.add({libraryUuid,name,x,y})` | 新 UniqueID（PCB 关联会丢，纯原理图项目无碍）；位号需 `update({designator})` 指定 |
| `sch_SourcePrimitiveComponent.addNetFlag({net,x,y,rotation})` | **实测常返回 PARAM_INVALID**（参数形态不明确）——**用导线 net 属性 + 自动标签代替**（stub 带 net 即可入网） |
| `sch_SourcePrimitiveAttribute.addNetLabel({net,x,y,rotation})` | (x,y) **落在某条导线上**时=移动该导线的自动标签；**落在空白处=创建悬浮标签**（DRC `SHOWDANDING`） |
| `sch_SourcePrimitiveAttribute.removeNetLabel({primitiveId})` | **同时清空 host wire 的 net**；悬浮标签的 id 只能从区域查询获得 |
| `sch_SourcePin.setNoConnect({primitiveId, pinId, noConnect})` | `pinId` 必须是 getGeometry 返回的真实 id（别猜 `e(4n+1)` 规律，符号不同规律不同）；渲染为绿色 X |
| `sch_PrimitiveAttribute.modify(id, {valueVisible:false})` | 隐藏标签文字（网络仍有效）；`visible:false` 在旧版对自动标签无效，用 `valueVisible` |

## 常见错误码
| code | 场景 | 处理 |
|---|---|---|
| `PARAM_INVALID` | properties 里出现保留键；types 传枚举 key；addNetFlag 参数 | 按上表修正 |
| `REPLACE_REJECTED` | 引脚集合不一致 / 符号宽度差 >5% / 容差判定不通过 | 同型号 replace 或 remove+add 重建 |
| `PRIMITIVE_NOT_FOUND` | 对象已被连带删除 | 视为成功（先查网表） |
| `PROJECT_NOT_FOUND` | 工程未在前端打开（区域查询要求打开） | 先 `openDocument` |
| `EXECUTION_ERROR` | 脚本内 throw | 看 message（常含具体 API 报错） |

## 事务/同步
```js
await eda.sch_SourceDocument.waitForPersistReady({ projectId, timeoutMs: 120000 }); // 磁盘
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });             // 画布/网表/DRC
```
- 写后立即读 Source `get` 可能旧；读网表/DRC 必须先 `waitForAllDocsConsistent`。
- `getPngFile` / `getSvgFile` 前不做这两个等待，会**挂起 60~180s 超时**。

## 导出
- `getPngFile({resolution})`：**分辨率被忽略**，固定 1191×846，多页返回 zip。
- `getSvgFile(fileName)`：矢量 zip，文字为真 `<text>`，可本地任意放大。
- `getBomFile(name,'csv')`：BOM（列：No/Quantity/Comment/Designator/Footprint/Value/Manufacturer Part/Manufacturer/Supplier Part/Supplier）。
- `getNetlist('Protel2')`：网表文本。

## 客户端画布标记 vs API
- **红点 / 悬空标签提示 / "焊盘没有对应引脚：33"** 都是客户端可见、**API DRC 不返回**的条目。
- 结论：**API DRC 空 ≠ 客户端干净**；交付前让用户在客户端跑一次 DRC，或通过 SVG 渲染 + 人工目检补位。
