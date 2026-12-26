// 网表基准校验模板 —— 用法：lceda-pro invoke --session <id> --code-file scripts/netlist-verify.js
// 修改 expected 为本项目的基准；返回 netlistOk + 实际计数 + DRC + 悬浮标签
const P = '__PROJECT_ID__';
const PAGES = [
  ['P1-POWER', '__P1_UUID__'],
  ['P2-MCU', '__P2_UUID__'],
  ['P3-SENSOR-CAN', '__P3_UUID__']
];
// 示例基线（仅演示格式）：请替换为你自己项目的网表引脚计数
const expected = { '+5V': 4, 'GND': 8, 'SDA': 2, 'SCL': 2 };

const must = (r, w) => { if (!r || !r.ok) throw new Error(w + ': ' + JSON.stringify(r && r.error)); return r.value; };
const tab = await eda.dmt_EditorControl.openDocument(PAGES[1][1]);
await eda.dmt_EditorControl.waitForDocumentReady(tab, 60000);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });

const n = await eda.sch_Netlist.getNetlist('Protel2');
const ls = n.split(/\r?\n/);
const counts = {};
for (let i = 0; i < ls.length; i++) {
  if (ls[i].trim() === '(' && ls[i + 1]) {
    const nm = ls[i + 1].trim();
    let c = 0;
    for (let k = i + 2; k < ls.length && ls[k].trim() !== ')'; k++) if (ls[k].trim()) c++;
    counts[nm] = c;
  }
}
const netlistOk = Object.keys(counts).length === Object.keys(expected).length &&
  Object.entries(expected).every(([k, v]) => counts[k] === v);
const drc = await eda.sch_Drc.check(true, false, true);

// 悬浮标签（全页扫描）
const floating = [];
for (const [pg, pgid] of PAGES) {
  await eda.dmt_EditorControl.openDocument(pgid);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
  const els = await eda.sch_Document.getElementsInRegion({
    projectId: P, schematicName: 'Schematic1', pageName: pg,
    region: { minX: 0, minY: 0, maxX: 1191, maxY: 846 }
  });
  if (els.ok) for (const e of els.value) if (e.type === 'NetLabel' && !e.parentId) floating.push({ page: pg, net: e.net, x: e.x, y: e.y });
}
return {
  netlistOk, counts,
  diff: Object.entries(expected).filter(([k, v]) => counts[k] !== v).map(([k, v]) => ({ net: k, want: v, got: counts[k] })),
  drc: drc.map(x => ({ rule: x.rule, type: x.type, n: (x.primitives || []).length, prim: (x.primitives || []).map(p => p.name) })),
  floating
};
