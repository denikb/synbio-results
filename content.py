"""
content.py - everything you will want to edit lives here.

Every entry in SECTIONS is a page of its own under 'Results'. Adding
results does NOT need code changes: drop files into the page's folder under
assets/ and they appear on that page automatically.

  images  (.png .jpg .jpeg .gif .svg)  -> shown as figures
  tables  (.csv .tsv, .xlsx if openpyxl is installed) -> shown as tables
  notes.md                             -> the page's text; each '## Heading'
                                          is a section with its own header
                                          and Contents entry
  <file>.txt next to an image/table    -> used as that figure's caption

Files are numbered in name order (Figure 1, 2, ... per page), so prefix them
01_, 02_, ... A figure or table appears under the first section of notes.md
that cites it ('Figure 3', 'Figures 3–4', 'Tables 1 and 2').
"""

SITE = {
    'group': 'Group 3',
    'course': 'Synthetic Biology in the Age of AI: From DNA to Data',
    'term': 'Winter term 2026/27',
    'tagline': 'Data analysis, pipelines and software from the design-build-test-learn cycle',
}

# Text of the home page (Markdown); each '## Heading' is a section.
INTRO = '''
## The course

*Synthetic Biology in the Age of AI: From DNA to Data* is a practical course
at the Center for Molecular Biology (ZMBH) in Heidelberg, taught by Konrad
Herbst and Michael Knop. Over three one-week blocks, six teams of two run
Design–Build–Test–Learn cycles in yeast: we design synthetic DNA constructs,
build the strains, measure them by fluorescence microscopy, flow cytometry
and growth curves, and analyse the data with software written through
AI-assisted "vibe coding".

## The team

We are **Yaro Fokken** and **Büsra Deniz Kücükbayrak**, a team of two MCB
master's students. This page collects our results, the analysis pipelines
behind them and the apps we built along the way.
'''

# The design page, shown before the results. Same rules as a results page:
# its folder is assets/design/.
DESIGN = {
    'key': 'design',
    'title': 'Construct design',
    'short': 'promoter, terminator, reporter and NLS, and the construct they build',
    'status': 'design rationale',
    'intro': (
        'The two synthetic promoters, the synthetic terminator, the two '
        'nuclear fluorescent reporters and the tag that puts them in the '
        'nucleus — part by part, with the reasoning behind each choice '
        'and how much of each one is yeast genome.'
    ),
}

# The results pages. Add a dict to add a page; its folder is created for you
# if it does not exist yet. 'short' is the page's subtitle, 'intro' its text
# until a notes.md exists.
SECTIONS = [
    {
        'key': 'microscopy',
        'title': 'Fluorescence microscopy',
        'short': 'cell segmentation, total vs nuclear fluorescence, comparison between groups',
        'status': 'full run analysed',
        'intro': (
            'Quantitative fluorescence microscopy of the p1f2 reporter strains. '
            'Cells are segmented, and total cellular and nuclear fluorescence '
            'are measured separately to estimate nuclear-localisation '
            'efficiency of each construct.'
        ),
    },
    {
        'key': 'facs',
        'title': 'Flow cytometry (FACS)',
        'short': 'promoter activity relative to TEF1, expression noise',
        'status': 'full run analysed',
        'intro': (
            'Single-cell fluorescence of each construct by flow cytometry: '
            'mean expression and cell-to-cell noise, green vs red reporter '
            'with the same synthetic promoter and terminator.'
        ),
    },
    {
        'key': 'growth',
        'title': 'Growth curves',
        'short': 'OD600 time courses, doubling times, fitness cost of expression',
        'status': 'full run analysed',
        'intro': (
            'OD600 time courses in SC medium to estimate the fitness cost of '
            'high reporter expression.'
        ),
    },
]

# Banner photo of each page: a file in static/banners/, which part of it to
# show (CSS background-position), optionally a CSS filter instead of the
# default darkening, and its credit. All from Wikimedia Commons;
# CC BY / CC BY-SA require the credit, keep it when you swap a photo.
BANNERS = {
    'home': {
        'file': 'home.jpg', 'position': 'center 40%',
        'what': 'Saccharomyces cerevisiae, scanning electron micrograph',
        'author': 'Mogana Das Murtey & Patchamuthu Ramasamy',
        'source': 'https://commons.wikimedia.org/wiki/File:Saccharomyces_cerevisiae_SEM.jpg',
        'license': 'CC BY 3.0',
        'license_url': 'https://creativecommons.org/licenses/by/3.0',
    },
    'microscopy': {
        'file': 'microscopy.jpg', 'position': 'center 85%',
        # a dark photo: keep its blue excitation light, darken less
        'filter': 'saturate(1.1) brightness(.85)',
        'what': 'Fluorescence microscope',
        'author': 'Olivier Dugornay (Ifremer)',
        'source': 'https://commons.wikimedia.org/wiki/File:Microscope_%C3%A0_fluorescence_(Ifremer_00642-75447_-_30190).jpg',
        'license': 'CC BY 4.0',
        'license_url': 'https://creativecommons.org/licenses/by/4.0',
    },
    'facs': {
        'file': 'facs.jpg', 'position': 'center 45%',
        'what': 'Flow cytometer',
        'author': 'Biol',
        'source': 'https://commons.wikimedia.org/wiki/File:FACS-toestel.JPG',
        'license': 'public domain',
        'license_url': '',
    },
    'growth': {
        'file': 'growth.jpg', 'position': 'center 60%',
        'what': 'Microplate reader',
        'author': 'Pdcook',
        'source': 'https://commons.wikimedia.org/wiki/File:Microplate_reader.jpg',
        'license': 'CC BY-SA 3.0',
        'license_url': 'https://creativecommons.org/licenses/by-sa/3.0',
    },
    'pipelines': {
        'file': 'pipelines.jpg', 'position': 'center',
        'what': 'Code on a screen',
        'author': 'Sai Kiran Anagani',
        'source': 'https://commons.wikimedia.org/wiki/File:CSS_code_on_a_screen_(Unsplash).jpg',
        'license': 'CC0',
        'license_url': 'https://creativecommons.org/publicdomain/zero/1.0/',
    },
    'software': {
        'file': 'software.jpg', 'position': 'center 40%',
        'what': 'Laptop',
        'author': 'Tirza van Dijk',
        'source': 'https://commons.wikimedia.org/wiki/File:Laptop_coding_programs_(Unsplash).jpg',
        'license': 'CC0',
        'license_url': 'https://creativecommons.org/publicdomain/zero/1.0/',
    },
}
# the Colony Counter page reuses the Software photo
BANNERS['colony-counter'] = dict(BANNERS['software'], position='center 70%')

# GitHub repositories of finished data-analysis pipelines.
# url=None shows the card with a "link coming soon" note.
PIPELINES = [
    {
        'name': 'yeast ND2 microscopy pipeline',
        'what': 'ND2 reading, background correction, Cellpose segmentation, '
                'per-cell and nuclear fluorescence, QC previews.',
        'url': 'https://github.com/denikb/yeast-nd2-pipeline',
    },
    {
        'name': 'FACS analysis',
        'what': 'FCS reading, gating, background-corrected median '
                'fluorescence, promoter activity relative to TEF1, noise.',
        'url': None,
    },
    {
        'name': 'growth curve fitting',
        'what': 'OD600 blank correction, exponential-phase detection, '
                'growth rate and doubling time.',
        'url': None,
    },
]

# Vibe-coding apps. 'app' is the live (deployed) URL, 'repo' its GitHub.
APPS = [
    {
        'name': 'Codon Optimiser',
        'challenge': 'Challenge 1',
        'what': 'Protein in, expression-optimised DNA out, with a QC report. '
                'Four hosts, restriction-site avoidance, GC window, Kozak check.',
        'app': 'https://codon-optimiser-bydny.streamlit.app',
        'repo': 'https://github.com/denikb/codon-optimiser',
    },
    {
        'name': 'Colony Counter',
        'challenge': 'Challenge 2',
        'what': 'Counts yeast colonies on plate photos automatically, several '
                'plates per photo; wrong detections are corrected with a tap. '
                'Runs in the browser, or as an Android app to download.',
        'app': None,
        'page': 'colony-counter',   # a page of this site (Code > Colony Counter)
        'repo': None,               # the app repository is private
    },
]

# The Colony Counter page: Android download and the example photo of the
# browser version. For a new app version, put the APK into downloads/ and
# update version, released and apk.
COLONY_APP = {
    'version': '0.7.1',
    'released': 'October 2026',
    'android': '10',
    'apk': 'downloads/colony-counter-0.7.1.apk',
    'guide': 'downloads/Colony-Counter-install-Android.txt',
    'example': 'colony/example_plate.jpg',
}
