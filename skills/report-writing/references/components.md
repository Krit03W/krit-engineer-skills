# Components

Everything goes inside `<body>` as top-level `<section class="front">` or
`<section class="chapter">`. Don't add inline colours or fonts; the CSS owns
the look. A `<style>` block in the source is appended after `report.css` for
rare per-document tweaks.

## Meta (required)

```html
<script type="application/json" id="report-meta">
{
  "report_title": "รายงานฉบับสมบูรณ์", "report_title_en": "Final Report",
  "project": "โครงการ…",
  "label": "เอกสารส่งมอบงานงวดที่ 3", "label_note": "(งวดสุดท้าย)",
  "track_no": 3, "track_total": 3,
  "date": "กันยายน 2569",
  "contract": "สัญญาเลขที่ … ลงวันที่ …",
  "for": { "name": "…", "name_en": "…", "logo": "images/client-logo.png" },
  "by_label": "เสนอโดย",
  "by":  { "name": "…", "name_en": "…", "logo": "images/vendor-logo.png" },
  "running_header": "optional; default = report title (en) : project",
  "footer_left": "optional; default = by.name",
  "footer_label": "optional; default = label",
  "revisions": [ { "date": "", "version": "1.0.0", "change": "จัดทำเอกสาร", "by": "", "checked_by": "" } ],
  "lists": { "tables": true, "figures": true }
}
</script>
```

Only `report_title` and `project` are required. Leave out `revisions` and the
revision page disappears; leave out `track_*` and the track disappears. The
older keys `installment*`, `client`, `vendor` still work as aliases.

## Sections and headings

```html
<section class="front"><h1>รายละเอียดโครงการ</h1><h2>ชื่อโครงการ</h2>…</section>
<section class="chapter"><h1>รายงาน…</h1><h2>…</h2><h3>…</h3></section>
<section class="chapter" data-label="5">…</section>        <!-- force the chapter number -->
<section class="chapter banded">…</section>                <!-- ruled title like front matter, use for ภาคผนวก -->
<h2 data-nonum>…</h2>   <h2 data-notoc>…</h2>               <!-- skip number / skip TOC -->
<div class="break"></div>                                   <!-- manual page break -->
```

## Text

```html
<p>indented, justified paragraph</p>
<p class="flush">no first-line indent</p>
<p class="note">… </p>                                       <!-- renders "หมายเหตุ: …" -->
<ul>…</ul>  <ul class="dash">…</ul>                          <!-- • and – bullets -->
<ol class="paren">1)</ol> <ol class="alpha">a)</ol> <ol class="roman">I.</ol>
<ol class="tor"><li data-no="7.2.1">TOR text…</li></ol>     <!-- hanging TOR numbers, nestable -->
<pre>code, prompts, config</pre>   <code>inline</code>
```

## Tables

Caption first; numbered "ตารางที่ n" and listed in สารบัญตาราง automatically.
`data-nonum` on the table skips both.

```html
<table class="zebra keep" id="tab-load">
  <caption>ผลการทดสอบ…</caption>
  <thead><tr><th>…</th></tr></thead>
  <tbody><tr><td class="c">…</td></tr></tbody>
</table>
```

| Class | Use |
|---|---|
| (none) | blue header row, white text |
| `soft` | pale blue header — schedules, info tables |
| `plain` | grey header — staff tables, forms |
| `zebra` | banded rows for long data |
| `keep` | never split across pages (short tables) |
| `compliance` | 3-column TOR matrix (see below) |
| `tr.group` | full-width group row (`<td colspan>`) |
| `td.c` / `td.r` / `td.nowrap` | centre / right / no wrap |

Long tables split across pages and repeat `<thead>` automatically.

### Compliance matrix

```html
<table class="compliance">
  <caption>สรุปผลการดำเนินงานเทียบกับข้อกำหนด TOR ข้อ 7.2</caption>
  <thead><tr><th>ขอบเขตการดำเนินงาน</th><th>ผลการดำเนินการ</th><th>หน้าที่อ้างอิง</th></tr></thead>
  <tbody>
    <tr><td>7.2.1 TOR text verbatim</td><td>what was delivered, with numbers</td>
        <td><span class="status ok">ตรงตามข้อกำหนด</span>รายงานหน้า <a class="pageref" href="#sec-cpu"></a></td></tr>
  </tbody>
</table>
```

Status classes: `ok` ตรงตามข้อกำหนด · `better` ดีกว่าข้อกำหนด ·
`partial` อยู่ระหว่างดำเนินการ · `fail` ไม่เป็นไปตามข้อกำหนด.

### Page references

`<a class="pageref" href="#any-id"></a>` → "(2-6)". Change the wrapper with
`data-format="หน้า {}"`. Target any heading, figure or table `id` (give it one
explicitly when you need to point at it).

### Progress and status

```html
<td class="r"><span class="pct" style="--p:72">72%</span></td>       <!-- number + thin bar -->
<td class="r"><span class="pct late" style="--p:80">80%</span></td>  <!-- red bar when late -->
<td class="c"><span class="st done">แล้วเสร็จ</span></td>
```

`st` classes: `done` แล้วเสร็จ · `doing` กำลังดำเนินการ / ตามแผน · `todo`
ยังไม่เริ่ม · `late` ล่าช้า / รอการตัดสินใจ. The word carries the meaning, the
colour only helps. Write the delay in the cell: "ล่าช้า 1 สัปดาห์".

### Executive-summary figures

```html
<div class="figures">
  <div><div class="k">ตารางที่ย้ายแล้ว</div><div class="v">142 / 210</div><div class="d">แผน 137 ตาราง</div></div>
  <div><div class="k">ใช้งบประมาณ</div><div class="v">1.84 ล้านบาท</div><div class="d">ร้อยละ 46 ของงบ</div></div>
</div>
```

3–4 numbers, each with what it compares to in `.d`. Only in บทสรุปผู้บริหาร.

### Test results

`<span class="pass">ผ่าน</span>` / `<span class="fail">ไม่ผ่าน</span>` in a
result column.

## Figures

```html
<figure id="fig-server"><img src="images/server.jpg"><figcaption>เครื่อง …</figcaption></figure>
<figure class="half">…</figure>          <!-- photo at 62% width -->
<figure class="bare">…</figure>          <!-- no border, for diagrams/SVG -->
<div class="figrow"><figure>…</figure><figure>…</figure></div>   <!-- side by side -->
```

Numbered "รูปภาพที่ n" below, listed in สารบัญรูปภาพ. Screenshots: crop to
the relevant window, no desktop wallpaper. Diagrams: inline SVG in the
document font, thin #2a5f8f strokes, one #e7eef6 fill for the focal box.

## Gantt plan

```html
<div class="gantt"><script type="application/json">
{ "title": "แผนการดำเนินงานโครงการ", "subtitle": "ระยะเวลา 270 วัน (9 เดือน) / 4 งวดงาน",
  "months": 9, "weeks_per_month": 4, "month_labels": ["เดือน 1", "…"],
  "rows": [
    { "no": "1",   "task": "งวดที่ 1: …", "from": 1, "to": 8, "type": "phase" },
    { "no": "1.1", "task": "…  (7.1)", "from": 1, "to": 4 },
    { "no": "1.2", "task": "…", "from": 3, "to": 8, "alt": true },
    { "no": "",    "task": "ส่งมอบงวดที่ 1", "from": 8, "to": 8, "type": "deliver" } ],
  "legend": [["#2a5f8f","ระยะงาน"],["#7fa6cc","กิจกรรม"],["#b9cfe4","กิจกรรมคู่ขนาน"],["#9b2226","ส่งมอบ"]] }
</script></div>
```

`from`/`to` are week numbers counted from 1. Becomes a numbered table. More
than ~9 months gets too dense for portrait: use 2 weeks per column
(`weeks_per_month: 2`).

## Signature block

```html
<div class="signatures">
  <div class="sig"><div class="line"></div><div>(ชื่อ-สกุล)</div><div class="role">ผู้จัดการโครงการ ผู้ส่งมอบ</div><div>วันที่ ........../........../..........</div></div>
  <div class="sig"><div class="line"></div><div>(......................................................)</div><div class="role">ประธานกรรมการตรวจรับ</div><div>วันที่ ........../........../..........</div></div>
</div>
```
