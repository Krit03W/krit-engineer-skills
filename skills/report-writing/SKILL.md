---
name: report-writing
description: Write a formal Thai report (รายงาน) that reads like it was made by a careful person, not generated, and build it into a clean A4 PDF with cover, auto-numbered TOC, lists of tables and figures, running header, chapter-page numbers (2-6), Gantt plan, progress/status tables, executive-summary figures and page references that fill themselves in. Covers deliverable reports for a contract or TOR (เอกสารส่งมอบงาน, Inception / Progress / Final Report), monthly or weekly progress reports, test and technical reports, and summaries for management. Use whenever the user asks to write, draft, format, restructure or make pretty any report, รายงาน, รายงานความก้าวหน้า, รายงานส่งมอบงวดงาน, รายงานฉบับสมบูรณ์, test/acceptance report or project update meant to be printed or sent as a PDF.
---

# report-writing

Writes reports that people who read reports for a living trust: the point
first, every claim tied to evidence, every number measured, and a plain
printed look (TH Sarabun, black ink, one calm blue for structure, pale blue fills) that
reads as official instead of generated.

The first use case is the installment deliverable report (เอกสารส่งมอบงาน);
the same structure, components and build serve any report.

Bundled:

| Path | What |
|---|---|
| `examples/delivery-report.html` + `.pdf` | Deliverable for an external client: contract, TOR scope, revision history, plan, progress, issues, compliance matrix, sign-off. |
| `examples/progress-report.html` + `.pdf` | Internal monthly report to management: executive summary with figures, status vs plan, metrics, a decision request, next month. |
| `assets/report.css` | The whole look. Don't restyle per project. |
| `scripts/build.py` | HTML → PDF: numbering, TOC, lists, page refs, header/footer, bookmarks. |
| `references/anatomy.md` | Outlines per report type. Read before outlining. |
| `references/writing.md` | Thai formal register and the anti-slop rules. Read before drafting. |
| `references/components.md` | Markup for every component. Read while writing the HTML. |

All example content is fictional. Both PDFs are what a finished report should
look like; open one before you start.

## Workflow

1. **Pin down the report.** Who reads it, what they must decide or approve
   after reading, what period or installment it covers, and what it is
   measured against (a contract/TOR, a plan, last month, targets). Pick the
   type from `references/anatomy.md`.
2. **Collect the facts before writing.** Contract or plan, dates, names,
   numbers, test results, screenshots, logs, photos, issues. Don't invent any
   of them; a missing fact is a question for the user or a visible gap in the
   report, never a plausible guess.
3. **Outline from what the reader checks against.** A deliverable follows the
   contract's deliverables in order; a progress report follows the plan's
   work items; a test report follows the test plan. Headings carry the
   reference numbers (TOR ข้อ 7.2, กิจกรรม 2.1).
4. **Copy the closer example** next to the project's docs (e.g.
   `docs/reports/2026-11/report.html`, images in `images/`), fill
   `report-meta`, then write section by section using only the components in
   `references/components.md`.
5. **Build:**
   ```bash
   python3 <skill-dir>/scripts/build.py docs/reports/2026-11/report.html -o docs/reports/2026-11/report.pdf
   ```
   Needs `pip install beautifulsoup4 pymupdf playwright` and Google Chrome (or
   `playwright install chromium`). Font: TH Sarabun New (falls back to TH
   SarabunPSK, then Sarabun). Prints page and table counts; warns when a
   heading's page wasn't found.
6. **Look at the PDF.** Render a few pages (`pdftoppm -r 50 -png`) and check:
   cover fits, no table split leaving a lone header (`class="keep"`), no
   figure separated from its caption, no `?` in the TOC, every page reference
   filled.
7. **Hand over with the gaps named:** which claims lack evidence, which
   numbers came from where, what the user still has to fill (logos,
   signatures).

## Non-negotiables

- **Point first.** The reader learns the status and anything they must
  decide on the first text page (บทสรุปผู้บริหาร, or the opening paragraph of
  chapter 1 in a deliverable).
- **Measured, not described.** "52 นาที จากเดิม 4 ชม. 10 นาที", never
  "รวดเร็วขึ้นอย่างมาก". Progress is a percentage against plan, with the plan
  figure next to it.
- **Evidence beside the claim**, captioned as what it *is*, and referred to
  in the text before it appears.
- **Problems are reported, with what's being done.** A report with no
  problems is not believed.
- **Page numbers are never typed by hand.** Use `<a class="pageref">`.
- **Confidentiality.** Real reports and client documents stay in their
  project folder. Don't copy their text into skills, examples, commits or
  third-party tools/agents. When asked to use a real report as a model, take
  its structure and conventions, never its text, cover layout, colours or
  logos.
- **No AI tells.** No emoji, no hype words, no invented percentages, no
  coloured callout boxes, no bold scattered through sentences. Full list in
  `references/writing.md`.

## When the user needs Word

Write the HTML first (it is the source of truth for structure and
numbering), build the PDF for review, then use the `docx` skill to produce a
Word file with the same outline and styles: TH Sarabun New 16 pt body, 20 pt
bold chapter titles, same header and footer text. Tell the user to refresh
the Word TOC (F9).
