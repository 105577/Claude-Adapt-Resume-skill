// =====================================================================
// Shared helpers for CV designs. Import in a design with:
//     #import "/lib/cv.typ": *
// Every design reads the same data (build/data.json, see docs/data-contract.md),
// so any design works with any person's content.
// =====================================================================

// The CV data written by scripts/build.py.
#let load-data() = json(sys.inputs.at("data", default: "/build/data.json"))

// A length / number from profile `style:` (strings like "8.8pt"), else the design's default.
#let style(d, key, default) = {
  let v = d.style.at(key, default: none)
  if v == none { default } else { eval(v) }
}

// A colour from content/settings.yaml → theme:, else the design's default (hex string).
#let theme-color(d, key, default) = rgb(d.theme.at(key, default: default))

// Is a background dark? (perceived lightness below 55%)
#let is-dark(bg) = luma(bg).components().at(0) < 55%

// Text colour that stays readable on `bg`: `light` on dark backgrounds, `dark` otherwise.
// Use it for every text drawn on a coloured block (sidebar, band): themes change per person.
#let readable-on(bg, dark: rgb("#16202A"), light: white) = if is-dark(bg) { light } else { dark }

// Any other theme value (font name, paper size…), else the design's default.
#let theme(d, key, default) = d.theme.at(key, default: default)

// Drop empty parts, then join: never leaves "a |  | b" when a field is missing.
#let joined(parts, sep: " | ") = parts.filter(p => p != none and p != "").join(sep)

// Shrinks one line just enough to fit `maxw`, keeping it on ONE line. An email or URL must never
// break or contain invisible characters (ATS would no longer recognise it). If the result gets too
// small, layout_check.py flags it (min_font_pt): then shorten the text or widen the column.
#let fit-line(body, maxw) = context {
  let w = measure(body).width
  if w <= maxw { body } else { scale(x: maxw / w * 98%, y: maxw / w * 98%, reflow: true, body) }
}

// A contact entry: clickable when it is a link (LinkedIn, website).
#let contact-item(d, c) = if c in d.links { link("https://" + c, c) } else { c }

// Contact entries in a row, separated by `sep`. Items are packed row by row (never split inside an
// item), so a separator never dangles at the end of a line; each row shrinks to fit if needed.
#let contact-row(d, sep: "  ·  ", maxw) = context {
  let items = d.contact.map(c => box(contact-item(d, c)))
  let rows = ((),)
  for it in items {
    let cur = rows.last()
    if cur.len() == 0 or measure((cur + (it,)).join(sep)).width <= maxw { rows.last().push(it) }
    else { rows.push((it,)) }
  }
  rows.map(r => fit-line(r.join(sep), maxw)).join(linebreak())
}
