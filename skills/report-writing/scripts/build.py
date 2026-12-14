#!/usr/bin/env python3
"""Build a formal Thai report (รายงาน) from one HTML source into an A4 PDF.

    python3 build.py report.html [-o report.pdf] [--keep]

The source is a plain HTML file (see examples/*.html):
  * <script type="application/json" id="report-meta"> … </script>  cover, header, revisions (optional)
  * <section class="front">   front matter (รายละเอียดโครงการ, ขอบเขต …), pages 1, 2, 3 …
  * <section class="chapter">  one per chapter, pages N-1, N-2 … (data-label overrides N)
  * <figure> + <figcaption>, <table> + <caption>  numbered รูปภาพที่ n / ตารางที่ n
  * <a class="pageref" href="#id"></a>  filled with the page of #id, e.g. (2-6)
  * <div class="gantt"><script type="application/json">…</script></div>  becomes a plan chart

Each part is printed by Chrome on its own (so each chapter can restart its page
numbers), then merged with PyMuPDF. Pass 1 finds which page every heading,
figure and table landed on; pass 2 prints again with the TOC, the lists and the
page references filled in.

Needs: python3, beautifulsoup4, playwright (uses installed Google Chrome, else
Playwright's Chromium), pymupdf. Fonts: TH Sarabun New (or TH SarabunPSK / Sarabun).
"""
import argparse, html, json, re, shutil, sys, tempfile
from pathlib import Path

try:
    from bs4 import BeautifulSoup
    import fitz  # PyMuPDF
    from playwright.sync_api import sync_playwright
except ImportError as e:  # pragma: no cover
    sys.exit(f"missing dependency: {e.name}. pip install beautifulsoup4 pymupdf playwright")

HERE = Path(__file__).resolve().parent
CSS = (HERE.parent / "assets" / "report.css").read_text(encoding="utf-8")

MARGIN = {"top": "30mm", "bottom": "22mm", "left": "25mm", "right": "20mm"}
FONT = "'TH Sarabun New','TH SarabunPSK','Sarabun',sans-serif"

def esc(s):
    return html.escape(str(s or ""))


# ---------------------------------------------------------------- source model

INK = "#2a5f8f"   # the one accent: calm mid blue

def normalise_meta(m):
    """Accept the older delivery-report keys (installment*) as aliases."""
    for old, new in (("installment", "label"), ("installment_note", "label_note"),
                     ("installment_no", "track_no"), ("installment_total", "track_total"),
                     ("vendor", "by"), ("client", "for")):
        if old in m and new not in m:
            m[new] = m[old]
    m.setdefault("by", {}); m.setdefault("for", {})
    return m


class Doc:
    def __init__(self, src: Path):
        self.src = src
        self.soup = BeautifulSoup(src.read_text(encoding="utf-8"), "html.parser")
        meta_tag = self.soup.find("script", id="report-meta")
        if not meta_tag:
            sys.exit("no <script id=\"report-meta\" type=\"application/json\"> in source")
        self.meta = normalise_meta(json.loads(meta_tag.string))
        body = self.soup.body or self.soup
        self.fronts = body.find_all("section", class_="front", recursive=False)
        self.chapters = body.find_all("section", class_="chapter", recursive=False)
        if not self.chapters:
            sys.exit("no <section class=\"chapter\"> found at top level of <body>")
        self.entries = []   # TOC rows: dict(kind, level, text, id, part)
        self.figs, self.tabs = [], []
        self.extra_css = "".join(s.string or "" for s in self.soup.find_all("style"))
        self._number()

    # give every heading/figure/table an id, a number and a page marker
    def _number(self):
        n = 0
        def mk(el, key):
            nonlocal n
            if not el.get("id"):
                n += 1
                el["id"] = f"{key}{n}"
            marker = self.soup.new_tag("span", attrs={"class": "mk"})
            marker.string = f"@@{el['id']}@@"
            el.insert(0, marker)
            return el["id"]

        fig_no = tab_no = 0
        def number_media(section, part):
            nonlocal fig_no, tab_no
            for g in section.find_all("div", class_="gantt"):
                self._gantt(g)
            for tbl in section.find_all("table"):
                cap = tbl.find("caption")
                if not cap or tbl.get("data-nonum") is not None:
                    continue
                tab_no += 1
                text = cap.get_text(" ", strip=True)
                lead = self.soup.new_tag("b"); lead.string = f"ตารางที่ {tab_no}  "
                cap.insert(0, lead)
                self.tabs.append({"no": tab_no, "text": text, "id": mk(tbl, "tab"), "part": part})
            for fig in section.find_all("figure"):
                cap = fig.find("figcaption")
                if not cap or fig.get("data-nonum") is not None:
                    continue
                fig_no += 1
                text = cap.get_text(" ", strip=True)
                lead = self.soup.new_tag("b"); lead.string = f"รูปภาพที่ {fig_no}  "
                cap.insert(0, lead)
                self.figs.append({"no": fig_no, "text": text, "id": mk(fig, "fig"), "part": part})

        for sec in self.fronts:
            for h in sec.find_all(["h1", "h2"]):
                if h.get("data-notoc") is not None:
                    continue
                self.entries.append({"level": 1 if h.name == "h1" else 2,
                                     "text": h.get_text(" ", strip=True), "id": mk(h, "h"), "part": "front"})
            number_media(sec, "front")

        for ci, sec in enumerate(self.chapters, 1):
            label = sec.get("data-label") or str(ci)
            sec["data-label"] = label
            part = f"ch:{label}"
            c2 = c3 = 0
            for h in sec.find_all(["h1", "h2", "h3"]):
                num = ""
                if h.get("data-nonum") is None:
                    if h.name == "h1":
                        num, c2 = f"{label}.", 0
                    elif h.name == "h2":
                        c2, c3 = c2 + 1, 0
                        num = f"{label}.{c2}"
                    else:
                        c3 += 1
                        num = f"{label}.{c2}.{c3}"
                    num_tag = self.soup.new_tag("span", attrs={"class": "num"})
                    num_tag.string = num + " "
                    h.insert(0, num_tag)
                text = h.get_text(" ", strip=True)
                if h.get("data-notoc") is None:
                    self.entries.append({"level": int(h.name[1]), "text": text, "id": mk(h, "h"), "part": part})
            number_media(sec, part)

    def _gantt(self, div):
        data = json.loads(div.find("script").string)
        months = data.get("months", 3)
        wpm = data.get("weeks_per_month", 4)
        total = months * wpm
        title = data.get("title")
        rows = []
        head1 = "".join(f'<th colspan="{wpm}">{esc(m)}</th>' for m in
                        data.get("month_labels", [f"เดือน {i}" for i in range(1, months + 1)]))
        head2 = "".join(f"<th>W{w}</th>" for _ in range(months) for w in range(1, wpm + 1))
        for r in data["rows"]:
            kind = r.get("type", "task")
            cls = kind + (" alt" if r.get("alt") else "")
            cells = "".join(
                f'<td class="w{" on" if r.get("from", 0) <= w <= r.get("to", -1) else ""}"></td>'
                for w in range(1, total + 1))
            rows.append(f'<tr class="{cls}"><td class="no">{esc(r.get("no", ""))}</td>'
                        f'<td class="task">{esc(r["task"])}</td>{cells}</tr>')
        cap = f"<caption>{esc(title)}</caption>" if title else ""
        sub = data.get("subtitle")
        sub_row = f'<tr><th colspan="{total + 2}" style="font-weight:400">{esc(sub)}</th></tr>' if sub else ""
        cols = '<colgroup><col style="width:9mm"><col style="width:58mm">' + '<col>' * total + '</colgroup>'
        table = (f'<table class="gantt">{cap}{cols}<thead>{sub_row}'
                 f'<tr><th rowspan="2">ลำดับ</th><th rowspan="2">กิจกรรม / ขั้นตอนการดำเนินงาน</th>{head1}</tr>'
                 f'<tr class="weeks">{head2}</tr></thead><tbody>{"".join(rows)}</tbody></table>')
        legend = data.get("legend", [[INK, "ระยะงาน"], ["#7fa6cc", "กิจกรรม"], ["#b9cfe4", "กิจกรรมคู่ขนาน"], ["#9b2226", "ส่งมอบ / เหตุการณ์สำคัญ"]])
        leg = "".join(f'<i style="background:{c}"></i>{esc(t)}' for c, t in legend)
        div.replace_with(BeautifulSoup(table + f'<div class="gantt-legend">{leg}</div>', "html.parser"))


# ---------------------------------------------------------------- page chrome

def running_header(meta):
    text = meta.get("running_header") or (
        f'{meta.get("report_title", "")}'
        f'{" (" + meta["report_title_en"] + ")" if meta.get("report_title_en") else ""} : {meta.get("project", "")}')
    return (f'<div style="box-sizing:border-box;width:100%;padding:10mm {MARGIN["right"]} 0 {MARGIN["left"]};'
            f'font-family:{FONT};font-size:11pt;line-height:1.15;color:#555;">'
            f'<div style="border-bottom:0.75pt solid {INK};padding-bottom:1.4mm;">{esc(text)}</div></div>')


def footer(meta, label_prefix=None, numbered=True):
    left = meta.get("footer_left") or meta["by"].get("name", "")
    track = install_track(meta, size_mm=4, height_mm=1.2)
    install = esc(meta.get("footer_label", meta.get("label", "")))
    num = ""
    if numbered:
        num = (f'หน้า {esc(label_prefix)}-<span class="pageNumber"></span>' if label_prefix
               else 'หน้า <span class="pageNumber"></span>')
    return (f'<div style="box-sizing:border-box;width:100%;padding:0 {MARGIN["right"]} 7mm {MARGIN["left"]};'
            f'font-family:{FONT};font-size:12pt;color:#555;-webkit-print-color-adjust:exact;print-color-adjust:exact;display:flex;justify-content:space-between;align-items:center;">'
            f'<span>{esc(left)}</span>'
            f'<span style="display:flex;align-items:center;gap:3mm;">'
            f'{f"<span>{track}</span>" if track else ""}<span>{install}</span>'
            f'{"<span style='color:#9aa8b6'>|</span>" if num and install else ""}'
            f'<span style="color:#111">{num}</span></span></div>')


# ---------------------------------------------------------------- generated pages

def install_track(meta, size_mm=9, height_mm=1.8, color=INK):
    """▬▬▭ — which part of a series this report is (installment 2 of 3, month 4 of 12). Empty if not given."""
    n, total = meta.get("track_no"), meta.get("track_total")
    if not (n and total):
        return ""
    return "".join(
        f'<i class="{"done" if k <= n else ""}" style="display:inline-block;width:{size_mm}mm;height:{height_mm}mm;'
        f'border:0.75pt solid {color};margin-right:1.2mm;background:{color if k <= n else "transparent"}"></i>'
        for k in range(1, total + 1))


def cover_html(meta, base: Path):
    def img(p):
        if not p:
            return ""
        path = (base / p).resolve()
        return f'<img src="{path.as_uri()}">' if path.exists() else ""
    c, v = meta["for"], meta["by"]
    install = esc(meta.get("label", ""))
    if meta.get("label_note"):
        install += f' {esc(meta["label_note"])}'
    track = install_track(meta)
    return f"""
<div class="cover"><div class="frame"></div><div class="inner">
  <div class="client">{img(c.get("logo"))}
    <div class="name">{esc(c.get("name"))}</div><div class="name-en">{esc(c.get("name_en"))}</div></div>
  {f'<div class="install">{install}</div>' if install else ""}
  {f'<div class="track">{track}</div>' if track else ""}
  <div class="report">{esc(meta.get("report_title"))}</div>
  {f'<div class="report-en">{esc(meta["report_title_en"])}</div>' if meta.get("report_title_en") else ""}
  <div class="rule"></div>
  <div class="project">{esc(meta.get("project"))}</div>
  {f'<div class="contract">{esc(meta["contract"])}</div>' if meta.get("contract") else ""}
  <div class="by"><div class="lbl">{esc(meta.get("by_label", "เสนอโดย"))}</div>{img(v.get("logo"))}
    <div class="name">{esc(v.get("name"))}</div><div class="name-en">{esc(v.get("name_en"))}</div>
    {f'<div class="date">{esc(meta["date"])}</div>' if meta.get("date") else ""}</div>
</div></div>"""


def revisions_html(meta):
    revs = meta.get("revisions", [])
    rows = "".join(
        f'<tr><td class="c nowrap">{esc(r.get("date"))}</td><td class="c">{esc(r.get("version"))}</td>'
        f'<td>{esc(r.get("change"))}</td><td>{esc(r.get("by"))}</td><td>{esc(r.get("checked_by"))}</td></tr>'
        for r in revs)
    rows += '<tr><td></td><td></td><td></td><td></td><td></td></tr>' * max(0, 5 - len(revs))
    return f"""<section class="gen"><table class="revisions" data-nonum>
<caption>บันทึกประวัติการเปลี่ยนแปลงข้อมูลในเอกสาร</caption>
<thead><tr><th style="width:13%">วันที่</th><th style="width:12%">ลำดับการ<br>เปลี่ยนแปลง</th>
<th>ข้อมูลหลักที่เปลี่ยนแปลง</th><th style="width:19%">เปลี่ยนแปลงโดย</th><th style="width:19%">ตรวจสอบโดย</th></tr></thead>
<tbody>{rows}</tbody></table></section>"""


def toc_html(doc, pages):
    out = ['<section class="gen break"><h1>สารบัญ</h1><div class="pagehead">หน้า</div><div class="toc">']
    for e in doc.entries:
        lvl = "l1" if e["level"] == 1 else ("l2" if e["level"] == 2 else "l3")
        if e["part"] == "front" and e["level"] == 2:
            lvl = "l2"
        out.append(f'<div class="row {lvl}"><span class="t">{esc(e["text"])}</span>'
                   f'<span class="dots"></span><span class="pg">{esc(pages.get(e["id"], "?"))}</span></div>')
    out.append("</div></section>")
    for title, items, word in (("สารบัญตาราง", doc.tabs, "ตารางที่"), ("สารบัญรูปภาพ", doc.figs, "รูปภาพที่")):
        if not items or not doc.meta.get("lists", {}).get("tables" if word == "ตารางที่" else "figures", True):
            continue
        out.append(f'<section class="gen break"><h1>{title}</h1><div class="pagehead">หน้า</div><div class="toc">')
        for it in items:
            out.append(f'<div class="row lf"><span class="t"><b>{word} {it["no"]}</b>{esc(it["text"])}</span>'
                       f'<span class="dots"></span><span class="pg">{esc(pages.get(it["id"], "?"))}</span></div>')
        out.append("</div></section>")
    return "".join(out)


# ---------------------------------------------------------------- render

def page_doc(body, base: Path, extra_css="", markers=True):
    css = CSS + extra_css + ("" if markers else ".mk{display:none}")
    return (f'<!DOCTYPE html><html lang="th"><head><meta charset="utf-8">'
            f'<base href="{base.as_uri()}/"><style>{css}</style></head><body>{body}</body></html>')


def fill_pagerefs(fragment_soup, pages):
    for a in fragment_soup.find_all("a", class_="pageref"):
        target = (a.get("href") or "").lstrip("#")
        fmt = a.get("data-format", "({})")
        a.string = fmt.format(pages.get(target, "?-?"))


def build(src: Path, out: Path, keep=False):
    doc = Doc(src)
    meta, base = doc.meta, src.parent.resolve()
    tmp = Path(tempfile.mkdtemp(prefix="report-writing-"))
    pages = {}

    def parts(markers):
        """Yield (name, html, pdf options, label function)."""
        yield ("cover", page_doc(cover_html(meta, base), base, doc.extra_css, markers),
               dict(margin={"top": "0", "bottom": "0", "left": "0", "right": "0"}, display_header_footer=False),
               None)
        yield ("lists", page_doc((revisions_html(meta) if "revisions" in meta else "") + toc_html(doc, pages), base, doc.extra_css, markers),
               dict(margin=MARGIN, display_header_footer=True, header_template=running_header(meta),
                    footer_template=footer(meta, numbered=False)), None)
        if doc.fronts:
            frag = BeautifulSoup("".join(str(s) for s in doc.fronts), "html.parser")
            fill_pagerefs(frag, pages)
            yield ("front", page_doc(str(frag), base, doc.extra_css, markers),
                   dict(margin=MARGIN, display_header_footer=True, header_template=running_header(meta),
                        footer_template=footer(meta)), lambda i: str(i))
        for sec in doc.chapters:
            label = sec["data-label"]
            frag = BeautifulSoup(str(sec), "html.parser")
            fill_pagerefs(frag, pages)
            yield (f"ch:{label}", page_doc(str(frag), base, doc.extra_css, markers),
                   dict(margin=MARGIN, display_header_footer=True, header_template=running_header(meta),
                        footer_template=footer(meta, label_prefix=label)),
                   lambda i, L=label: f"{L}-{i}")

    def render(markers):
        files, found = [], {}
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(channel="chrome")
            except Exception:
                browser = p.chromium.launch()
            page = browser.new_page()
            for k, (name, htm, opts, label) in enumerate(parts(markers)):
                hp = tmp / f"{k:02d}.html"
                hp.write_text(htm, encoding="utf-8")
                page.goto(hp.as_uri(), wait_until="load")
                page.evaluate("document.fonts.ready")
                pdf = tmp / f"{k:02d}.pdf"
                page.pdf(path=str(pdf), format="A4", print_background=True, **opts)
                files.append((name, pdf))
                if label and markers:
                    with fitz.open(pdf) as d:
                        for i, pg in enumerate(d, 1):
                            for m in re.findall(r"@@([\w\-:.]+)@@", pg.get_text()):
                                found.setdefault(m, label(i))
            browser.close()
        return files, found

    # pass 1 → page map; pass 2 with TOC/refs filled → confirm map; final pass without markers
    _, pages1 = render(True)
    pages.update(pages1)
    _, pages2 = render(True)
    if pages2 != pages1:
        pages.clear(); pages.update(pages2)
        _, pages3 = render(True)
        if pages3 != pages2:
            print("warning: page numbers did not settle after 3 passes; check the TOC", file=sys.stderr)
    files, _ = render(False)

    merged = fitz.open()
    outline, starts = [], {}
    for name, pdf in files:
        starts[name] = merged.page_count
        with fitz.open(pdf) as d:
            merged.insert_pdf(d)
    # PDF bookmarks from the TOC entries (page lookup by marker page within part)
    for e in doc.entries:
        lab = pages.get(e["id"])
        if not lab:
            continue
        idx = starts.get(e["part"], 0) + (int(lab.split("-")[-1]) - 1)
        outline.append([min(e["level"], 3), e["text"], idx + 1])
    # bookmark levels must not jump (1 → 3); clamp
    prev = 0
    for row in outline:
        row[0] = min(row[0], prev + 1); prev = row[0]
    if outline:
        merged.set_toc(outline)
    merged.set_metadata({"title": f'{meta.get("report_title", "")} : {meta.get("project", "")}',
                         "author": meta["by"].get("name", ""),
                         "subject": meta.get("label", ""), "creator": "report-writing"})
    merged.save(out, garbage=3, deflate=True)
    print(f"wrote {out}  ({merged.page_count} pages, {len(doc.tabs)} tables, {len(doc.figs)} figures)")
    missing = [e["text"] for e in doc.entries if e["id"] not in pages]
    if missing:
        print("warning: no page found for: " + "; ".join(missing[:5]), file=sys.stderr)
    if keep:
        print(f"intermediate files kept in {tmp}")
    else:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("source", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--keep", action="store_true", help="keep per-part HTML/PDF for debugging")
    a = ap.parse_args()
    build(a.source, a.out or a.source.with_suffix(".pdf"), a.keep)
