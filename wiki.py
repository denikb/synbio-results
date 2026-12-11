"""
wiki.py - building blocks shared by every page: banner, breadcrumb, title,
the Contents list, sections, and numbered figures and tables.

A results page is built from its folder under assets/:

  notes.md       text of the page; every '## Heading' starts a section
                 (text before the first heading is the 'Overview')
  images         figures, numbered Figure 1, 2, ... in file-name order
  tables         .csv/.tsv/.xlsx, numbered Table 1, 2, ...
  <file>.txt     caption of the figure or table with the same name
  data/          files offered for download rather than displayed; the
                 sidecar there is <file.ext>.txt, keeping the extension,
                 because a published dataset may itself contain a .txt. An
                 optional data/order.txt, one file name per line, sets the
                 order; the rest follow alphabetically. They appear under the
                 page's 'Data availability' heading

Each figure and table is placed at the end of the first section whose text
cites it ('Figure 3', 'Figures 3-4', 'Tables 1 and 2'); the rest go into
'More figures' and 'Data tables' at the end of the page.
"""

import html
import re
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

import style

ROOT = Path(__file__).parent
ASSETS = ROOT / 'assets'
IMAGE_EXT = {'.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp'}
TABLE_EXT = {'.csv', '.tsv', '.xlsx'}
# Columns that say which cell a row is: shown first in any table that has
# them. Display only - the downloaded file keeps its original column order.
ID_COLUMNS = ['well', 'position_index', 'cell_id', 'strain', 'construct']

# 'Figure 3', 'Figures 3–4', 'Tables 1 and 2', 'Figures 6, 7'
CITE = re.compile(r'\b(Figure|Table)s?\s+(\d+(?:\s*(?:[–-]|,|and)\s*\d+)*)')


# --------------------------------------------------------------------------
# text
# --------------------------------------------------------------------------
def slug(text: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-') or 'section'


def split_sections(md: str, first: str = 'Overview') -> list[tuple[str, str]]:
    """[(heading, markdown body), ...] from '## ' headings."""
    sections, title, buf, named = [], first, [], False
    for line in md.strip().splitlines():
        if line.startswith('## '):
            if named or '\n'.join(buf).strip():
                sections.append((title, '\n'.join(buf).strip()))
            title, buf, named = line[3:].strip(), [], True
        else:
            buf.append(line)
    if named or '\n'.join(buf).strip():
        sections.append((title, '\n'.join(buf).strip()))
    return sections


def citations(text: str) -> list[tuple[str, int]]:
    """('Figure', 3), ('Table', 1), ... in the order the text cites them."""
    out = []
    for kind, nums in CITE.findall(text):
        for part in re.split(r'\s*(?:,|and)\s*', nums):
            if re.search(r'[–-]', part):
                a, b = (int(v) for v in re.split(r'\s*[–-]\s*', part))
                out += [(kind, n) for n in range(a, b + 1)]
            elif part.strip():
                out.append((kind, int(part)))
    return out


# --------------------------------------------------------------------------
# page furniture
# --------------------------------------------------------------------------
def page_top(kicker: str, title: str, tagline: str, trail: tuple[str, ...],
             status: str = '', photo: dict | None = None):
    """Hero (with the page's banner photo), then the breadcrumb:
    Home / ... / current page (only Home is a link, the current page is
    highlighted)."""
    st.markdown('<div id="page-top"></div>', unsafe_allow_html=True)
    style.hero(kicker, title, tagline, status, photo)
    parts = ['<a href="/" target="_self">Home</a>'] + \
        [html.escape(t) for t in trail[:-1]]
    if trail:
        parts.append(f'<b>{html.escape(trail[-1])}</b>')
    else:
        parts = ['<b>Home</b>']
    st.markdown('<div class="crumb">' + ' / '.join(parts) + '</div>',
                unsafe_allow_html=True)


def heading(num: int, text: str, note: str = ''):
    style.section_heading(slug(text), f'{num:02d}', text, note)


def contents(titles: list[str]):
    """Sticky Contents list in the sidebar, numbered like the headings."""
    links = ''.join(f'<a href="#{slug(t)}"><span>{i:02d}</span>'
                    f'{html.escape(t)}</a>' for i, t in enumerate(titles, 1))
    with st.sidebar:
        st.markdown(f'<div class="toc"><div class="toc-h">Contents</div>'
                    f'{links}</div>', unsafe_allow_html=True)


def back_to_top():
    st.markdown('<a class="to-top" href="#page-top" title="Back to top">'
                '&uarr;</a>', unsafe_allow_html=True)


def footer(text: str):
    st.markdown(f'<div class="foot">{html.escape(text)}</div>',
                unsafe_allow_html=True)


# --------------------------------------------------------------------------
# figures and tables
# --------------------------------------------------------------------------
def result_files(key: str) -> list[Path]:
    folder = ASSETS / key
    folder.mkdir(parents=True, exist_ok=True)
    return sorted(f for f in folder.iterdir()
                  if f.suffix.lower() in IMAGE_EXT | TABLE_EXT)


def data_files(key: str) -> list[Path]:
    """Files under assets/<key>/data/, offered whole rather than displayed.

    A published dataset is not a figure: it is too large to show, and the
    point of it is the download. The .txt sidecar works exactly as it does
    for a figure, so the convention is the same one.
    """
    folder = ASSETS / key / 'data'
    if not folder.is_dir():
        return []
    names = {f.name for f in folder.iterdir() if f.is_file()}
    # A sidecar is a .txt whose name without that suffix is also here. Testing
    # for the companion rather than for the extension keeps a dataset's own
    # LICENSE.txt a file to download instead of mistaking it for a caption.
    listing = folder / 'order.txt'
    files = [f for f in folder.iterdir()
             if f.is_file() and f.name != 'order.txt'
             and not (f.suffix.lower() == '.txt' and f.name[:-4] in names)]
    # Alphabetical order would lead with the checksums; the useful order is
    # the dataset's own, so honour order.txt where the publisher wrote one.
    rank = {}
    if listing.exists():
        rank = {n.strip(): i for i, n in
                enumerate(listing.read_text(encoding='utf-8').splitlines())
                if n.strip()}
    return sorted(files, key=lambda f: (rank.get(f.name, len(rank)), f.name))


def data_caption(path: Path) -> tuple[str, str]:
    """(title, explanation) from <file.ext>.txt beside the file."""
    side = path.with_name(path.name + '.txt')
    if side.exists():
        head, _, body = side.read_text(encoding='utf-8').strip().partition('\n')
        return head.strip().rstrip('.'), ' '.join(body.split())
    return path.name, ''


def human_size(n: int) -> str:
    for unit, cut in (('MB', 1 << 20), ('kB', 1 << 10)):
        if n >= cut:
            return f'{n / cut:.1f} {unit}'
    return f'{n} B'


def render_downloads(files: list[Path], lead: Path | None = None):
    """One row per file: what it is, how big, and a button to take it."""
    if not files:
        return
    ordered = ([lead] + [f for f in files if f != lead]) if lead else files
    for f in ordered:
        head, body = data_caption(f)
        c1, c2 = st.columns([3, 1], vertical_alignment='center')
        with c1:
            st.markdown(
                f'<div class="dlrow"><b>{html.escape(head)}</b>'
                f'<span class="dlmeta"> · {html.escape(f.name)} · '
                f'{human_size(f.stat().st_size)}</span>'
                f'<div class="dlwhat">{html.escape(body)}</div></div>',
                unsafe_allow_html=True)
        with c2:
            st.download_button(
                'Download', data=f.read_bytes(), file_name=f.name,
                key=f'data-{f.parent.parent.name}-{f.name}',
                width='stretch')


def number(files: list[Path]) -> dict[Path, tuple[str, int]]:
    """Figure 1, 2, ... and Table 1, 2, ... in file order, per page."""
    labels, n = {}, {'Figure': 0, 'Table': 0}
    for f in files:
        kind = 'Figure' if f.suffix.lower() in IMAGE_EXT else 'Table'
        n[kind] += 1
        labels[f] = (kind, n[kind])
    return labels


CALC_MARK = 'How calculated:'


def caption_parts(path: Path) -> tuple[str, str, list[str]]:
    """(title, explanation, calculation lines) from the sidecar <name>.txt.

    The first line is the title and the rest the explanation, up to an
    optional line reading 'How calculated:'; every line after that is one
    paragraph of the calculation box shown under the caption. Without a
    sidecar, a tidied file name.
    """
    side = path.with_suffix('.txt')
    if side.exists():
        text = side.read_text(encoding='utf-8').strip()
        text, _, calc = text.partition('\n' + CALC_MARK)
        head, _, body = text.partition('\n')
        calc_lines = [' '.join(l.split()) for l in calc.splitlines() if l.strip()]
        return head.strip().rstrip('.'), ' '.join(body.split()), calc_lines
    stem = path.stem
    if stem[:2].isdigit() and stem[2:3] == '_':
        stem = stem[3:]
    return stem.replace('_', ' ').capitalize(), '', []


def caption_for(path: Path) -> tuple[str, str]:
    """(title, explanation), without the calculation box."""
    head, body, _ = caption_parts(path)
    return head, body


def caption_html(path: Path, label: str) -> str:
    head, body, calc = caption_parts(path)
    box = ''
    if calc:
        paras = ''.join(f'<p>{html.escape(l)}</p>' for l in calc)
        box = (f'<div class="calcbox"><div class="calcbox-h">How the values were '
               f'calculated</div>{paras}</div>')
    return (f'<div class="figcap"><b>{label}.</b> '
            f'<b>{html.escape(head)}.</b> {html.escape(body)}</div>{box}')


@st.cache_data
def load_table(path: str, mtime: float) -> pd.DataFrame:
    p = Path(path)
    if p.suffix == '.xlsx':
        return pd.read_excel(p)
    return pd.read_csv(p, sep='\t' if p.suffix == '.tsv' else ',')


def render_table(path: Path, label: str):
    try:
        df = load_table(str(path), path.stat().st_mtime)
    except ImportError:
        st.warning(f'{path.name}: install `openpyxl` to read .xlsx, '
                   'or save the sheet as CSV.')
        return
    # tables carry their caption above, figures below, as in a paper
    st.markdown(caption_html(path, label), unsafe_allow_html=True)
    first = [c for c in ID_COLUMNS if c in df.columns]
    shown = df[first + [c for c in df.columns if c not in first]]
    st.dataframe(shown, width='stretch', hide_index=True,
                 height=min(38 + 35 * len(df), 320))
    st.download_button(f'Download {label} (CSV)', path.read_bytes(),
                       file_name=path.name, key=f'dl-{path.parent.name}-{path.name}')


def is_wide(path: Path) -> bool:
    """Wider than 1.8:1, or a vector image whose size we do not read."""
    if path.suffix.lower() == '.svg':
        return True
    with Image.open(path) as im:
        w, h = im.size
    return w / h > 1.8


def figure_row(images: list[tuple[Path, str]]):
    """One wide figure full width, or up to two figures side by side.
    A figure with no partner also takes the full width, rather than half a
    row with a gap beside it."""
    if not images:
        return
    cols = ([st.container()] if len(images) == 1 or is_wide(images[0][0])
            else st.columns(2))
    for col, (img, label) in zip(cols, images):
        with col:
            with st.container(border=True):
                st.image(str(img), width='stretch')
                st.markdown(caption_html(img, label), unsafe_allow_html=True)


def render_figures(images: list[tuple[Path, str]]):
    """Wide figures get the full width; the rest go two per row."""
    pending = []
    for item in images:
        if is_wide(item[0]):
            figure_row(pending)
            pending = []
            figure_row([item])
        else:
            pending.append(item)
            if len(pending) == 2:
                figure_row(pending)
                pending = []
    figure_row(pending)


# --------------------------------------------------------------------------
# a whole results page
# --------------------------------------------------------------------------
def results_page(sec: dict, kicker: str, trail: tuple[str, ...], foot: str,
                 photo: dict | None = None):
    folder = ASSETS / sec['key']
    notes = folder / 'notes.md'
    sections = split_sections(notes.read_text(encoding='utf-8')
                              if notes.exists() else sec['intro'])

    files = result_files(sec['key'])
    data = data_files(sec['key'])
    labels = number(files)
    by_label = {v: k for k, v in labels.items()}

    # each file goes to the first section that cites it
    home = {}
    for i, (_, body) in enumerate(sections):
        for ref in citations(body):
            if ref in by_label and by_label[ref] not in home:
                home[by_label[ref]] = i
    placed = {i: [] for i in range(len(sections))}
    for f in files:
        if f in home:
            placed[home[f]].append(f)
    extra_figs = [f for f in files if f not in home and labels[f][0] == 'Figure']
    extra_tabs = [f for f in files if f not in home and labels[f][0] == 'Table']
    if extra_figs:
        sections.append(('More figures', ''))
        placed[len(sections) - 1] = extra_figs
    if extra_tabs:
        sections.append(('Data tables', ''))
        placed[len(sections) - 1] = extra_tabs
    if not files:
        sections.append(('Results', ''))
        placed[len(sections) - 1] = []
    # The dataset goes under its own heading, written in notes.md like any
    # other; without one it still gets a home at the end of the page.
    data_at = next((i for i, (t, _) in enumerate(sections)
                    if slug(t) == 'data-availability'), None)
    if data and data_at is None:
        sections.append(('Data availability', ''))
        placed[len(sections) - 1] = []
        data_at = len(sections) - 1

    contents([t for t, _ in sections])
    page_top(kicker, sec['title'], sec['short'], trail, sec['status'], photo)

    for i, (head, body) in enumerate(sections):
        heading(i + 1, head)
        if body:
            st.markdown(body)
        mine = sorted(placed.get(i, []), key=lambda f: labels[f])
        figs = [(f, f'{labels[f][0]} {labels[f][1]}') for f in mine
                if labels[f][0] == 'Figure']
        tabs = [(f, f'{labels[f][0]} {labels[f][1]}') for f in mine
                if labels[f][0] == 'Table']
        render_figures(figs)
        for f, lab in tabs:
            render_table(f, lab)
        if data and i == data_at:
            render_downloads(data, lead=next(
                (f for f in data if f.suffix.lower() == '.zip'), None))
        if head == 'Results' and not files:
            st.markdown(
                f'<div class="empty">No results yet. Add figures or tables to '
                f'<code>assets/{sec["key"]}/</code> and reload the page.</div>',
                unsafe_allow_html=True)

    back_to_top()
    footer(foot)
