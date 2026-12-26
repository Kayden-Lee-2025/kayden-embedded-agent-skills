# Example review report (synthetic fixture)

> This is a synthetic example. Every project name, part, net, and value below is made up so the report format can be reviewed without a real project. It follows the structure of [`report-template.md`](report-template.md) and uses the same deterministic fixture ideas as `test/review-pipeline.test.mjs`. Do not treat any finding here as a finding about real hardware.

## Review metadata

- Project: synthetic sensor board, revision A (fixture)
- Schematic version: fixture schematic v1
- PCB version: fixture PCB v1
- Review scope: pre-fabrication check of power, pin assignment, and decoupling
- Data sources: synthetic schematic summary, synthetic PCB summary, synthetic BOM
- Review date: 2026-01-01 (fixture date)

## Evidence summary

| Evidence | Available | Source in fixture | Notes |
| --- | --- | --- | --- |
| Schematic | yes | `synthetic-schematic` | 2 sheets, 14 components |
| PCB layout | yes | `synthetic-pcb` | 2 layers, 40 mm by 30 mm |
| BOM | yes | `synthetic-bom` | 14 lines, all with footprints |
| Datasheets | partial | `synthetic-datasheets` | Regulator datasheet missing |
| ERC or DRC output | no | none | Not supplied in the fixture |

## Findings

### BLOCKER: regulator output pin connected to ground

- Location: U1 pin 2, net `GND`
- Evidence: the fixture schematic summary lists U1 pin 2 as the 3.3 V output, and the fixture netlist ties that pin to `GND`.
- Impact: the 3.3 V rail would be shorted to ground at power up.
- Suggested fix: reconnect U1 pin 2 to the `3V3` net and rerun ERC before fabrication.
- Confidence: high, based on the fixture netlist.

### P1: no decoupling capacitor on the sensor supply

- Location: U2 supply pin, net `3V3`
- Evidence: the fixture BOM has no capacitor assigned to U2, and the fixture PCB summary shows no capacitor within 5 mm of U2.
- Impact: supply noise at the sensor may cause unstable readings.
- Suggested fix: add a 100 nF capacitor next to U2 and keep its ground return short.
- Confidence: medium, placement distances come from the fixture summary.

### P2: test point missing on the reset line

- Location: net `NRST`
- Evidence: the fixture PCB summary lists test points for `3V3`, `GND`, and `SWDIO`, but none for `NRST`.
- Impact: reset behaviour is harder to probe during bring-up.
- Suggested fix: add a small test point on `NRST` if board space allows.
- Confidence: high.

## Checks with no findings

- All 14 BOM lines have a footprint assigned in the fixture.
- No component in the fixture is placed outside the board outline.
- The fixture silkscreen includes reference designators for every component.

## Open questions

- The regulator datasheet was not part of the fixture, so dropout voltage and thermal limits were not checked.
- ERC and DRC output was not supplied, so clearance and unconnected net checks are out of scope for this example.

## Conclusion

Do not fabricate yet. Fix the BLOCKER finding first, then rerun ERC and DRC and review the updated netlist. The P1 and P2 items should be addressed in the same revision if space allows.
