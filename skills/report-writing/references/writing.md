# Writing rules: Thai formal register, without the AI tells

## Voice

- Third person, institutional. In a deliverable: **ผู้รับจ้าง** (us),
  **ผู้ว่าจ้าง** or the agency's name (client), **คณะกรรมการตรวจรับ**. In an
  internal report: the team's name (ฝ่ายวิศวกรรมข้อมูล, ทีมพัฒนา) and
  **ผู้บริหาร**. Never "เรา", "ทีมของเรา", "คุณ".
- Past tense for work done: "ได้ดำเนินการ…แล้วเสร็จ", "ผลการทดสอบพบว่า…".
  Future only for plans, always with a date: "จะดำเนินการ…ภายในวันที่ …".
- Recommendations say who recommends and why: "ฝ่าย… เสนอทางเลือก ข.
  เนื่องจาก…". Then ask for the decision with a deadline.
- Standard connectors: ดังนี้ · ดังรายละเอียดต่อไปนี้ · ดังแสดงในรูปภาพที่ ·
  ตามข้อกำหนดขอบเขตของงาน (TOR ข้อ …) · ทั้งนี้ · อนึ่ง · โดยมีรายละเอียด ดังนี้.
- Quote TOR text verbatim when stating a requirement; paraphrase only your own
  work.
- English technical terms stay in English, first use gets a Thai gloss:
  "การดึงข้อมูลเสริมการสร้างคำตอบ (Retrieval-Augmented Generation: RAG)".
  After that, the short form.
- Numbers: Arabic digits, thousands separators (1,128 GB), units with a space,
  dates as วันที่ 15 มีนาคม 2570 in text and 15 มี.ค. 70 in tables. Pick one
  calendar (พ.ศ.) and keep it.

## Lead with the point

The first text page answers: where do things stand, against what, and what
does the reader need to do. Status as a number against a plan ("ร้อยละ 68
เทียบกับแผนร้อยละ 70"), then the one or two facts that matter most, then the
decisions needed. Background comes after, if at all.

## Progress updates

- Each work item: percent done, status word, and the concrete result or the
  reason it isn't done ("รอจอแสดงผลจากผู้ว่าจ้าง").
- "งานที่ดำเนินการ" lists outcomes, not activities: "ย้ายตาราง 96 ตาราง
  ตรวจยอดตรงกันย้อนหลัง 30 วัน", not "ดำเนินการย้ายตารางข้อมูล".
- "งานที่จะดำเนินการ" items each have a date.
- Late work says by how much, why, and the new date. Don't soften it.

## Paragraph shape

Each requirement section follows the same four beats, in this order:

1. Requirement — what the TOR item asks (with its number).
2. Action — what was done, concretely (tool, model, quantity, place, date).
3. Evidence — "ดังแสดงในรูปภาพที่ … / ตารางที่ …" immediately followed by it.
4. Result — the measured outcome against the criterion, and the status.

One idea per paragraph. 3–6 lines. First-line indent is automatic.

## Captions

Caption says what the picture *is*, as a noun phrase, no full stop:
"หน้าจอการตั้งค่าการแจ้งเตือน", "ป้ายข้อมูลผลิตภัณฑ์เครื่อง …",
"ผลการทดสอบรองรับผู้ใช้งานพร้อมกัน". Not "ภาพแสดงให้เห็นว่าระบบทำงานได้อย่างยอดเยี่ยม".
Tables get the caption above, figures below — the CSS does this.

## The AI-slop list — never

- Emoji, ✓/✗ glyph decorations, "🚀", "✨". Status words are words: ผ่าน /
  ไม่ผ่าน, ตรงตามข้อกำหนด.
- Hype adjectives without a number: ล้ำสมัย, ทรงพลัง, ครบวงจร, อย่างไร้รอยต่อ,
  ยกระดับ…สู่มิติใหม่, ปฏิวัติ, game-changer.
- Rhetorical openers: "ในยุคดิจิทัลที่เปลี่ยนแปลงอย่างรวดเร็ว…", "ไม่ใช่แค่…แต่ยัง…".
- Triplet padding ("รวดเร็ว แม่นยำ และมีประสิทธิภาพ") when one measured fact
  would do.
- Bold sprinkled through sentences; bold is for headings, captions, status.
- Bullets that are really sentences; if it has a verb and a reason, it's a
  paragraph.
- Summary boxes, "Key takeaways", callout cards, coloured highlight boxes. The
  only aside is `.note` (หมายเหตุ).
- Round numbers that weren't measured ("เพิ่มประสิทธิภาพ 50%"). If there is no
  measurement, say what was done and that measurement is pending.
- Restating the heading as the first sentence.
- Closing paragraphs that praise the project.

## Before handing over, check

- Every TOR item due this installment is in the compliance matrix, with a page.
- Every figure and table is referred to in the text before it appears.
- Names, positions and dates match the contract and the revision table.
- No placeholder (…, TBD, ตัวอย่าง, lorem) survives, except signature dots.
- Spell-check Thai: ค่ะ/ครับ never appear; ใช้ "ดำเนินการ" not "ทำ" in headings.
