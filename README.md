# Synthetic Biology in the Age of AI: results hub

Results page for our team (Yaro Fokken, Büsra Deniz Kücükbayrak) in
*Synthetic Biology in the Age of AI: From DNA to Data* (ZMBH Heidelberg,
winter term 2026/27): microscopy, FACS and growth-curve analysis, links to
our analysis pipelines, and our vibe-coding apps.

## Run it

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## How the site is organised

A small wiki with a top bar of dropdown menus:

| menu | pages |
|---|---|
| Project | Home: the course, the team, links to every page |
| Results | one page per folder below |
| Code | Analysis pipelines, Software |

Every page has a banner, a breadcrumb, a title and subtitle, and a
**Contents** list on the left that follows the section on screen.

On a phone or a narrow window (less than about 820 px left for the page) the
sidebar folds away by itself and comes back when the window is wide again.
The **Contents** button at the bottom left (**Menu** on phones, where the
sidebar also holds the page menus) opens it over the page; picking a section
closes it again.

## Adding results

No code changes needed. Put files in the page's folder and reload:

| folder | page |
|---|---|
| `assets/design/` | Construct design (shown before the results) |
| `assets/microscopy/` | Fluorescence microscopy |
| `assets/facs/` | Flow cytometry (FACS) |
| `assets/growth/` | Growth curves |

- Images (`.png .jpg .svg ...`) are shown as figures; tables (`.csv .tsv .xlsx`)
  as tables.
- Figures and tables are numbered per page in file-name order (Figure 1, 2, ...
  and Table 1, 2, ...): prefix files `01_`, `02_`, ...
- A `.txt` file with the same name as a figure or table is its caption:
  the **first line is the title**, the rest is the explanation, e.g.
  `01_expression.txt`:

  ```
  Expression level of the group 3 constructs
  a, mNeonGreen; b, mScarlet-I, on separate axes because ...
  ```

  Captions are plain text, not Markdown: `**bold**` would show its asterisks.
- `notes.md` is the page's text. Every `## Heading` starts a section with its
  own header and Contents entry; text before the first heading is the
  "Overview".
- A figure or table is shown at the end of the first section that cites it
  ("Figure 3", "Figures 3–4", "Tables 1 and 2"). Files no section cites go
  into "More figures" or "Data tables" at the end of the page.
- Adding a figure renumbers the ones after it, so check the references in
  that page's `notes.md`.

## Banner photos

Each page's hero shows a photo from `static/banners/` (served by Streamlit's
static file serving, switched on in `.streamlit/config.toml`). Which file,
which part of it, and its credit are set in `BANNERS` in `content.py`. All
current photos are from Wikimedia Commons (CC0, public domain, CC BY,
CC BY-SA); the credit line in the banner is required by the CC BY and
CC BY-SA licences, so update it when you swap a photo. Keep photos about
1600 px wide.

Text, pipeline links and app links live in `content.py`; page layout in
`wiki.py` and `app.py`; styling in `style.py` and `.streamlit/config.toml`.

## Working together

Pull before you start, push when you're done:

```bash
git pull
git add assets/
git commit -m "Add FACS histograms"
git push
```

Keep figures reasonably small (PNG export, not raw `.nd2` / `.fcs` files):
raw data does not belong in this repository.
