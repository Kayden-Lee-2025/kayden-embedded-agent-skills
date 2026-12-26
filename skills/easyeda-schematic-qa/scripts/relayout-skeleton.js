// 布局重排 / 符号替换后的重连骨架
// 关键顺序：对齐网格 → 移组件+flag → 读引脚几何 → 删旧导线 → 建 stub → 放标签 → 隐藏电源标签 → NC → 验证
const P = '__PROJECT_ID__';
const PAGE = { projectId: P, schematicName: 'Schematic1', pageName: 'P2-MCU' };
const PAGE_UUID = '__PAGE_UUID__';
const must = (r, w) => { if (!r || !r.ok) throw new Error(w + ': ' + JSON.stringify(r && r.error)); return r.value; };

const tab = await eda.dmt_EditorControl.openDocument(PAGE_UUID);
await eda.dmt_EditorControl.waitForDocumentReady(tab, 60000);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });

// ---- 1. 组件对齐 10 网格（引脚 pitch 10 时，锚点取 10 的倍数）----
// must(await eda.sch_SourcePrimitiveComponent.update({ ...PAGE, primitiveId: COMP_ID, x, y, rotation }), 'move');

// ---- 2. 读引脚几何（外端坐标 + pinId）----
async function pinsOf(pid) {
  const g = await eda.sch_SourcePin.getGeometry({ ...PAGE, primitiveId: pid });
  const arr = g.ok ? (Array.isArray(g.value) ? g.value : (g.value && g.value.pins) || []) : [];
  return arr.map(p => ({ id: p.pinId, n: String(p.pinNumber), name: String(p.pinName || '').split('/')[0], x: p.x, y: p.y, side: p.side }));
}

// ---- 3. 删旧导线（标签随删；注意会连带移除挂载标签）----
// for (const wid of OLD_WIRE_IDS) await eda.sch_SourcePrimitiveWire.remove({ ...PAGE, primitiveId: wid });

// ---- 4. 按引脚外端建 stub + 放标签（节距 10 的引脚行，标签必然贴行，可接受）----
// 规则：left → p.x-50；right → p.x+25；top → p.y+30；bottom → p.y-30
// 信号：add(stub, net) + addNetLabel({ net, x: 端点, y, rotation: 0 })
// 电源：add(stub, net) + 把 flag 移到端点（update），或依赖 stub 的 net 属性

// ---- 5. 隐藏电源 stub 的自动标签（flag 已表达网络）----
// const els = ...; for (const e of ...NetLabel && (net==='+5V'||net==='GND') && e.parentId)
//   await eda.sch_PrimitiveAttribute.modify(e.primitiveId, { valueVisible: false });

// ---- 6. 重打 NC（pinId 必须来自 pinsOf 的真实值）----
// for (const n of NC_LIST) { const p = byN[n]; if (p && p.id) await eda.sch_SourcePin.setNoConnect({ ...PAGE, primitiveId: COMP, pinId: p.id, noConnect: true }); }

await eda.sch_SourceDocument.waitForPersistReady({ projectId: P, timeoutMs: 120000 });
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });

// ---- 7. 验证（复制 netlist-verify.js 的主体）----
return { done: true };
