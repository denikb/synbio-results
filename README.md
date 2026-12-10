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

## Adding results

No code changes needed. Put files in the section's folder and reload:

| folder | section |
|---|---|
| `assets/microscopy/` | Fluorescence microscopy |
| `assets/facs/` | Flow cytometry (FACS) |
| `assets/growth/` | Growth curves |

- Images (`.png .jpg .svg ...`) are shown as figures; tables (`.csv .tsv .xlsx`)
  as tables. In `growth/`, a CSV with time in the first column is plotted.
- Files are shown in name order: prefix them `01_`, `02_`, ...
- A `.txt` file with the same name as a figure or table is its caption.
- A `notes.md` in a folder replaces that section's intro text.

Text, pipeline links and app links live in `content.py`; styling in `style.py`.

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
