"""
Group results hub - data analysis, pipelines and vibe-coding apps in one page.

    python -m streamlit run app.py

Edit content.py for text and links; drop result files into assets/<section>/.
"""

import html
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

import style
from content import APPS, INTRO, PIPELINES, SECTIONS, SITE

ROOT = Path(__file__).parent
ASSETS = ROOT / 'assets'
IMAGE_EXT = {'.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp'}
TABLE_EXT = {'.csv', '.tsv', '.xlsx'}
# Columns that say which cell a row is: shown first in any table that has
# them. Display only - the downloaded file keeps its original column order.
ID_COLUMNS = ['well', 'position_index', 'cell_id', 'strain', 'construct']

st.set_page_config(page_title=f"{SITE['group']} · Results", page_icon=None,
                   layout='wide')
style.inject()


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def result_files(sec: dict) -> list[Path]:
    folder = ASSETS / sec['key']
    folder.mkdir(parents=True, exist_ok=True)
    return sorted(f for f in folder.iterdir()
                  if f.suffix.lower() in IMAGE_EXT | TABLE_EXT)


def number_results() -> dict[Path, str]:
    """'Figure 1', 'Table 1', ... numbered through the whole page, in
    section order and then file order, like a paper."""
    labels, n_fig, n_tab = {}, 0, 0
    for sec in SECTIONS:
        for f in result_files(sec):
            if f.suffix.lower() in IMAGE_EXT:
                n_fig += 1
                labels[f] = f'Figure {n_fig}'
            else:
                n_tab += 1
                labels[f] = f'Table {n_tab}'
    return labels


def caption_for(path: Path) -> tuple[str, str]:
    """(title, explanation) from the sidecar <name>.txt: first line is the
    title, the rest the explanation. Without one, a tidied file name."""
    side = path.with_suffix('.txt')
    if side.exists():
        title, _, body = side.read_text(encoding='utf-8').strip().partition('\n')
        return title.strip().rstrip('.'), ' '.join(body.split())
    stem = path.stem
    if stem[:2].isdigit() and stem[2:3] == '_':
        stem = stem[3:]
    return stem.replace('_', ' ').capitalize(), ''


def caption_html(path: Path) -> str:
    title, body = caption_for(path)
    return (f'<div class="figcap"><b>{LABELS[path]}.</b> '
            f'<b>{html.escape(title)}.</b> {html.escape(body)}</div>')


@st.cache_data
def load_table(path: str, mtime: float) -> pd.DataFrame:
    p = Path(path)
    if p.suffix == '.xlsx':
        return pd.read_excel(p)
    return pd.read_csv(p, sep='\t' if p.suffix == '.tsv' else ',')


def render_table(path: Path, key: str, plot: bool):
    try:
        df = load_table(str(path), path.stat().st_mtime)
    except ImportError:
        st.warning(f'{path.name}: install `openpyxl` to read .xlsx, '
                   'or save the sheet as CSV.')
        return
    # tables carry their caption above, figures below, as in a paper
    st.markdown(caption_html(path), unsafe_allow_html=True)
    # only a time course is plotted: numeric first column (time), so summary
    # tables in the same folder stay tables
    if (plot and df.shape[1] >= 2
            and pd.api.types.is_numeric_dtype(df[df.columns[0]])):
        x = df.columns[0]
        num = df.select_dtypes('number').columns.drop(x, errors='ignore')
        if len(num):
            st.line_chart(df, x=x, y=list(num))
    first = [c for c in ID_COLUMNS if c in df.columns]
    shown = df[first + [c for c in df.columns if c not in first]]
    st.dataframe(shown, width='stretch', hide_index=True,
                 height=min(38 + 35 * len(df), 320))
    st.download_button(f'Download {LABELS[path]} (CSV)', path.read_bytes(),
                       file_name=path.name, key=f'dl-{key}-{path.name}')


def is_wide(path: Path) -> bool:
    """Wider than 1.8:1, or a vector image whose size we do not read."""
    if path.suffix.lower() == '.svg':
        return True
    with Image.open(path) as im:
        w, h = im.size
    return w / h > 1.8


def figure_row(images: list[Path]):
    """One wide figure full width, or up to two figures side by side."""
    if not images:
        return
    cols = [st.container()] if is_wide(images[0]) else st.columns(2)
    for col, img in zip(cols, images):
        with col:
            with st.container(border=True):
                st.image(str(img), width='stretch')
                st.markdown(caption_html(img), unsafe_allow_html=True)


def render_section(sec: dict, num: int):
    folder = ASSETS / sec['key']
    style.section_heading(sec['key'], f'{num:02d}', sec['title'],
                          sec['status'])

    notes = folder / 'notes.md'
    st.markdown(notes.read_text(encoding='utf-8') if notes.exists()
                else sec['intro'])

    files = result_files(sec)
    if not files:
        st.markdown(
            f'<div class="empty">No results yet. Add figures or tables to '
            f'<code>assets/{sec["key"]}/</code> and reload the page.</div>',
            unsafe_allow_html=True)
        return

    images = [f for f in files if f.suffix.lower() in IMAGE_EXT]
    tables = [f for f in files if f.suffix.lower() in TABLE_EXT]

    # wide figures (multi-panel plots) get the full width; the rest go two
    # per row, in file order
    pending = []
    for img in images:
        if is_wide(img):
            figure_row(pending)
            pending = []
            figure_row([img])
        else:
            pending.append(img)
            if len(pending) == 2:
                figure_row(pending)
                pending = []
    figure_row(pending)

    for t in tables:
        render_table(t, sec['key'], plot=sec['key'] == 'growth')


# --------------------------------------------------------------------------
# sidebar contents: every section is shown, the links jump to them
# --------------------------------------------------------------------------
n = len(SECTIONS)
with st.sidebar:
    st.markdown('<div class="toc-h">Contents</div>', unsafe_allow_html=True)
    toc = ['<a href="#about"><span>00</span>About</a>']
    toc += [f'<a href="#{s["key"]}"><span>{i:02d}</span>{s["title"]}</a>'
           for i, s in enumerate(SECTIONS, 1)]
    toc += [f'<a href="#pipelines"><span>{n + 1:02d}</span>Analysis pipelines</a>',
            f'<a href="#apps"><span>{n + 2:02d}</span>Software</a>']
    st.markdown('\n'.join(toc), unsafe_allow_html=True)
    st.divider()
    st.caption(f"{SITE['course']}\n\n{SITE['term']}")


# --------------------------------------------------------------------------
# page
# --------------------------------------------------------------------------
style.hero(f"{SITE['group']} — {SITE['term']}", 'Results', SITE['tagline'])
st.markdown('<div class="crumb">Home / <b>Results</b></div>',
            unsafe_allow_html=True)

style.section_heading('about', '00', 'About', 'the course and the team')
st.markdown(INTRO)

LABELS = number_results()
for i, sec in enumerate(SECTIONS, 1):
    style.divider()
    render_section(sec, i)

style.divider()

# pipelines --------------------------------------------------------------
style.section_heading('pipelines', f'{n + 1:02d}', 'Analysis pipelines',
                      'source code')
cols = st.columns(3)
for i, p in enumerate(PIPELINES):
    with cols[i % 3]:
        with st.container(border=True):
            st.markdown(f"**{p['name']}**")
            st.caption(p['what'])
            if p['url']:
                st.link_button('Repository ↗', p['url'],
                               width='stretch')
            else:
                st.markdown('<span class="pill soon">link pending</span>',
                            unsafe_allow_html=True)

# apps -------------------------------------------------------------------
style.divider()
style.section_heading('apps', f'{n + 2:02d}', 'Software',
                      'vibe-coding challenges')
cols = st.columns(len(APPS))
for col, a in zip(cols, APPS):
    with col:
        with st.container(border=True):
            st.markdown(f"### {a['name']}")
            st.markdown(f'<span class="pill">{a["challenge"]}</span>',
                        unsafe_allow_html=True)
            st.write(a['what'])
            b1, b2 = st.columns(2)
            with b1:
                if a['app']:
                    st.link_button('Open app ↗', a['app'], type='primary',
                                   width='stretch')
                else:
                    st.button('Not deployed', disabled=True,
                              key=f"app-{a['name']}", width='stretch')
            with b2:
                if a['repo']:
                    st.link_button('Source ↗', a['repo'],
                                   width='stretch')
            if a['app']:
                st.toggle('Embed in this page', key=f"embed-{a['name']}")

# embedded apps go full width under the cards, not squeezed into a column
for a in APPS:
    if a['app'] and st.session_state.get(f"embed-{a['name']}"):
        st.caption(f"{a['name']} (embedded from {a['app']})")
        st.components.v1.iframe(f"{a['app']}/?embed=true",
                                height=800, scrolling=True)

style.scrollspy()

st.markdown(f'<div class="foot">{SITE["group"]} · {SITE["course"]} · '
            'Built with Streamlit</div>',
            unsafe_allow_html=True)
