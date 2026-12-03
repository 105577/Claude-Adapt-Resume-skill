// =====================================================================
// Starter design "classic": one column, serif, thin rules. The safest layout for ATS.
// Font: Source Serif 4 (OFL).
//
// ATS: one column, so the text stream is simply top to bottom.
// Layout: leftover space is spread with fractional spacing (fr) so the page fills evenly.
// Theme keys (content/settings.yaml → theme:): accent, ink, muted, font, paper
// =====================================================================
#import "/lib/cv.typ": *
#let d = load-data()

#let font      = theme(d, "font", "Source Serif 4")
#let paper     = theme(d, "paper", "a4")
#let accent    = theme-color(d, "accent", "#7A2E2E")
#let ink       = theme-color(d, "ink", "#1B1B1B")
#let muted     = theme-color(d, "muted", "#5C5C5C")
#let body-size = style(d, "body_size", 9.6pt)
#let job-gap   = style(d, "job_gap", 6pt)
#let photo-d   = 27mm

#set document(title: d.name + " - CV", author: d.name)
#set text(font: font, size: body-size, fill: ink, lang: d.lang, hyphenate: false)
#set par(justify: false, leading: 0.6em, spacing: 0.6em)
#set list(marker: [•], indent: 2pt, body-indent: 5pt, spacing: 0.5em)
#set page(paper: paper, margin: (x: 17mm, top: 14mm, bottom: 12mm))

#let section(title) = block(above: 0pt, below: 6pt)[
  #text(size: 10.5pt, weight: "bold", fill: accent, tracking: 1pt, upper(title))
  #v(-6pt)
  #line(length: 100%, stroke: 0.5pt + accent)
]

#let job(j) = block(breakable: false, above: 0pt, below: 0pt)[
  #grid(columns: (1fr, auto), column-gutter: 6mm,
    [#text(weight: "bold", j.title)#if j.company != none [, #j.company]],
    text(fill: muted, j.dates),
  )
  #if j.contract != none and j.contract != "" { v(-3pt); text(style: "italic", fill: muted, j.contract) }
  #if j.bullets.len() > 0 { v(1pt); list(..j.bullets.map(b => [#b])) }
]

#let edu(e) = block(breakable: false, above: 0pt, below: 0pt)[
  #text(weight: "bold", e.degree) \
  #text(fill: muted, joined(e.meta, sep: " · "))
  #for x in e.details [ \ #x ]
]

#let line-item(label, body) = [#text(weight: "bold")[#label:] #body]

// =====================================================================
// HEADER
// =====================================================================
#grid(columns: (1fr, auto), column-gutter: 8mm, align: horizon,
  [
    #text(size: 26pt, weight: "bold", d.name)
    #v(-9pt)
    #text(size: 13pt, style: "italic", fill: accent, d.headline)
    #v(2pt)
    // one line, shrunk to fit if needed: a wrapped contact line leaves a dangling "·"
    #text(size: body-size - 0.6pt, fill: muted, layout(size => contact-row(d, sep: "  ·  ", size.width)))
  ],
  if d.photo != none {
    box(width: photo-d, height: photo-d, radius: 50%, clip: true,
      image(d.photo, width: photo-d, height: photo-d, fit: "cover"))
  },
)
#v(5pt)
#text(d.summary)

// =====================================================================
// BODY — gaps grow (fr) to fill the page
// =====================================================================
#v(9pt); #v(0.6fr)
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
#section(d.labels.skills)
#set par(spacing: 0.5em)
#if d.skills.len() > 0 { d.skills.join(", ") }
#for g in d.tools { parbreak(); line-item(g.label, g.items.join(", ")) }
#if d.certifications.len() > 0 { parbreak(); line-item(d.labels.certifications, d.certifications.join("; ")) }
#if d.languages.len() > 0 { parbreak(); line-item(d.labels.languages, d.languages.join(", ")) }
#if d.interests.len() > 0 { parbreak(); line-item(d.labels.interests, d.interests.join(", ")) }
