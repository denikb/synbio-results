"""style.py - dark, restrained look: near-black, bone white, one crimson accent.
Shared by every page of the site; the layout pieces are in wiki.py."""

import html

import streamlit as st
import streamlit.components.v1 as components

BG = '#0D0B0E'
PANEL = '#17131A'
BONE = '#E6E0E4'
DIM = '#8C8290'
RULE = '#2E2631'
GRAY = '#5E5762'      # gradient lines
GRAY_LT = '#A39CA6'
CRIMSON = '#A3294F'

SERIF = "'Cormorant Garamond', 'EB Garamond', Georgia, serif"
MONO = "'IBM Plex Mono', ui-monospace, monospace"

FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Cormorant+Garamond:wght@500;600&family=IBM+Plex+Mono&display=swap">')

CSS = f"""
<style>
.block-container {{ padding-top: 1.2rem; max-width: 1100px; }}
h1, h2, h3 {{ font-family: {SERIF} !important; font-weight: 600 !important;
             letter-spacing: .01em; }}

/* hero */
.hero {{
  position: relative; overflow: hidden; padding: 4rem 2.6rem 3rem;
  border: 1px solid {RULE};
  background:
    radial-gradient(ellipse at 100% 0%, rgba(163,41,79,.35), transparent 55%),
    repeating-linear-gradient(90deg, rgba(255,255,255,.025) 0 1px, transparent 1px 64px),
    #050405;
  margin-bottom: .6rem;
}}
.hero .kicker {{
  font-family: {MONO}; font-size: .72rem; letter-spacing: .28em;
  text-transform: uppercase; color: {DIM};
}}
.hero h1 {{
  font-size: 4.2rem !important; margin: .3rem 0 .4rem; padding: 0;
  color: {BONE}; line-height: 1;
}}
.hero .rule {{ width: 56px; height: 2px; background: {CRIMSON}; margin: .9rem 0; }}
.hero .tag {{ color: {DIM}; max-width: 34rem; }}

.crumb {{ font-family: {MONO}; font-size: .72rem; letter-spacing: .12em;
         text-transform: uppercase; color: {DIM}; margin: .5rem 0 0;
         padding-bottom: .9rem;
         background: linear-gradient(90deg, {GRAY_LT}, {GRAY} 30%, transparent 80%)
                     bottom left / 100% 1px no-repeat; }}
.crumb b {{ color: {CRIMSON}; font-weight: 400; }}

/* section headings */
.sec-h {{
  display: flex; align-items: baseline; gap: 1rem;
  padding-bottom: .5rem; margin: 2.2rem 0 1rem; scroll-margin-top: 4.5rem;
  background: linear-gradient(90deg, {GRAY_LT}, {GRAY} 35%, transparent)
              bottom left / 100% 1px no-repeat;
}}
.sec-h .num {{ font-family: {MONO}; font-size: .8rem; color: {CRIMSON}; }}
.sec-h .ttl {{ font-family: {SERIF}; font-size: 2.1rem; font-weight: 600;
              color: {BONE}; line-height: 1.1; }}
.sec-h .note {{ margin-left: auto; font-family: {MONO}; font-size: .68rem;
               letter-spacing: .16em; text-transform: uppercase; color: {DIM}; }}

/* double hairline between sections: a gray line and a fainter, shorter one */
.divider {{ height: 5px; margin: 2.8rem 0 0;
  background:
    linear-gradient(90deg, transparent, {GRAY_LT} 50%, transparent) top / 100% 1px no-repeat,
    linear-gradient(90deg, transparent, {GRAY} 50%, transparent) bottom / 55% 1px no-repeat; }}

/* placeholder for sections still waiting on data */
.empty {{
  border: 1px dashed {RULE}; padding: 1.3rem 1.4rem; color: {DIM};
  font-size: .92rem; background: rgba(255,255,255,.012);
}}
.empty code {{ color: {BONE}; background: {PANEL}; }}

.pill {{
  display: inline-block; font-family: {MONO}; font-size: .66rem;
  letter-spacing: .1em; text-transform: uppercase;
  padding: .1rem .5rem; border: 1px solid {BONE}; color: {BONE};
}}
.pill.soon {{ border-color: {RULE}; color: {DIM}; }}

/* bordered cards: square, quiet (st.container(border=True)) */
div[data-testid="stVerticalBlock"] {{
  border-radius: 0 !important; border-color: {RULE} !important;
}}
button, a[data-testid="stBaseLinkButton-secondary"],
a[data-testid="stBaseLinkButton-primary"] {{ border-radius: 0 !important; }}

/* paper-style captions: 'Figure 1. Title. Explanation.' */
.figcap {{ font-size: .86rem; line-height: 1.5; color: {DIM}; margin: .5rem 0 .3rem; }}
.figcap b {{ color: {BONE}; font-weight: 600; }}
.figcap b:first-child {{ color: {CRIMSON}; }}
/* "how the values were calculated" box under a figure caption */
.calcbox {{ font-size: .8rem; line-height: 1.5; color: {DIM}; margin: .35rem 0 .4rem;
  padding: .45rem .75rem; border-left: 3px solid {CRIMSON};
  background: rgba(255,255,255,.04); border-radius: 0 4px 4px 0; }}
.calcbox-h {{ font-size: .68rem; letter-spacing: .12em; text-transform: uppercase;
  color: {BONE}; margin-bottom: .2rem; font-weight: 600; }}
.calcbox p {{ margin: 0 0 .25rem; }}
.calcbox p:last-child {{ margin-bottom: 0; }}
.dlrow {{ font-size: .9rem; line-height: 1.45; margin: .35rem 0; }}
.dlrow b {{ color: {BONE}; font-weight: 600; }}
.dlmeta {{ color: {DIM}; font-size: .8rem; }}
.dlwhat {{ color: {DIM}; font-size: .84rem; margin-top: .15rem; }}

/* figures are white-background plots: give them a thin frame */
div[data-testid="stImage"] img {{ border: 1px solid {RULE}; }}

/* sidebar contents */
section[data-testid="stSidebar"] {{
  border-right: 1px solid;
  border-image: linear-gradient(180deg, transparent, {GRAY} 25%, {GRAY} 75%, transparent) 1;
}}
section[data-testid="stSidebar"] .toc a {{
  color: {DIM}; text-decoration: none; display: block; padding: .22rem 0;
  font-size: .92rem;
}}
section[data-testid="stSidebar"] .toc a span {{
  font-family: {MONO}; font-size: .7rem; color: {CRIMSON};
  display: inline-block; width: 2.2rem;
}}
section[data-testid="stSidebar"] .toc a:hover {{ color: {BONE}; }}
/* the section currently on screen (set by scrollspy) */
section[data-testid="stSidebar"] .toc a {{ border-left: 2px solid transparent;
  padding-left: .6rem; margin-left: -.6rem; transition: color .15s, border-color .15s; }}
section[data-testid="stSidebar"] .toc a.active {{ color: {BONE}; border-left-color: {CRIMSON}; }}
.toc-h {{ font-family: {MONO}; font-size: .7rem; letter-spacing: .24em;
         text-transform: uppercase; color: {BONE}; margin: .4rem 0 .8rem; }}

/* --- multipage layout --------------------------------------------- */
/* top bar with the dropdown menus: page background, gradient hairline */
header[data-testid="stHeader"] {{ background: {BG};
  border-bottom: 1px solid;
  border-image: linear-gradient(90deg, transparent, {GRAY} 20%, {GRAY} 80%, transparent) 1; }}
.block-container {{ padding-top: 4.2rem; }}
.hero h1 a, .hero [data-testid="stHeaderActionElements"] {{ display: none !important; }}
.hero-pill {{ margin-top: 1.1rem; }}
/* banner photo: right two thirds, darkened, faded into the hero's black */
.hero.has-img {{ padding-bottom: 3.4rem; }}
.hero.has-img > * {{ position: relative; z-index: 2; }}
.hero.has-img > .hero-img {{ position: absolute; z-index: 0; inset: 0 0 0 32%;
  background-size: cover; background-repeat: no-repeat;
  filter: grayscale(.3) brightness(.6) contrast(1.05); }}
.hero.has-img > .hero-fade {{ position: absolute; z-index: 1; inset: 0;
  background:
    linear-gradient(90deg, #050405 32%, rgba(5,4,5,.82) 46%, rgba(5,4,5,.2) 78%, rgba(5,4,5,.35)),
    radial-gradient(ellipse at 100% 0%, rgba(163,41,79,.35), transparent 55%); }}
.hero.has-img h1 {{ text-shadow: 0 0 22px #050405, 0 0 6px #050405; }}
.hero.has-img > .credit {{ position: absolute; z-index: 3; right: .8rem; bottom: .55rem;
  font-family: {MONO}; font-size: .6rem; letter-spacing: .06em; color: {DIM}; }}
.hero .credit a {{ color: {DIM}; text-decoration: none; border-bottom: 1px dotted {GRAY}; }}
.hero .credit a:hover {{ color: {BONE}; }}
.crumb a {{ color: {DIM}; text-decoration: none; }}
.crumb a:hover {{ color: {BONE}; }}
/* section headings sit under the fixed top bar when jumped to */
.sec-h {{ scroll-margin-top: 5rem; }}
/* cards linking to the other pages */
.card-ttl {{ font-family: {SERIF}; font-size: 1.45rem; font-weight: 600;
  color: {BONE}; line-height: 1.15; margin: .5rem 0 .2rem; }}
/* back to top: square, crimson rule, like the pills */
.to-top {{ position: fixed; right: 26px; bottom: 26px; z-index: 50;
  width: 42px; height: 42px; border: 1px solid {CRIMSON}; background: {BG};
  color: {BONE} !important; text-decoration: none !important;
  display: flex; align-items: center; justify-content: center;
  font-family: {MONO}; font-size: 1.1rem; }}
.to-top:hover {{ background: {CRIMSON}; }}
/* narrow windows: the sidebar lies over the page instead of squeezing it */
body.sb-narrow section[data-testid="stSidebar"] {{ position: fixed !important;
  top: 0; left: 0; height: 100vh; z-index: 999991;
  box-shadow: 0 0 48px rgba(0,0,0,.75); }}
/* the button that opens the sidebar: bottom left, mirrors back-to-top */
.sb-open {{ position: fixed; left: 26px; bottom: 26px; z-index: 999990;
  display: none; align-items: center; gap: .55rem; height: 42px; padding: 0 .9rem;
  border: 1px solid {CRIMSON}; background: {BG}; color: {BONE}; cursor: pointer;
  font-family: {MONO}; font-size: .7rem; letter-spacing: .2em; text-transform: uppercase; }}
.sb-open .ico {{ font-size: .95rem; letter-spacing: 0; color: {CRIMSON}; }}
.sb-open:hover {{ background: {CRIMSON}; }}
.sb-open:hover .ico {{ color: {BONE}; }}
.sb-open.show {{ display: inline-flex; }}
/* phones: smaller hero, photo behind the whole hero, no heading notes */
@media (max-width: 640px) {{
  .hero {{ padding: 2.6rem 1.3rem 2.6rem; }}
  .hero h1 {{ font-size: 2.6rem !important; }}
  .hero.has-img > .hero-img {{ inset: 0; }}
  .hero.has-img > .hero-fade {{ background:
    linear-gradient(180deg, rgba(5,4,5,.55), rgba(5,4,5,.88)),
    radial-gradient(ellipse at 100% 0%, rgba(163,41,79,.35), transparent 55%); }}
  .hero.has-img > .credit {{ left: 1.3rem; right: 1rem; }}
  .sec-h .note {{ display: none; }}
  .sec-h .ttl {{ font-size: 1.75rem; }}
}}

footer {{ visibility: hidden; }}
.foot {{
  margin-top: 3.5rem; padding-top: 1rem; border-top: 1px solid;
  border-image: linear-gradient(90deg, transparent, {GRAY_LT}, transparent) 1;
  font-family: {MONO}; font-size: .66rem; letter-spacing: .12em;
  text-transform: uppercase; color: {DIM}; text-align: center;
}}
</style>
"""


def inject():
    # One line: Markdown ends an HTML block at a blank line, which would
    # spill the rest of the stylesheet onto the page as text.
    st.markdown(FONTS, unsafe_allow_html=True)
    st.markdown(' '.join(CSS.split()), unsafe_allow_html=True)


def hero(kicker: str, title: str, tagline: str, status: str = '',
         photo: dict | None = None):
    """photo: a content.BANNERS entry - drawn darkened on the right, faded
    into the hero, with its credit at the bottom right."""
    pill = f'<div class="hero-pill"><span class="pill">{status}</span></div>' \
        if status else ''
    img = credit = ''
    if photo:
        filt = f";filter:{photo['filter']}" if photo.get('filter') else ''
        img = (f'<div class="hero-img" style="background-image:url('
               f"'app/static/banners/{photo['file']}');background-position:"
               f"{photo['position']}{filt}\"></div><div class=\"hero-fade\"></div>")
        lic = (f'<a href="{photo["license_url"]}" target="_blank">'
               f'{photo["license"]}</a>' if photo['license_url']
               else photo['license'])
        credit = (f'<div class="credit"><a href="{photo["source"]}" '
                  f'target="_blank">{html.escape(photo["what"])}</a> · '
                  f'{html.escape(photo["author"])} · {lic}</div>')
    st.markdown(
        f'<div class="hero{" has-img" if photo else ""}">{img}'
        f'<div class="kicker">{kicker}</div>'
        f'<h1>{title}</h1><div class="rule"></div>'
        f'<div class="tag">{tagline}</div>{pill}{credit}</div>',
        unsafe_allow_html=True,
    )


def section_heading(anchor: str, num: str, text: str, note: str = ''):
    note_html = f'<span class="note">{note}</span>' if note else ''
    st.markdown(
        f'<div id="{anchor}" class="sec-h"><span class="num">{num}</span>'
        f'<span class="ttl">{text}</span>{note_html}</div>',
        unsafe_allow_html=True)


def divider():
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)


# Highlights the Contents link of the section on screen. Streamlit gives no
# scroll events, so a zero-height component (same origin) watches the page's
# scroll container from inside its iframe. Installed once per page load; the
# links are looked up on every scroll because Streamlit re-renders them.
SCROLLSPY = """
<script>
const doc = window.parent.document, win = window.parent;
if (!win.__scrollspy) {
  win.__scrollspy = true;
  const update = () => {
    const heads = [...doc.querySelectorAll('.sec-h[id]')];
    if (!heads.length) return;
    let current = heads[0].id;
    for (const h of heads) {
      if (h.getBoundingClientRect().top <= win.innerHeight * 0.35) current = h.id;
    }
    const main = doc.querySelector('section.stMain, main.stMain, [data-testid="stMain"]');
    if (main && main.scrollTop + main.clientHeight >= main.scrollHeight - 4) {
      current = heads[heads.length - 1].id;      // at the very bottom
    }
    doc.querySelectorAll('section[data-testid="stSidebar"] .toc a[href^="#"]').forEach(a =>
      a.classList.toggle('active', a.getAttribute('href') === '#' + current));
  };
  doc.addEventListener('scroll', update, {capture: true, passive: true});
  win.addEventListener('resize', update);
  setInterval(update, 1000);                     // catches re-renders
  update();
}

// Sidebar on narrow windows. Below MIN_MAIN px of main column (a phone, or a
// narrowed window) the sidebar folds away and comes back when the window is
// wide again; a 'Contents' button (bottom left) opens it on demand. On narrow
// windows it then lies over the page, and closes after a section is picked.
if (!win.__sidebarFit) {
  win.__sidebarFit = true;
  const MIN_MAIN = 820, SIDEBAR = 300;
  const bar = () => doc.querySelector('section[data-testid="stSidebar"]');
  const openBtn = () => doc.querySelector('[data-testid="stExpandSidebarButton"]');
  const closeBtn = () => doc.querySelector('[data-testid="stSidebarCollapseButton"] button');
  const isOpen = () => {
    const s = bar();
    if (!s) return false;
    const r = s.getBoundingClientRect();
    return r.width > 50 && r.right > 50;
  };
  const narrow = () => win.innerWidth - SIDEBAR < MIN_MAIN;

  const btn = doc.createElement('button');
  btn.type = 'button';
  btn.className = 'sb-open';
  btn.setAttribute('aria-label', 'Open the contents');
  btn.innerHTML = '<span class="ico">&#9776;</span><span class="lab">Contents</span>';
  btn.addEventListener('click', () => { const b = openBtn(); if (b) b.click(); });
  doc.body.appendChild(btn);

  let wasNarrow = null;
  const fit = () => {
    const n = narrow();
    if (n !== wasNarrow) {
      if (n && isOpen()) { const b = closeBtn(); if (b) b.click(); }
      else if (!n && wasNarrow && !isOpen()) { const b = openBtn(); if (b) b.click(); }
      wasNarrow = n;
    }
    doc.body.classList.toggle('sb-narrow', n);
    // on phones Streamlit moves the page menus into the sidebar
    const menus = !!doc.querySelector('section[data-testid="stSidebar"] [data-testid="stSidebarNav"]');
    btn.querySelector('.lab').textContent = menus ? 'Menu' : 'Contents';
    btn.classList.toggle('show', !!bar() && !isOpen());
  };
  // picking a section on a narrow window closes the overlay
  doc.addEventListener('click', e => {
    if (narrow() && e.target.closest && e.target.closest('section[data-testid="stSidebar"] .toc a'))
      setTimeout(() => { const b = closeBtn(); if (b) b.click(); }, 60);
  }, true);
  win.addEventListener('resize', fit);
  setInterval(fit, 400);                         // catches re-renders and page changes
  setTimeout(fit, 300);
}
</script>
"""


def scrollspy():
    """Contents highlighting and the narrow-window sidebar, both in one
    zero-height component."""
    components.html(SCROLLSPY, height=0)
