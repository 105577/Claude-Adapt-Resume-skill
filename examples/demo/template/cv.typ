// =====================================================================
// Starter design "sidebar": main column on the left, tinted sidebar on the right,
// optional round photo. Font: Inter (OFL).
//
// ATS: text stream = name → headline → summary → contact → experience → education
//      → sidebar (skills, tools…). Contact is SHOWN in the sidebar but EMITTED right
//      after the summary; the rest of the sidebar is `place`d last.
// Layout: leftover space is spread with fractional spacing (fr) in both columns,
//         so the page is filled evenly instead of packed at the top.
// Theme keys (content/settings.yaml → theme:): accent, sidebar, ink, muted, font, paper
// =====================================================================
#import "/lib/cv.typ": *
#let d = load-data()

#let font      = theme(d, "font", "Inter")
#let paper     = theme(d, "paper", "a4")
#let accent    = theme-color(d, "accent", "#2F6F8F")
#let side-bg   = theme-color(d, "sidebar", "#EDF2F5")
#let ink       = theme-color(d, "ink", "#16202A")
#let muted     = theme-color(d, "muted", "#56626C")
#let body-size = style(d, "body_size", 9pt)
#let side-size = style(d, "side_size", 8.6pt)
#let job-gap   = style(d, "job_gap", 6pt)

#let page-w   = if paper == "us-letter" { 215.9mm } else { 210mm }
#let page-h   = if paper == "us-letter" { 279.4mm } else { 297mm }
#let margin-l = 14mm
#let top-m    = 13mm
#let bottom   = 11mm
#let sb       = 66mm                          // sidebar width
#let gap      = 9mm                           // main column → sidebar
#let pad      = 6mm                           // sidebar inner padding
#let photo-d  = 32mm
#let main-w   = page-w - margin-l - sb - gap
#let side-w   = sb - 2 * pad
#let side-x   = main-w + gap + pad            // from the content area's left edge
#let side-y0  = if d.photo != none { photo-d + 7mm } else { 0mm }

#set document(title: d.name + " - CV", author: d.name)
#set text(font: font, size: body-size, fill: ink, lang: d.lang, hyphenate: false)
#set par(justify: false, leading: 0.62em, spacing: 0.62em)
#set list(marker: text(fill: accent)[•], indent: 1pt, body-indent: 5pt, spacing: 0.55em)
#set page(
  paper: paper,
  margin: (left: margin-l, right: sb + gap, top: top-m, bottom: bottom),
  background: {
    place(top + right, rect(width: sb, height: 100%, fill: side-bg))
    if d.photo != none {
      place(top + right, dx: -(sb - photo-d) / 2, dy: top-m,
        box(width: photo-d, height: photo-d, radius: 50%, clip: true,
          image(d.photo, width: photo-d, height: photo-d, fit: "cover")))
    }
  },
)

// ---------- building blocks ----------
#let section(title) = block(above: 0pt, below: 7pt)[
  #text(size: 10.5pt, weight: "bold", tracking: 0.7pt, upper(title))
  #v(-6pt)
  #line(length: 100%, stroke: 0.8pt + accent)
]

#let job(j) = block(breakable: false, above: 0pt, below: 0pt)[
  #text(weight: "semibold", size: body-size + 0.7pt, j.title) \
  #text(fill: muted, size: body-size - 0.2pt, joined((j.company,) + j.meta))
  #if j.bullets.len() > 0 {
    v(1pt)
    list(..j.bullets.map(b => [#b]))
  }
]

#let edu(e) = block(breakable: false, above: 0pt, below: 0pt)[
  #text(weight: "semibold", e.degree) \
  #text(fill: muted, joined(e.meta))
  #for x in e.details [ \ #x ]
]

// text on the sidebar stays readable whatever its colour (auto-contrast)
#let side-ink  = readable-on(side-bg, dark: ink)
#let side-head = if is-dark(side-bg) { white } else { accent }
#let side-section(title, body) = block(width: side-w, above: 0pt, below: 0pt)[
  #text(size: 9.5pt, weight: "bold", fill: side-head, tracking: 0.7pt, upper(title))
  #v(2pt)
  #set text(size: side-size, fill: side-ink)
  #set list(marker: text(fill: side-head)[•])
  #set par(leading: 0.6em)
  #set list(spacing: 0.6em)
  #body
]

// =====================================================================
// HEADER — first in the text stream
// =====================================================================
#block(below: 0pt)[
  #text(size: 25pt, weight: "bold", d.name)
  #v(-8pt)
  #text(size: 12.5pt, weight: "semibold", fill: accent, d.headline)
  #v(4pt)
  #text(d.summary)
]

// CONTACT — shown at the top of the sidebar, emitted here so ATS read it early.
#let contact-sec = side-section(d.labels.contact,
  d.contact.map(c => fit-line(contact-item(d, c), side-w)).join(linebreak()))
#place(top + left, dx: side-x, dy: side-y0, contact-sec)

// =====================================================================
// MAIN COLUMN — gaps grow (fr) to fill the page
// =====================================================================
#v(7mm); #v(0.6fr)
#section(d.labels.experience)
#for (i, j) in d.experience.enumerate() {
  if i > 0 { v(job-gap); v(1fr) }
  job(j)
}

#if d.other.len() > 0 or d.other_roles.len() > 0 {
  v(11pt); v(1.6fr)
  section(d.labels.other)
  for (i, j) in d.other_roles.enumerate() {
    if i > 0 { v(job-gap); v(1fr) }
    job(j)
  }
  if d.other.len() > 0 {
    if d.other_roles.len() > 0 { v(job-gap); v(1fr) }
    list(..d.other.map(o => [#o]))
  }
}

#if d.education.len() > 0 {
  v(11pt); v(1.6fr)
  section(d.labels.education)
  for (i, e) in d.education.enumerate() {
    if i > 0 { v(5pt); v(0.6fr) }
    edu(e)
  }
}

// =====================================================================
// SIDEBAR — placed last (ATS read it after the main content)
// =====================================================================
#let side = ()
#if d.skills.len() > 0 { side.push(side-section(d.labels.skills, list(..d.skills.map(s => [#s])))) }
#if d.tools.len() > 0 {
  side.push(side-section(d.labels.tools, {
    for (i, g) in d.tools.enumerate() {
      if i > 0 { v(4pt) }
      [#text(weight: "semibold")[#g.label:] #g.items.join(", ")]
    }
  }))
}
#if d.certifications.len() > 0 { side.push(side-section(d.labels.certifications, list(..d.certifications.map(c => [#c])))) }
#if d.languages.len() > 0 { side.push(side-section(d.labels.languages, list(..d.languages.map(l => [#l])))) }
#if d.interests.len() > 0 { side.push(side-section(d.labels.interests, list(..d.interests.map(i => [#i])))) }

#context {
  let y = side-y0 + measure(contact-sec).height
  place(top + left, dx: side-x, dy: y,
    block(width: side-w, height: page-h - top-m - bottom - y)[
      #for s in side {
        v(9pt); v(1fr)
        s
      }
    ])
}
