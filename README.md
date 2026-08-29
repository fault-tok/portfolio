# Portfolio — Nuttasit Sensed

An engineering portfolio covering three years of building enterprise loyalty and CRM
platforms, published in English and Thai.

**Read it:** [English](en.html) · [ภาษาไทย](th.html) — both pages carry a switch
between the two, and the site root opens the English edition.

---

## What is not in here

The code behind the work described in these pages belongs to my employer, so the pages
name no employer, no client and no product, and contain none of that source code. Where
one piece of work has to be distinguished from another it is called Programme A, B or C.

The screenshots are real screens, captured from an internal environment running entirely
on mock data — no customer records, no client branding.

## Layout

```
index.html      entry point, redirects to en.html
en.html         the portfolio, English
th.html         the portfolio, Thai
img/            the six screenshots the pages use
src/            editable sources for both pages
scripts/
  build.py      builds en.html and th.html from src/ + img/
```

`en.html` and `th.html` are generated. Edit `src/portfolio-en.html` and
`src/portfolio-th.html` instead, then rebuild.

## Build

Python 3, no dependencies:

```sh
python scripts/build.py --standalone .
```

That wraps each source fragment in a complete HTML document and points the image
references at `img/`. The sources are fragments rather than whole documents because they
are also published to a host that supplies its own document shell; the build step is what
makes them standalone.

## Notes on the pages themselves

- One typeface throughout (Noto Sans Thai, which carries Latin too), with weight and size
  doing the work a second family would normally do.
- Committed to a single light theme rather than following the reader's colour scheme, so
  every colour is a literal and the pages hold their appearance anywhere.
- The seven diagrams are hand-authored inline SVG — no chart library, no runtime, no
  external requests beyond the webfont.
- Thai and English are set separately: the Thai pages use looser leading and no uppercase
  or wide tracking on labels, because Thai combining marks break under both.

## Licence

The writing, layout and diagrams here are mine. Please do not reuse them as your own
portfolio. Feel free to borrow techniques.
