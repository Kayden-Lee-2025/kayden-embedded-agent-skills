// 大厂原理图规范检查器：标签贴行/重叠、电源符号方向、位号连续性、内容居中、同网络多标签
// 用法：改 PAGES 后 lceda-pro invoke --session <id> --code-file scripts/standards-check.js
const P = '__PROJECT_ID__';
const PAGES = [
  ['P1-POWER', '__P1_UUID__'],
  ['P2-MCU', '__P2_UUID__'],
  ['P3-SENSOR-CAN', '__P3_UUID__']
];
const must = (r, w) => { if (!r || !r.ok) throw new Error(w + ': ' + JSON.stringify(r && r.error)); return r.value; };
const out = {};
for (const [pg, uuid] of PAGES) {
  const id = { projectId: P, schematicName: 'Schematic1', pageName: pg };
  const tab = await eda.dmt_EditorControl.openDocument(uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(tab, 60000);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
  const els = must(await eda.sch_Document.getElementsInRegion({ ...id, region: { minX: 0, minY: 0, maxX: 1191, maxY: 846 } }), 'region');
  const comps = els.filter(e => e.type === 'Component').map(e => ({ des: e.designator, x: e.x, y: e.y, rot: e.rotation }));
  const flags = els.filter(e => e.type === 'NetFlag').map(e => ({ net: e.net, x: e.x, y: e.y, rot: e.rotation }));
  const labels = els.filter(e => e.type === 'NetLabel').map(e => ({ net: e.net, x: e.x, y: e.y, rot: e.rotation, parent: e.parentId || null }));

  const xs = [...comps.map(c => c.x), ...flags.map(f => f.x), ...labels.map(l => l.x)];
  const ys = [...comps.map(c => c.y), ...flags.map(f => f.y), ...labels.map(l => l.y)];
  const bbox = { minX: Math.min(...xs), maxX: Math.max(...xs), minY: Math.min(...ys), maxY: Math.max(...ys) };
  const center = { x: (bbox.minX + bbox.maxX) / 2, y: (bbox.minY + bbox.maxY) / 2 };

  // 标签贴行/贴列（不同网络，间距 < 12 且投影 < 60）
  const labelPairs = [];
  for (let i = 0; i < labels.length; i++) for (let j = i + 1; j < labels.length; j++) {
    const a = labels[i], b = labels[j];
    if (a.net === b.net) continue;
    const dx = Math.abs(a.x - b.x), dy = Math.abs(a.y - b.y);
    if ((dy < 12 && dx < 60) || (dx < 12 && dy < 60)) labelPairs.push(`${a.net}@(${a.x},${a.y}) vs ${b.net}@(${b.x},${b.y}) d=(${Math.round(dx)},${Math.round(dy)})`);
  }
  // 位号连续性（同页前缀）
  const prefixes = {};
  for (const c of comps) {
    const m = String(c.des || '').match(/^([A-Za-z]+)(\d+)$/);
    if (m) (prefixes[m[1]] = prefixes[m[1]] || []).push(parseInt(m[2]));
  }
  const gaps = {};
  for (const [p, nums] of Object.entries(prefixes)) {
    nums.sort((a, b) => a - b);
    const missing = [];
    for (let n = 1; n <= Math.max(...nums); n++) if (!nums.includes(n)) missing.push(n);
    if (missing.length) gaps[p] = missing;
  }
  const netCount = {};
  for (const l of labels) netCount[l.net] = (netCount[l.net] || 0) + 1;

  out[pg] = {
    comps: comps.map(c => `${c.des}@(${c.x},${c.y})${c.rot ? ' r' + c.rot : ''}`),
    bbox, centerOffset: { dx: Math.round(center.x - 595.5), dy: Math.round(center.y - 423) },
    labelPairs,                              // 期望保持很少；>10 条说明标签密集需扇出
    flagRotated: flags.filter(f => f.rot !== 0).map(f => `${f.net}@(${f.x},${f.y}) r${f.rot}`),
    numberGaps: gaps,                        // 跨页共享的前缀会显示缺号，人工判断
    multiLabelNets: Object.entries(netCount).filter(([k, v]) => v > 1).map(([k, v]) => `${k}×${v}`)
  };
}
return out;
