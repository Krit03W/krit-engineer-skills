# Anatomy of a report

Every report built with this skill has the same skeleton. `build.py`
generates the parts marked *generated*; you write the rest. Then pick the
outline for the report type below.

| # | Part | Source | Page numbers |
|---|---|---|---|
| 1 | Cover (ปก) | *generated* from `report-meta` | none |
| 2 | Revision history (บันทึกประวัติการเปลี่ยนแปลงข้อมูลในเอกสาร) | *generated*, only if `revisions` is given | none |
| 3 | Table of contents (สารบัญ) | *generated* | none |
| 4 | Lists of tables / figures (สารบัญตาราง / สารบัญรูปภาพ) | *generated*, toggled by `lists` | none |
| 5 | Front matter, one `<section class="front">` each | you | 1, 2, 3 … |
| 6 | Chapters, one `<section class="chapter">` each | you | N-1, N-2 … |
| 7 | Appendix (ภาคผนวก) as the last chapter, `class="chapter banded"` | you | N-1 … |

## The cover

Centred in a double-ruled blue frame: who the report is for at the top,
the label, track and title in the middle, who made it and the date at the
bottom. Never add decoration.

| Meta key | On the cover |
|---|---|
| `for` (name, name_en, logo) | Organisation the report is for |
| `label` + `label_note` | Line above the title: "เอกสารส่งมอบงานงวดที่ 2", "เดือนที่ 3 จาก 6", "ฉบับที่ 4" |
| `track_no` + `track_total` | The track ▬▬▭ under the label and in every footer: which installment / month / sprint this is out of how many. Omit for a one-off report |
| `report_title` + `report_title_en` | Title, with the English name smaller beneath |
| `project` | Project name exactly as in the contract or plan |
| `contract` | "สัญญาเลขที่ … ลงวันที่ …" (deliverables only) |
| `by_label` + `by` (name, name_en, logo) | "เสนอโดย" (to a client) or "จัดทำโดย" (internal) |
| `date` | Date or month of issue |

Logos are optional file paths. Never draw a stand-in logo.

## Type 1 — Deliverable report for a contract (เอกสารส่งมอบงาน)

Example: `examples/delivery-report.html`. Read by an inspection committee
(คณะกรรมการตรวจรับ) checking the installment against the contract.

Titles by installment: งวดแรก **รายงานการศึกษาและแผนการดำเนินงาน (Inception
Report)** · งวดกลาง **รายงานความก้าวหน้าการดำเนินงาน (Progress Report)** (ครั้งที่
1/2 if several) · งวดสุดท้าย **รายงานฉบับสมบูรณ์ (Final Report)**. Others:
รายงานผลการทดสอบระบบ (Test Report), รายงานการส่งมอบระบบ (Handover Report).

Revision history: always. One row per issued version; first row
"จัดทำเอกสาร"; after committee comments "ปรับปรุงตามข้อเสนอแนะของคณะกรรมการตรวจรับ
ครั้งที่ 1".

Front matter, in this order, headings verbatim:

1. **รายละเอียดโครงการ** — ชื่อโครงการ · หลักการและเหตุผล · วัตถุประสงค์ ·
   กลุ่มเป้าหมาย · ระยะเวลาดำเนินงาน, taken from the TOR.
2. **ขอบเขตการดำเนินงาน** — the TOR scope list with its own numbering
   (`ol.tor`). The compliance matrix is checked against this.
3. **เงื่อนไขในการดำเนินงาน** — if the TOR has conditions.
4. **งวดงานและการส่งมอบ** — all installments: งวดงาน | ระยะเวลา | รายการส่งมอบ.
5. **โครงสร้างบุคลากรในโครงการ** — only if the TOR specifies staff.

Chapters, one per deliverable of this installment in contract order, titles
starting "รายงาน…":

1. **แผนการดำเนินงาน** — Gantt of all installments, then **ความก้าวหน้า ณ
   วันส่งมอบ**: percent done vs plan, a status table per activity
   (`.pct`, `.st`), what was done this installment, what comes next, and
   **ปัญหา อุปสรรค และแนวทางแก้ไข** (ปัญหา | ผลกระทบ | แนวทางแก้ไข | สถานะ).
2. **One chapter per work item** — requirement quoted with its number, what
   was done, evidence, measured result. "(7.5.3)" at the end of headings.
3. **ผลการทดสอบ** when testing is a deliverable — environment, criteria quoted
   from the contract, test-case table (รหัส | รายการทดสอบ | ผลที่คาดหวัง |
   ผลที่ได้ | ผ่าน/ไม่ผ่าน), count "ผ่าน 9 จาก 10 กรณี".
4. **สรุปผลการดำเนินงานเทียบกับข้อกำหนด** — compliance matrix with every scope
   item due by this installment.
5. **ภาคผนวก** — manuals, slides, full logs, QR codes, sign-off block.

Size: Inception 30–80 pages, Progress 50–200, Final 300+ (mostly evidence).

## Type 2 — Progress report (รายงานความก้าวหน้า: weekly / monthly / sprint)

Example: `examples/progress-report.html`. Read by managers or a steering
committee who need status, problems and decisions in five minutes. No
revision history, no TOR front matter.

1. **บทสรุปผู้บริหาร** (front) — one paragraph: overall progress vs plan and
   the headline result; a `.figures` row of 3–4 numbers with what each
   compares to; then every decision needed, with a deadline and a page ref.
2. **ความก้าวหน้าเทียบกับแผน** — Gantt (2 weeks per column for long
   projects), status table of the main work items.
3. **ผลการดำเนินงานประจำงวด** — what was finished (numbered, concrete);
   metrics table (เดิม | ปัจจุบัน | เป้าหมาย); problems that happened and what
   was changed because of them.
4. **ความเสี่ยงและเรื่องที่ต้องตัดสินใจ** — each decision as options with
   ข้อดี | ข้อเสีย | ค่าใช้จ่าย, then the team's recommendation and why.
5. **แผนงานงวดถัดไป** — numbered items with dates.

Size: 5–15 pages. If it's longer, the detail belongs in an appendix.

## Type 3 — Test or technical report (รายงานผลการทดสอบ / รายงานทางเทคนิค)

1. **บทสรุป** (front) — what was tested, against what, overall result.
2. **วัตถุประสงค์และขอบเขตการทดสอบ** — what is in and out.
3. **สภาพแวดล้อมและวิธีการ** — hardware, software versions, data, tools,
   dates, who ran it. Enough for someone else to repeat it.
4. **เกณฑ์การยอมรับ** — quoted from the contract, spec or plan.
5. **ผลการทดสอบ** — one table per area, pass/fail per case, figures of
   evidence; failures described with cause and fix.
6. **สรุปและข้อเสนอแนะ** — counts, open defects, recommendation.
7. **ภาคผนวก** — raw logs, full case lists.

## Type 4 — Summary or proposal for a decision (บันทึกสรุปเพื่อพิจารณา)

1. **เรื่องที่ขอพิจารณา** (front) — the decision in one sentence, by when.
2. **ความเป็นมา** — only what the reader needs to decide.
3. **ทางเลือก** — table of options with cost, benefit, risk.
4. **ข้อเสนอ** — the recommended option and the reason.
5. **สิ่งที่จะเกิดขึ้นต่อไป** — steps and dates once approved.

Size: 2–6 pages. Skip the lists of tables and figures (`"lists": {"tables": false, "figures": false}`).

## Numbering

Automatic: chapter h1 → "N.", h2 → "N.M", h3 → "N.M.K". Lists inside text:
`ol.paren` 1), `ol.alpha` a), `ol.roman` I. — in that nesting order.
Length comes from evidence, never from padding prose.
