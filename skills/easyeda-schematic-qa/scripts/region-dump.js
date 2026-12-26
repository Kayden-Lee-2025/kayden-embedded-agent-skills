// 区域元素转储模板 —— 找悬浮标签 / 残留对象 / 指定器件周边状态
// 用法：改 REGION 后 lceda-pro invoke --session <id> --code-file scripts/region-dump.js
const P = '__PROJECT_ID__';
const PAGE = { projectId: P, schematicName: 'Schematic1', pageName: 'P2-MCU' };
const PAGE_UUID = '__PAGE_UUID__';
const REGION = { minX: 0, minY: 0, maxX: 1191, maxY: 846 };   // 整页；局部排查时缩小

const must = (r, w) => { if (!r || !r.ok) throw new Error(w + ': ' + JSON.stringify(r && r.error)); return r.value; };
const tab = await eda.dmt_EditorControl.openDocument(PAGE_UUID);
await eda.dmt_EditorControl.waitForDocumentReady(tab, 60000);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });

const els = must(await eda.sch_Document.getElementsInRegion({ ...PAGE, region: REGION }), 'region');
const byType = {};
for (const e of els) byType[e.type] = (byType[e.type] || 0) + 1;

return {
  byType,
  floatingLabels: els.filter(e => e.type === 'NetLabel' && !e.parentId)
    .map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y, rot: e.rotation })),
  labels: els.filter(e => e.type === 'NetLabel')
    .map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y, rot: e.rotation, parent: e.parentId || null })),
  flags: els.filter(e => e.type === 'NetFlag')
    .map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y, rot: e.rotation })),
  wires: els.filter(e => e.type === 'Wire')
    .map(e => ({ id: e.primitiveId, net: e.net, line: e.line })),
  comps: els.filter(e => e.type === 'Component')
    .map(e => ({ id: e.primitiveId, des: e.designator, x: e.x, y: e.y, rot: e.rotation }))
};
