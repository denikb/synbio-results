"""
Group results site - data analysis, pipelines and vibe-coding apps.

    python -m streamlit run app.py

One page per topic, reached from the dropdown menus in the top bar: Project
(home), Design (content.DESIGN), Results (one page per entry in
content.SECTIONS) and Code (pipelines, software). The design page and the
results pages are built the same way, from their folder under assets/.
Every page lists its sections in the sidebar.
Edit content.py for text and links; drop result files into
assets/<section>/.
"""

import streamlit as st

import style
import wiki
from colony import page as colony_page
from content import APPS, BANNERS, DESIGN, INTRO, PIPELINES, SECTIONS, SITE

st.set_page_config(page_title=f"{SITE['group']} · Results", page_icon=None,
                   layout='wide')
style.inject()

KICKER = f"{SITE['group']} — {SITE['term']}"
FOOT = f"{SITE['group']} · {SITE['course']} · Built with Streamlit"


def sentence(text: str) -> str:
    return text[:1].upper() + text[1:]


def sidebar_course():
    with st.sidebar:
        st.divider()
        st.caption(f"{SITE['course']}\n\n{SITE['term']}")


# --------------------------------------------------------------------------
# pages
# --------------------------------------------------------------------------
def home():
    sections = wiki.split_sections(INTRO)
    titles = [t for t, _ in sections] + ['Design', 'Results', 'Code and apps']
    wiki.contents(titles)
    sidebar_course()
    wiki.page_top(KICKER, 'Project', SITE['tagline'], (),
                  photo=BANNERS.get('home'))

    for i, (head, body) in enumerate(sections, 1):
        wiki.heading(i, head, 'the course and the team' if i == 1 else '')
        st.markdown(body)

    n = len(sections)
    wiki.heading(n + 1, 'Design', 'what we built')
    with st.container(border=True):
        st.markdown(f'<span class="pill">{DESIGN["status"]}</span>'
                    f'<div class="card-ttl">{DESIGN["title"]}</div>',
                    unsafe_allow_html=True)
        st.caption(sentence(DESIGN['short']))
        st.page_link(DESIGN_PAGE, label='Open page →')

    wiki.heading(n + 2, 'Results', 'one page each')
    cols = st.columns(len(SECTIONS))
    for col, sec in zip(cols, SECTIONS):
        with col, st.container(border=True):
            st.markdown(f'<span class="pill">{sec["status"]}</span>'
                        f'<div class="card-ttl">{sec["title"]}</div>',
                        unsafe_allow_html=True)
            st.caption(sentence(sec['short']))
            st.page_link(RESULT_PAGES[sec['key']], label='Open page →')

    wiki.heading(n + 3, 'Code and apps', 'source code')
    c1, c2 = st.columns(2)
    for col, page, name, what in (
            (c1, PIPELINES_PAGE, 'Analysis pipelines',
             'The code behind the figures: microscopy, flow cytometry and '
             'growth-curve analysis.'),
            (c2, SOFTWARE_PAGE, 'Software',
             'Apps from the vibe-coding challenges, including the '
             'Colony Counter for the browser and Android.')):
        with col, st.container(border=True):
            st.markdown(f'<div class="card-ttl">{name}</div>',
                        unsafe_allow_html=True)
            st.caption(what)
            st.page_link(page, label='Open page →')

    wiki.back_to_top()
    wiki.footer(FOOT)


def results(sec: dict, group: str = 'Results'):
    """A page built from assets/<key>/: used for the results pages and for
    the design page, which works the same way."""
    def page():
        wiki.results_page(dict(sec, short=sentence(sec['short'])), KICKER,
                          (group, sec['title']), FOOT,
                          BANNERS.get(sec['key']))
        sidebar_course()            # under the Contents list
    return page


def pipelines():
    wiki.contents([sentence(p['name']) for p in PIPELINES])
    sidebar_course()
    wiki.page_top(KICKER, 'Analysis pipelines', 'The code behind the figures',
                  ('Code', 'Analysis pipelines'), photo=BANNERS.get('pipelines'))
    for i, p in enumerate(PIPELINES, 1):
        wiki.heading(i, sentence(p['name']), 'source code')
        st.markdown(sentence(p['what']))
        if p['url']:
            st.link_button('Repository ↗', p['url'])
        else:
            st.markdown('<span class="pill soon">link pending</span>',
                        unsafe_allow_html=True)
    wiki.back_to_top()
    wiki.footer(FOOT)


def software():
    wiki.contents([a['name'] for a in APPS])
    sidebar_course()
    wiki.page_top(KICKER, 'Software', 'Apps from the vibe-coding challenges',
                  ('Code', 'Software'), photo=BANNERS.get('software'))
    for i, a in enumerate(APPS, 1):
        wiki.heading(i, a['name'], a['challenge'])
        st.write(a['what'])
        b1, b2, _ = st.columns([1, 1, 2])
        with b1:
            if a.get('page'):
                if st.button('Open app →', type='primary', width='stretch',
                             key=f"app-{a['name']}"):
                    st.switch_page(APP_PAGES[a['page']])
            elif a['app']:
                st.link_button('Open app ↗', a['app'], type='primary',
                               width='stretch')
            else:
                st.button('Not deployed', disabled=True,
                          key=f"app-{a['name']}", width='stretch')
        with b2:
            if a['repo']:
                st.link_button('Source ↗', a['repo'], width='stretch')
            elif a.get('page') == 'colony-counter':
                colony_page.apk_button('Android app (APK)', key='sw-apk')
        embeddable = a['app'] or a.get('page')
        if embeddable and st.toggle('Embed in this page', key=f"embed-{a['name']}"):
            if a.get('page'):
                # runs inside this site: shown directly instead of an iframe
                st.caption(f"{a['name']} (embedded from the "
                           f"{APP_PAGES[a['page']].title} page)")
                with st.container(border=True):
                    APP_EMBEDS[a['page']]()
            else:
                st.caption(f"{a['name']} (embedded from {a['app']})")
                st.components.v1.iframe(f"{a['app']}/?embed=true",
                                        height=800, scrolling=True)
    wiki.back_to_top()
    wiki.footer(FOOT)


def colony_counter():
    colony_page.render(KICKER, FOOT, BANNERS.get('colony-counter'),
                       sidebar_course)


# --------------------------------------------------------------------------
# navigation: dropdown menus in the top bar
# --------------------------------------------------------------------------
HOME_PAGE = st.Page(home, title='Home', url_path='home', default=True)
DESIGN_PAGE = st.Page(results(DESIGN, 'Design'), title=DESIGN['title'],
                      url_path=DESIGN['key'])
RESULT_PAGES = {sec['key']: st.Page(results(sec), title=sec['title'],
                                    url_path=sec['key'])
                for sec in SECTIONS}
PIPELINES_PAGE = st.Page(pipelines, title='Analysis pipelines',
                         url_path='pipelines')
SOFTWARE_PAGE = st.Page(software, title='Software', url_path='software')
# apps that run as pages of this site (APPS entries with a 'page')
APP_PAGES = {'colony-counter': st.Page(colony_counter, title='Colony Counter',
                                       url_path='colony-counter')}
APP_EMBEDS = {'colony-counter': colony_page.embed}

nav = st.navigation({
    'Project': [HOME_PAGE],
    'Design': [DESIGN_PAGE],
    'Results': list(RESULT_PAGES.values()),
    'Code': [PIPELINES_PAGE, SOFTWARE_PAGE, *APP_PAGES.values()],
}, position='top')
nav.run()
style.scrollspy()
