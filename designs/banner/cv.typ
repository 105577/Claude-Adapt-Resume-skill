// =====================================================================
// Starter design "banner": coloured header band with the name, one main column,
// skills/tools in two columns at the bottom. Font: Poppins (OFL).
//
// ATS: the band is a background shape; all text is real text in reading order
//      (name → headline → contact → summary → experience → education → skills…).
//      The bottom `columns(2)` flows left column first, then right: still in order.
// Layout: leftover space is spread with fractional spacing (fr).
// Theme keys (content/settings.yaml → theme:): accent, band, ink, muted, font, paper
// =====================================================================
#import "/lib/cv.typ": *
#let d = load-data()

#let font      = theme(d, "font", "Poppins")
#let paper     = theme(d, "paper", "a4")
#let band      = theme-color(d, "band", "#22313F")
#let accent    = theme-color(d, "accent", "#E07A3F")
#let ink       = theme-color(d, "ink", "#1C1C1C")
#let muted     = theme-color(d, "muted", "#5B5B5B")
#let body-size = style(d, "body_size", 8.8pt)
#let job-gap   = style(d, "job_gap", 6pt)
#let band-h    = style(d, "band_h", 40mm)
#let margin-x  = 15mm
#let photo-d   = 27mm

#set document(title: d.name + " - CV", author: d.name)
#set text(font: font, size: body-size, fill: ink, lang: d.lang, hyphenate: false)
#set par(justify: false, leading: 0.62em, spacing: 0.62em)
#set list(marker: text(fill: accent)[•], indent: 1pt, body-indent: 5pt, spacing: 0.55em)
#set page(
  paper: paper,
  margin: (x: margin-x, top: 0mm, bottom: 11mm),
  background: {
    place(top + left, rect(width: 100%, height: band-h, fill: band))
    if d.photo != none {
      place(top + right, dx: -margin-x, dy: (band-h - photo-d) / 2,
        box(width: photo-d, height: photo-d, radius: 50%, clip: true,
          image(d.photo, width: photo-d, height: photo-d, fit: "cover")))
    }
  },
)

#let section(title) = block(above: 0pt, below: 6pt,
  text(size: 11pt, weight: "bold", fill: band, tracking: 0.5pt, upper(title)))

#let job(j) = block(breakable: false, above: 0pt, below: 0pt)[
  #text(weight: "semibold", fill: accent, size: body-size + 0.6pt, j.title) \
  #text(style: "italic", fill: muted, joined((j.company,) + j.meta))
  #if j.bullets.len() > 0 { v(1pt); list(..j.bullets.map(b => [#b])) }
]

#let edu(e) = block(breakable: false, above: 0pt, below: 0pt)[
  #text(weight: "semibold", e.degree) \
  #text(fill: muted, joined(e.meta))
  #for x in e.details [ \ #x ]
]

#let small-section(title, body) = block(breakable: false, above: 0pt, below: 9pt)[
  #text(size: 9.5pt, weight: "bold", fill: band, upper(title))
  #v(1pt)
  #body
]

// =====================================================================
// HEADER (text over the background band)
// =====================================================================
#let text-w = if d.photo != none { 100% - photo-d - 8mm } else { 100% }
#block(height: band-h, width: text-w, inset: (top: 9mm), above: 0pt, below: 0pt)[
  #set text(fill: readable-on(band))   // auto-contrast: the band colour changes per person
  #text(size: 25pt, weight: "extrabold", tracking: 0.3pt, d.name)
  #v(-9pt)
  #text(size: 12pt, weight: "medium", fill: accent, d.headline)
  #v(1pt)
  // one line, shrunk to fit if needed: a wrapped contact line leaves a dangling separator
  #text(size: body-size - 0.4pt, layout(size => contact-row(d, sep: "   |   ", size.width)))
]
#v(6mm)
#text(d.summary)

// =====================================================================
// BODY — gaps grow (fr) to fill the page
// =====================================================================
#v(8pt); #v(0.6fr)
#section(d.labels.experience)
#for (i, j) in d.experience.enumerate() {
  if i > 0 { v(job-gap); v(1fr) }
  job(j)
}

#if d.other.len() > 0 or d.other_roles.len() > 0 {
  v(10pt); v(1.4fr)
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
  v(10pt); v(1.4fr)
  section(d.labels.education)
  for (i, e) in d.education.enumerate() {
    if i > 0 { v(5pt); v(0.6fr) }
    edu(e)
  }
}

#v(10pt); #v(1.4fr)
#line(length: 100%, stroke: 0.6pt + band.lighten(60%))
#v(4pt)
#columns(2, gutter: 9mm)[
  #if d.skills.len() > 0 { small-section(d.labels.skills, d.skills.join(" · ")) }
  #if d.tools.len() > 0 {
    small-section(d.labels.tools, {
      for (i, g) in d.tools.enumerate() {
        if i > 0 { v(2pt) }
        [#text(weight: "semibold")[#g.label:] #g.items.join(", ")]
      }
    })
  }
  #colbreak()
  #if d.certifications.len() > 0 { small-section(d.labels.certifications, d.certifications.join(linebreak())) }
  #if d.languages.len() > 0 { small-section(d.labels.languages, d.languages.join(" · ")) }
  #if d.interests.len() > 0 { small-section(d.labels.interests, d.interests.join(" · ")) }
]
