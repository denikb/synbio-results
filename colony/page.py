"""
colony/page.py - the Colony Counter page (Code > Colony Counter).

  1 Count in the browser   upload plate photos; the server counts them with
                           colony/pipeline.py (the Python twin of the Android
                           app's pipeline), then colony/viewer.html shows the
                           result in the visitor's browser for corrections
                           and exports.
  2 Android app            APK download and the install guide
                           (downloads/, see COLONY_APP in content.py).
  3 Browser or app?        what each version can do.
  4 How it works           the counting steps in short.

To update the browser version, copy tools/prototype/colony_pipeline.py from
the app repository to colony/pipeline.py. To publish a new Android version,
put the APK into downloads/ and update COLONY_APP in content.py.
"""

import base64
import hashlib
import io
import json
from dataclasses import fields
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageOps

import wiki
from colony import pipeline as cp
from content import COLONY_APP

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MAX_SIDE = 4096     # photos are scaled down to this, as in the app
VIEW_SIDE = 2048    # resolution of the photo sent to the browser viewer
MAX_PHOTOS = 12

POLARITY = {'Detect automatically': 'auto',
            'Lighter than the agar': 'bright',
            'Darker than the agar': 'dark'}

SECTIONS = ['Count in the browser', 'Android app', 'Browser or app?',
            'How it works']


# --------------------------------------------------------------------------
# counting (server side)
# --------------------------------------------------------------------------
@st.cache_data(max_entries=24, show_spinner=False)
def load_photo(data: bytes) -> np.ndarray:
    """RGB array, turned upright from the EXIF orientation, at most MAX_SIDE."""
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert('RGB')
    s = MAX_SIDE / max(img.size)
    if s < 1:
        img = img.resize((round(img.width * s), round(img.height * s)),
                         Image.Resampling.LANCZOS)
    return np.asarray(img)


@st.cache_data(max_entries=24, show_spinner=False)
def count(data: bytes, settings: tuple) -> list[dict]:
    """Plates and colonies of one photo, coordinates in load_photo() pixels."""
    rgb = load_photo(data)
    cfg = cp.Config(**dict(settings))
    results = cp.count_colonies(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), cfg)
    return [{
        'cx': round(float(r.plate.cx), 1), 'cy': round(float(r.plate.cy), 1),
        'r': round(float(r.plate.r), 1), 'confident': bool(r.plate.confident),
        'colonies': [{'x': round(float(c.x), 1), 'y': round(float(c.y), 1),
                      'radius': round(float(c.radius), 2), 'count': int(c.count),
                      'included': bool(c.included)} for c in r.colonies],
    } for r in results]


@st.cache_data(max_entries=24, show_spinner=False)
def view_image(data: bytes) -> str:
    """The photo as a JPEG data URI for the viewer, at most VIEW_SIDE."""
    img = Image.fromarray(load_photo(data))
    s = VIEW_SIDE / max(img.size)
    if s < 1:
        img = img.resize((round(img.width * s), round(img.height * s)),
                         Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, 'JPEG', quality=85)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def viewer(photos: list[dict], settings: dict) -> None:
    data = {
        'photos': photos,
        'colour': 'Red',
        'plate_mm': 90,
        'detector': f'classical (browser, v{COLONY_APP["version"]})',
        'analyzed_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'settings': settings,
    }
    payload = json.dumps(data).replace('</', '<\\/')
    page = (HERE / 'viewer.html').read_text(encoding='utf-8')
    page = page.replace('__DATA__', payload)
    components.html(page, height=1080, scrolling=True)


def settings_form() -> dict:
    """The settings the app offers, with the app's defaults."""
    default = cp.Config()
    with st.expander('Settings'):
        c1, c2 = st.columns(2)
        with c1:
            pol = st.radio('Colonies are', list(POLARITY), horizontal=False,
                           key='cc-polarity')
            ignore = st.toggle('Ignore marker writing and reflections',
                               value=True, key='cc-ignore',
                               help='Only the ink and glare pixels themselves are '
                                    'left out, so colonies between letters still count.')
        with c2:
            thr = st.slider('Detection threshold', 0.5, 2.0,
                            default.threshold_scale, 0.05, key='cc-threshold',
                            help='Lower finds fainter colonies (and more false '
                                 'ones); higher is stricter.')
            small = st.slider('Leave out colonies smaller than … % of the '
                              'typical diameter', 0, 80,
                              round(100 * default.min_relative_size), 5,
                              key='cc-small',
                              help='They stay visible as unselected (dashed grey); '
                                   'tap one to count it. Set to 0 to count '
                                   'petite colonies.')
    return {'polarity': POLARITY[pol], 'threshold_scale': float(thr),
            'min_relative_size': small / 100, 'remove_writing': ignore,
            'remove_glare': ignore}


def counter_section():
    st.markdown(
        'Upload photos of one or more agar plates. Every plate in a photo is '
        'found and counted; counted colonies are circled. Tap a wrong circle '
        'to unselect it, switch to **Add** to tap in a missed colony, then '
        'download the counts.')
    files = st.file_uploader(
        'Plate photos', type=['jpg', 'jpeg', 'png', 'webp', 'bmp', 'tif', 'tiff'],
        accept_multiple_files=True, key='cc-files',
        help='On a phone or tablet you can take the photo directly from here.')
    use_example = False
    if not files:
        use_example = st.toggle('Try it with an example photo', key='cc-example')
    settings = settings_form()
    st.caption('Photos are counted on the server that runs this site and are '
               'not stored. For the best result, photograph the plates from '
               'straight above on a dark background, without flash.')

    sources = [(f.name, f.getvalue()) for f in (files or [])][:MAX_PHOTOS]
    if files and len(files) > MAX_PHOTOS:
        st.warning(f'Only the first {MAX_PHOTOS} photos are counted.')
    if use_example:
        example = ROOT / COLONY_APP['example']
        sources = [(example.name, example.read_bytes())]
    if not sources:
        return

    key = tuple(sorted(settings.items()))
    sig = hashlib.sha1(repr(key).encode()).hexdigest()[:8]
    photos = []
    bar = st.progress(0.0) if len(sources) > 1 else None
    for i, (name, data) in enumerate(sources):
        with st.spinner(f'Counting {name} …'):
            try:
                rgb = load_photo(data)
                plates = count(data, key)
            except Exception as e:  # unreadable file, odd format
                st.error(f'Could not read {name}: {e}')
                continue
        if bar:
            bar.progress((i + 1) / len(sources))
        h, w = rgb.shape[:2]
        photos.append({
            'key': hashlib.sha1(data).hexdigest()[:16] + '-' + sig,
            'name': name, 'width': w, 'height': h,
            'view_scale': min(1, VIEW_SIDE / max(w, h)),
            'src': view_image(data), 'plates': plates,
        })
    if bar:
        bar.empty()
    if photos:
        viewer(photos, settings)


# --------------------------------------------------------------------------
# Android app
# --------------------------------------------------------------------------
def apk_button(label: str, key: str, primary: bool = False) -> None:
    """Download button for the Android app. The 70 MB file is only read when
    someone clicks it."""
    apk = ROOT / COLONY_APP['apk']
    if not apk.exists():
        st.button('APK not available', disabled=True, width='stretch', key=key)
        return
    st.download_button(label, data=lambda: apk.read_bytes(), file_name=apk.name,
                       mime='application/vnd.android.package-archive',
                       type='primary' if primary else 'secondary',
                       on_click='ignore', width='stretch', key=key)


def embed():
    """The counter alone, for the Software page's 'Embed in this page'."""
    counter_section()


def android_section():
    app = COLONY_APP
    apk = ROOT / app['apk']
    guide = ROOT / app['guide']
    size = apk.stat().st_size / 1e6 if apk.exists() else 0
    st.markdown(
        f'The full app for phones and tablets with **Android {app["android"]} or '
        f'newer**. It counts on the device without an internet connection, '
        f'reads the plate name from the writing on the dish, and lets you move, '
        f'resize and add plates by hand.')
    c1, c2, _ = st.columns([1.3, 1, 1.2])
    with c1:
        apk_button(f'Download for Android (APK, {size:.0f} MB)', key='cc-apk',
                   primary=True)
    with c2:
        st.download_button('Install guide (text)', data=guide.read_bytes(),
                           file_name=guide.name, mime='text/plain',
                           on_click='ignore', width='stretch', key='cc-guide')
    st.caption(f'Version {app["version"]} · {app["released"]} · needs a 64-bit '
               f'ARM device (nearly all phones and tablets since 2017)')
    st.markdown(
        'The app is not in the Play Store, so Android asks for permission '
        'before installing it. In short:')
    st.markdown(
        '1. Open this page **on the phone or tablet** and tap *Download for Android*. '
        'If Chrome warns about the file, tap *Download anyway*.\n'
        '2. Open the downloaded file (notification, or *Files › Downloads*).\n'
        '3. When Android asks, tap *Settings* and switch on **Allow from this '
        'source**, then go back and tap **Install**.\n'
        '4. If Play Protect warns about an unknown app, tap *More details › '
        'Install anyway*.')
    with st.expander('Full install guide: updating, uninstalling, first steps'):
        st.code(guide.read_text(encoding='utf-8'), language=None, wrap_lines=True)


def comparison_section():
    st.markdown('''
| | Browser (this page) | Android app |
|---|---|---|
| Counting pipeline | same steps and settings (Python twin) | original (Kotlin + OpenCV) |
| Several plates per photo | yes | yes |
| Unselect / add colonies | yes | yes |
| Plate name | typed in | read from the plate, correctable |
| Move, resize or add plates | no | yes |
| CSV, JSON, annotated image | yes | yes, also share sheet |
| Where photos are processed | on the server of this site | on the device, offline |
| Install | none | APK, see above |
''')
    st.caption('Counts can differ by a few colonies between the two versions, '
               'because image decoding and scaling differ slightly.')


def how_section():
    st.markdown('''
1. **Plates.** A circle search finds every dish in the photo; each plate is
   cropped and scaled to the same size, and the rim is left out.
2. **Writing and reflections.** Marker ink and glare pixels are masked, only
   those pixels, so colonies between letters still count.
3. **Colonies.** Colonies are found by their contrast to the local agar
   background, so shadows and uneven light do not matter.
4. **Touching colonies.** Touching and overlapping colonies are split; groups
   that cannot be split are counted by their area (shown with a number).
5. **Clean-up.** Faint rim artefacts, printed lot numbers and specks much
   smaller than the plate's typical colony are left out (the specks stay
   visible as unselected circles).
''')


# --------------------------------------------------------------------------
# page
# --------------------------------------------------------------------------
def render(kicker: str, foot: str, banner: dict | None, sidebar_extra=None):
    wiki.contents(SECTIONS)
    if sidebar_extra:
        sidebar_extra()
    wiki.page_top(kicker, 'Colony Counter',
                  'Count yeast colonies on agar plates from a photo',
                  ('Code', 'Colony Counter'), status=f'v{COLONY_APP["version"]}',
                  photo=banner)
    for i, (title, body) in enumerate(zip(SECTIONS, (
            counter_section, android_section, comparison_section,
            how_section)), 1):
        wiki.heading(i, title, ('no install needed', 'download', '', '')[i - 1])
        body()
    wiki.back_to_top()
    wiki.footer(foot)


# The pipeline's Config fields that the settings form sets (checked at import,
# so a renamed field in a newly copied pipeline.py fails loudly).
_FIELDS = {f.name for f in fields(cp.Config)}
assert {'polarity', 'threshold_scale', 'min_relative_size', 'remove_writing',
        'remove_glare'} <= _FIELDS
