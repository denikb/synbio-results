# Copied unchanged from the Colony Counter app repository (v0.7.1),
# tools/prototype/colony_pipeline.py: the Python twin of the Android pipeline.
# To update the browser version, copy that file here again.
"""
Desktop reference implementation of the colony-counting pipeline.

It mirrors the Kotlin modules step by step, so you can tune parameters on your
own photos with a fast edit/run loop and then copy the values into
core/common/.../PipelineConfig.kt:

    detect_plates                 -> :core:plate             HoughPlateDetector
    crop_plate                    -> :core:plate             CircularPlateSegmenter
    artifact_masks, rejoin_...    -> :core:colony-detection  ArtifactMasker
    foreground_signal, binarize   -> :core:colony-detection  ForegroundExtractor, Binarizer
    find_seeds                    -> :core:colony-separation SeedFinder
    binarize (+ _faint_round_blobs, _remove_line_structures)
                                  -> :core:colony-detection  Binarizer, RingReflectionFilter
    split_and_measure             -> :core:colony-separation ColonySplitter (+ RegionFilter)
    estimate_cluster_counts       -> :core:colony-separation ClusterEstimator

Usage:
    python colony_pipeline.py photo.jpg --out annotated.png [--json result.json] [--polarity bright]

Requires: opencv-python, numpy
"""
from __future__ import annotations

import argparse
import math
from dataclasses import dataclass, field

import cv2
import numpy as np


# --------------------------------------------------------------------------
# Configuration (keep in sync with PipelineConfig.kt)
# --------------------------------------------------------------------------
@dataclass
class Config:
    plate_detect_max_side: int = 800          # px, image is downscaled for plate search
    plate_working_diameter: int = 1500        # px, plate crop is rescaled to this diameter
    min_plate_radius: float = 0.12            # fraction of the shorter image side
    min_plate_size_ratio: float = 0.6         # plates smaller than this * largest are rejected
    max_plates: int = 12
    rim_margin: float = 0.06                  # fraction of radius excluded at the plate wall
    adaptive_rim: bool = True                 # find the agar edge per direction instead of a fixed margin
    rim_margin_min: float = 0.02              # adaptive rim: exclude at least ...
    rim_margin_max: float = 0.15              # ... and at most this fraction of the radius
    rim_k: float = 4.0                        # adaptive rim: departure from agar > rim_k x noise ...
    rim_rel_step: float = 0.12                # ... and > this fraction of the agar brightness
    polarity: str = "auto"                    # "auto" | "bright" | "dark"
    background_kernel: float = 0.06           # fraction of plate diameter (> largest colony)
    threshold_scale: float = 1.0              # >1 = stricter, <1 = more sensitive
    noise_k: float = 4.0                      # threshold = agar level + noise_k x agar noise
    signal_smoothing: float = 1.5             # px; suppresses fine agar texture before thresholding
    weak_noise_k: float = 2.5                 # second, lower threshold for faint but ROUND colonies
    weak_min_thickness: float = 0.6           # how round a faint blob must be (1 = disc)
    arc_min_radius: float = 0.6               # wall-reflection rings are searched outside this radius (x R) ...
    arc_min_length: float = 0.25              # ... at least this long (angle x R) ...
    arc_max_width: float = 0.04               # ... and at most this wide (x plate radius)
    min_contrast: float = 0.20                # threshold is at least this relative contrast
    min_colony_diameter: float = 4.0          # px in working resolution
    separation_factor: float = 0.6            # peaks closer than f * r are always merged
    saddle_depth: float = 0.15                # min DT dip (fraction of r) to split touching peaks
    residual_seeds: bool = True               # "disc peeling" for small colonies on big ones
    disc_tolerance: float = 1.35              # seed disc radius factor used for peeling
    peel_min_ratio: float = 0.15              # a peeled colony must be >= this x its big neighbour's radius
    estimate_clusters: bool = True
    cluster_solidity: float = 0.85
    max_aspect_ratio: float = 4.0             # reject scratches / hairs
    # artifacts: writing and reflections (keep in sync with PipelineConfig.kt)
    remove_writing: bool = True
    ink_darkness: float = 0.6                 # black ink = darker than this x local (median) agar brightness
    ink_colour_distance: float = 20.0         # coloured ink = this far from the agar colour (Lab a*b*)
    ink_dot_gap: float = 0.003                # bridge gaps up to ~2x this (x diameter) between printed dots
    # artifact filter (faint or small-at-the-rim detections are not colonies)
    min_relative_contrast: float = 0.30       # peak contrast < this x typical colony contrast -> artifact
    rim_zone: float = 0.85                    # outer zone (fraction of plate radius) ...
    rim_min_size: float = 0.5                 # ... where detections < this x typical size are artifacts
    print_density: float = 8.0                # local density > this x plate average (and >= 6 similar neighbours) = printed text; 0 = off
    max_stroke_width: float = 0.012           # fraction of plate diameter; thicker dark blobs are colonies
    remove_glare: bool = True
    glare_level: int = 245                    # all RGB channels >= this = clipped specular reflection
    max_glare_dot: float = 0.01               # glare spots up to this radius (fraction of diameter) may be colony highlights
    min_component_thickness: float = 0.3      # inscribed radius / equivalent radius; lower = line / arc
    max_glare_fraction: float = 0.35          # regions with more clipped-white pixels are reflections
    min_relative_size: float = 0.4            # unselect colonies < this x the plate's typical diameter (0 = off)
    size_weighting: str = "area"              # typical diameter = "area"-weighted or plain "count" median
    edge_min_thickness: float = 0.5           # blobs touching the plate edge thinner than this are wall reflections


@dataclass
class Plate:
    cx: float
    cy: float
    r: float
    confident: bool


@dataclass
class Colony:
    x: float               # centre in ORIGINAL image coordinates
    y: float
    radius: float          # equivalent radius in ORIGINAL image px
    area: float            # working-resolution px
    count: int = 1         # >1 if this region is an unsplittable cluster
    included: bool = True  # False = not counted (e.g. much smaller than typical)


@dataclass
class Result:
    plate: Plate
    colonies: list[Colony] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(c.count for c in self.colonies if c.included)


# --------------------------------------------------------------------------
# 1. Plate detection
# --------------------------------------------------------------------------
def detect_plates(bgr: np.ndarray, cfg: Config) -> list[Plate]:
    """All plates in the photo, in reading order (rows top->bottom, left->right)."""
    h, w = bgr.shape[:2]
    s = min(1.0, cfg.plate_detect_max_side / max(h, w))
    small = cv2.resize(bgr, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    gray = cv2.medianBlur(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), 5)
    sh, sw = gray.shape
    min_r, max_r = int(cfg.min_plate_radius * min(sh, sw)), int(0.52 * max(sh, sw))

    candidates = []
    for method, p1, p2 in ((cv2.HOUGH_GRADIENT_ALT, 300, 0.8), (cv2.HOUGH_GRADIENT, 100, 40)):
        circles = cv2.HoughCircles(gray, method, dp=1.5, minDist=min_r / 2,
                                   param1=p1, param2=p2, minRadius=min_r, maxRadius=max_r)
        if circles is not None:
            candidates = [tuple(map(float, c)) for c in circles[0]]
            break

    if not candidates:
        return [Plate(w / 2, h / 2, 0.45 * min(w, h), confident=False)]

    # Candidates come strongest first. Each plate shows several concentric rims
    # (lid, wall, agar edge): concentric circles join a group, a circle that
    # overlaps an existing group without being concentric is a false
    # detection (e.g. spanning two plates) and is dropped.
    groups: list[list[tuple[float, float, float]]] = []
    for c in candidates:
        for g in groups:
            d = math.hypot(c[0] - g[0][0], c[1] - g[0][1])
            if d < 0.1 * g[0][2]:
                g.append(c)
                break
            if d < 0.9 * (c[2] + g[0][2]):
                break
        else:
            groups.append([c])
    plates = [max(g, key=lambda c: c[2]) for g in groups]
    biggest = max(p[2] for p in plates)
    plates = [p for p in plates if p[2] >= cfg.min_plate_size_ratio * biggest][:cfg.max_plates]

    # reading order: rows of plates whose centres differ by less than one radius
    plates.sort(key=lambda p: p[1])
    rows: list[list] = []
    for p in plates:
        if rows and abs(p[1] - rows[-1][0][1]) < biggest:
            rows[-1].append(p)
        else:
            rows.append([p])
    ordered = [p for row in rows for p in sorted(row, key=lambda p: p[0])]
    return [Plate(cx / s, cy / s, r / s, confident=True) for cx, cy, r in ordered]


# --------------------------------------------------------------------------
# 2. Plate crop + mask
# --------------------------------------------------------------------------
def crop_plate(bgr: np.ndarray, plate: Plate, cfg: Config):
    """Returns (crop, mask, scale, x0, y0); scale maps original -> working px."""
    h, w = bgr.shape[:2]
    x0, y0 = int(max(0, plate.cx - plate.r)), int(max(0, plate.cy - plate.r))
    x1, y1 = int(min(w, plate.cx + plate.r)), int(min(h, plate.cy + plate.r))
    crop = bgr[y0:y1, x0:x1]
    scale = min(1.0, cfg.plate_working_diameter / (2 * plate.r))
    if scale < 1.0:
        crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    mask = np.zeros(crop.shape[:2], np.uint8)
    centre = ((plate.cx - x0) * scale, (plate.cy - y0) * scale)
    if cfg.adaptive_rim:
        cv2.fillPoly(mask, [_adaptive_rim(crop, centre, plate.r * scale, cfg)], 255)
    else:
        inner_r = plate.r * scale * (1 - cfg.rim_margin)
        cv2.circle(mask, (round(centre[0]), round(centre[1])), round(inner_r), 255, -1)
    return crop, mask, scale, x0, y0


def _adaptive_rim(crop, centre, R, cfg: Config) -> np.ndarray:
    """
    Boundary of the analysable agar per direction: walking outwards from 0.8 R,
    the first radius where the brightness clearly departs from the agar
    (wall line, groove, meniscus, plate wall) ends the analysed area. Measured
    as a median over 5-degree sectors, so single colonies do not count. Clamped
    between rim_margin_min and rim_margin_max; smoothed across sectors.
    Returns polygon points.
    """
    gray = cv2.GaussianBlur(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), (0, 0), 2).astype(np.float32)
    n_ang, size_r = 720, int(R)
    polar = cv2.warpPolar(gray, (size_r, n_ang), centre, R, cv2.WARP_POLAR_LINEAR)   # rows = angle
    sectors = polar.reshape(72, 10, size_r)
    profile = np.median(sectors, axis=1)                                            # 72 x radius
    inner = polar[:, int(0.55 * size_r):int(0.8 * size_r)]
    sigma = 1.4826 * float(np.median(np.abs(inner - np.median(inner)))) + 1.0
    lo, hi = int((1 - cfg.rim_margin_max) * size_r), int((1 - cfg.rim_margin_min) * size_r)
    start = int(0.8 * size_r)
    bound = np.empty(72)
    for k in range(72):
        level = float(np.median(profile[k, int(0.55 * size_r):start]))
        dev = np.abs(profile[k, start:] - level) > max(cfg.rim_k * sigma, cfg.rim_rel_step * level)
        run = np.convolve(dev.astype(int), np.ones(3, int), "valid") == 3              # 3 px in a row
        hit = np.argmax(run) if run.any() else None
        r_edge = start + hit if hit is not None else int((1 - cfg.rim_margin) * size_r)
        bound[k] = np.clip(r_edge - 0.01 * size_r, lo, hi)
    pad = np.concatenate([bound[-3:], bound, bound[:3]])
    bound = np.array([np.median(pad[i:i + 7]) for i in range(72)])                  # circular median filter
    ang = (np.arange(72) + 0.5) * 2 * np.pi / 72
    pts = np.stack([centre[0] + bound * np.cos(ang), centre[1] + bound * np.sin(ang)], axis=1)
    return np.round(pts).astype(np.int32)


# --------------------------------------------------------------------------
# 2b. Artifacts: marker writing and specular reflections
# --------------------------------------------------------------------------
def artifact_masks(crop: np.ndarray, mask: np.ndarray, cfg: Config, full_disc: np.ndarray | None = None):
    """
    Returns (analysis_mask, glare, glare_removed):
      analysis_mask = mask minus writing and minus large reflections,
      glare         = clipped-white pixels still analysed (for the region filter),
      glare_removed = reflection pixels cut out (to re-join colonies they cross).
    """
    diameter = max(crop.shape[:2])
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    h, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    inside = mask > 0
    glare = ((crop.min(axis=2) >= cfg.glare_level) & inside).astype(np.uint8) * 255
    # Only the artifact pixels themselves are excluded (no boxes), so colonies
    # between letters or next to a reflection are still counted.
    remove_ink = np.zeros_like(mask)
    remove_glare = np.zeros_like(mask)

    if cfg.remove_writing:
        # LOCAL agar brightness = median around each pixel (ignores thin ink,
        # colonies and bright specks), so a shadowed area is not mistaken for ink
        f = 4
        # perceived brightness (luma), not HSV value: dark-blue marker on dark agar
        # is not darker in V, only in luma
        luma = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(luma, None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA)
        k = max(3, int(cfg.background_kernel * diameter / f) | 1)
        local_v = cv2.resize(cv2.medianBlur(small, min(k, 255)), luma.shape[::-1])
        red = ((h <= 12) | (h >= 165)) & (sat >= 80)        # protect red (ade2) colonies
        # search the WHOLE plate disc (rim included) so letters written on the rim are complete strokes
        disc = (full_disc > 0) if full_disc is not None else inside
        # coloured marker (blue, green, purple): only somewhat darker, but a clearly
        # different colour than the agar around it (distance in the Lab a*b* plane)
        lab = cv2.cvtColor(crop, cv2.COLOR_BGR2LAB).astype(np.float32)
        ab_small = [cv2.medianBlur(cv2.resize(lab[..., c].astype(np.uint8), small.shape[::-1], interpolation=cv2.INTER_AREA), min(k, 255))
                    for c in (1, 2)]
        da = lab[..., 1] - cv2.resize(ab_small[0], luma.shape[::-1]).astype(np.float32)
        db = lab[..., 2] - cv2.resize(ab_small[1], luma.shape[::-1]).astype(np.float32)
        coloured = (np.hypot(da, db) > cfg.ink_colour_distance) & (luma < 0.9 * local_v)
        black = luma < cfg.ink_darkness * local_v.astype(np.float32)
        ink = ((black | coloured) & ~red & disc).astype(np.uint8) * 255
        max_half_width = cfg.max_stroke_width * diameter / 2
        # Letters often touch the dark plate wall and form one big dark blob with
        # it. Keep only the parts that are as thin as a pen stroke (an opening
        # with a stroke-wide disc removes them; the rest is thick), then test shape.
        r = max(1, int(round(max_half_width)))
        # Printed dot-matrix text (lot numbers on commercial plates) consists of
        # separate dots: a small closing bridges the gaps so letters become strokes.
        g = max(1, int(round(cfg.ink_dot_gap * diameter)))
        ink_c = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g + 1,) * 2))
        thick = cv2.morphologyEx(ink_c, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2))
        thin_ink = cv2.bitwise_and(ink_c, cv2.bitwise_not(thick))
        strokes = _thin_components(thin_ink, max_half_width, min_elongation=4.0)
        if strokes.any():
            # Dots (i, j, full stops) are round like colonies: treat every
            # ink-coloured blob close to detected letters as part of the writing.
            near = cv2.dilate(strokes, cv2.getStructuringElement(
                cv2.MORPH_ELLIPSE, (int(0.03 * diameter) | 1,) * 2))
            n, lab, stats, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
            touching = np.unique(lab[(near > 0) & (ink > 0)])
            # only stroke pieces themselves and SMALL dots may join (not a whole dark area)
            dot_area = math.pi * (2 * max_half_width) ** 2
            join = [k for k in touching if k > 0 and stats[k, cv2.CC_STAT_AREA] <= dot_area]
            remove_ink = strokes | (np.isin(lab, join).astype(np.uint8) * 255)

    if cfg.remove_glare:
        max_dot_r = cfg.max_glare_dot * diameter
        big_or_thin = _thin_components(glare, max_half_width=max_dot_r * 3, min_elongation=3.0)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(glare, connectivity=8)
        big = np.isin(lab, [k for k in range(1, n) if stats[k, cv2.CC_STAT_AREA] > math.pi * max_dot_r ** 2])
        remove_glare = big_or_thin | (big.astype(np.uint8) * 255)

    # thin margins: 2 px for the anti-aliased ink edge, 3 px for glare bloom
    remove_glare = cv2.dilate(remove_glare, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    remove = cv2.dilate(remove_ink, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) | remove_glare
    glare = cv2.bitwise_and(glare, cv2.bitwise_not(remove_glare))
    return cv2.bitwise_and(mask, cv2.bitwise_not(remove)), glare, remove_glare


def rejoin_across_glare(binary: np.ndarray, glare_removed: np.ndarray, cfg: Config) -> np.ndarray:
    """
    A reflection running across a colony cuts it in two once the reflection is
    masked out. Re-fill masked reflection pixels that lie between colony
    pieces (within a few px of colony on both sides), so the colony is one
    region again. The reflection elsewhere stays excluded.
    """
    if not glare_removed.any():
        return binary
    # a closing bridges gaps up to ~15 px; keep only the bridged reflection pixels
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    return binary | (cv2.morphologyEx(binary, cv2.MORPH_CLOSE, k) & glare_removed)


def _thin_components(binary: np.ndarray, max_half_width: float, min_elongation: float) -> np.ndarray:
    """Components that are line-like: narrow (inscribed radius <= max_half_width)
    and long (area >= min_elongation x area of their widest inscribed disc)."""
    n, lab = cv2.connectedComponents(binary, connectivity=8)
    if n <= 1:
        return np.zeros_like(binary)
    dist = cv2.distanceTransform(binary, cv2.DIST_L2, 3)
    r_max = np.zeros(n); area = np.bincount(lab.ravel(), minlength=n)
    np.maximum.at(r_max, lab.ravel(), dist.ravel())
    thin = [k for k in range(1, n)
            if r_max[k] <= max_half_width and area[k] >= min_elongation * math.pi * max(r_max[k], 1) ** 2]
    return np.isin(lab, thin).astype(np.uint8) * 255


# --------------------------------------------------------------------------
# 3. Preprocessing: flat-field correction -> "colony-ness" image
# --------------------------------------------------------------------------
def foreground_signal(crop: np.ndarray, mask: np.ndarray, cfg: Config) -> np.ndarray:
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (0, 0), 1.0)
    gray = _fill_excluded(gray, mask, cfg)

    # Background estimate: grey opening/closing on a 4x downscaled copy (fast),
    # with a kernel larger than any colony. Opening/closing keep sharp shadow
    # edges, so the result is only lightly blurred (to smooth the upsampling).
    f = 4
    small = cv2.resize(gray, None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA)
    k = max(3, int(cfg.background_kernel * max(crop.shape[:2]) / f) | 1)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    bg_bright = cv2.resize(cv2.morphologyEx(small, cv2.MORPH_OPEN, kernel), gray.shape[::-1])
    bg_dark = cv2.resize(cv2.morphologyEx(small, cv2.MORPH_CLOSE, kernel), gray.shape[::-1])
    bg_bright = cv2.GaussianBlur(bg_bright, (0, 0), f).astype(np.float32)
    bg_dark = cv2.GaussianBlur(bg_dark, (0, 0), f).astype(np.float32)

    # Contrast as a RATIO to the local background: shadows dim agar and colony
    # by the same factor, so a colony in shadow keeps its signal strength.
    # Scaled by the median background so values stay in familiar grey levels.
    g = gray.astype(np.float32)
    ref = float(np.median(bg_bright[mask > 0]))
    bright = np.clip((g - bg_bright) / np.maximum(bg_bright, 1) * ref, 0, 255).astype(np.uint8)
    dark = np.clip((bg_dark - g) / np.maximum(bg_dark, 1) * ref, 0, 255).astype(np.uint8)

    med = cv2.resize(cv2.medianBlur(small, min(k, 255) | 1), gray.shape[::-1]).astype(np.float32)
    polarity = cfg.polarity if cfg.polarity != "auto" else _auto_polarity(gray, mask, med, cfg)
    out = bright if polarity == "bright" else dark
    out[mask == 0] = 0
    # Agar noise at colony scale: deviation of the smoothed image from the
    # median background on the side colonies never are (darker for bright
    # colonies). Measured this way, colonies do not inflate the estimate.
    gs = cv2.GaussianBlur(g, (0, 0), cfg.signal_smoothing)
    dev = (gs / np.maximum(med, 1) - 1)[mask > 0]
    side = -dev[dev < 0] if polarity == "bright" else dev[dev > 0]
    noise = 1.4826 * float(np.median(side)) * ref if side.size else 1.0
    return out, noise, ref


def _fill_excluded(gray: np.ndarray, mask: np.ndarray, cfg: Config) -> np.ndarray:
    """
    Fills excluded pixels (outside the plate, rim, writing, reflections) with
    the brightness of the NEARBY agar, so they cannot pull the background
    estimate up or down. (A single plate-wide value fails when part of the
    plate is in shadow.) Local average = normalised convolution on a 4x
    downscaled copy; far from any valid pixel the plate median is used.
    """
    f = 4
    sigma = max(2.0, cfg.background_kernel * max(gray.shape) / f)
    valid = cv2.resize((mask > 0).astype(np.float32), None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA)
    values = cv2.resize(gray.astype(np.float32), None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA) * valid
    num = cv2.GaussianBlur(values, (0, 0), sigma)
    den = cv2.GaussianBlur(valid, (0, 0), sigma)
    local = np.where(den > 1e-3, num / np.maximum(den, 1e-3), float(np.median(gray[mask > 0])))
    local = cv2.resize(local.astype(np.float32), gray.shape[::-1])
    out = gray.copy()
    out[mask == 0] = np.clip(local[mask == 0], 0, 255).astype(np.uint8)
    return out


def _auto_polarity(gray, mask, med, cfg: Config) -> str:
    """
    Are colonies lighter or darker than the agar? Each pixel is compared with
    a MEDIAN background: unlike opening/closing it is not pulled towards nearby
    colonies (which made the agar between dense white colonies look 'dark') and
    it keeps shadow edges sharp. The direction with more signal mass
    (area x relative contrast above the noise floor) wins.
    """
    dev = (gray.astype(np.float32) / np.maximum(med, 1) - 1)[mask > 0]
    sigma = 1.4826 * float(np.median(np.abs(dev - np.median(dev)))) + 1e-3
    t = cfg.noise_k * sigma
    bright_mass = float(np.sum(dev[dev > t] - t))
    dark_mass = float(np.sum(-dev[dev < -t] - t))
    return "bright" if bright_mass >= dark_mass else "dark"


def _signal_mass(signal, mask, cfg: Config) -> float:
    vals = signal[mask > 0].astype(np.float64)
    med = np.median(vals)
    sigma = 1.4826 * np.median(np.abs(vals - med)) + 0.5
    t = med + cfg.noise_k * sigma
    return float(np.sum(vals[vals > t] - t))


# --------------------------------------------------------------------------
# 4. Thresholding
# --------------------------------------------------------------------------
def binarize(signal: np.ndarray, mask: np.ndarray, cfg: Config, plate_mask: np.ndarray | None = None,
             noise: float = 1.0, ref: float = 128.0) -> np.ndarray:
    signal = cv2.GaussianBlur(signal, (0, 0), cfg.signal_smoothing)
    agar = float(np.median(signal[mask > 0]))
    t = max(agar + cfg.noise_k * noise, cfg.min_contrast * ref) * cfg.threshold_scale
    binary = ((signal > t) & (mask > 0)).astype(np.uint8) * 255
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN,
                              cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    binary |= _faint_round_blobs(signal, mask, binary, agar, noise, ref, cfg)
    binary = _remove_line_structures(signal, mask, binary, agar, noise, ref, cfg, plate_mask)
    # Fill holes (glossy highlights / ring-shaped colonies)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(binary)
    cv2.drawContours(filled, contours, -1, 255, -1)
    # Remove line-like components (unclipped reflection arcs, scratches, fibres):
    # inscribed radius tiny compared with their size. A row of >10 colonies in
    # a perfect line would be lost too, which is rare.
    n, lab = cv2.connectedComponents(filled, connectivity=8)
    if n > 1:
        dist = cv2.distanceTransform(filled, cv2.DIST_L2, 3)
        r_max = np.zeros(n); area = np.bincount(lab.ravel(), minlength=n)
        np.maximum.at(r_max, lab.ravel(), dist.ravel())
        thickness = r_max / np.sqrt(np.maximum(area, 1) / math.pi)
        drop = [k for k in range(1, n) if thickness[k] < cfg.min_component_thickness]
        # Light reflected by the plate wall forms thin arcs along the edge. Blobs that
        # TOUCH the plate edge and are not roundish (a colony cut by the edge
        # stays roundish: thickness ~0.7) are dropped.
        if plate_mask is not None:
            edge = cv2.subtract(plate_mask, cv2.erode(plate_mask, np.ones((5, 5), np.uint8)))
            at_edge = set(np.unique(lab[edge > 0]))
            drop += [k for k in at_edge if k > 0 and thickness[k] < cfg.edge_min_thickness]
        filled[np.isin(lab, drop)] = 0
    return filled


def _remove_line_structures(signal, mask, binary, agar, noise, ref, cfg: Config, plate_mask=None) -> np.ndarray:
    """
    Reflections of the plate wall and of the step in the plate bottom are
    bright rings CONCENTRIC with the plate. At the main threshold they break
    into rows of round pieces that look like colonies. The plate is unrolled
    into polar coordinates, where such rings become straight bands: long along
    the circle, narrow in radius. Colonies, even densely packed, are not.
    Detections lying mainly on such a band are removed.
    """
    if plate_mask is None:
        return binary
    t_low = max(agar + cfg.weak_noise_k * noise, 0.5 * cfg.min_contrast * ref) * cfg.threshold_scale
    weak = ((signal > t_low) & (mask > 0)).astype(np.uint8) * 255
    m = cv2.moments(plate_mask, binaryImage=True)
    center = (m["m10"] / m["m00"], m["m01"] / m["m00"])
    R = math.sqrt(m["m00"] / math.pi)
    size = (int(R), int(2 * math.pi * R))                       # x = radius, y = arc length
    polar = cv2.warpPolar(weak, size, center, R, cv2.WARP_POLAR_LINEAR)
    # Only the outer part of the plate: near the centre a small colony spans a
    # large angle and would look "long" in polar coordinates.
    polar[:, :int(cfg.arc_min_radius * R)] = 0
    long_ = cv2.morphologyEx(polar, cv2.MORPH_OPEN,
                             cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(3, int(cfg.arc_min_length * R)))))
    wide = cv2.morphologyEx(long_, cv2.MORPH_OPEN,
                            cv2.getStructuringElement(cv2.MORPH_RECT, (max(3, int(cfg.arc_max_width * R)), 1)))
    bands = cv2.dilate(cv2.subtract(long_, wide), np.ones((3, 3), np.uint8))
    arcs = cv2.warpPolar(bands, binary.shape[::-1], center, R, cv2.WARP_POLAR_LINEAR | cv2.WARP_INVERSE_MAP)
    if not arcs.any():
        return binary
    # drop detections that lie mostly on a ring (cutting rings out of the rest
    # would split colonies sitting on a ring into several pieces)
    n, lab = cv2.connectedComponents(binary, connectivity=8)
    total = np.bincount(lab.ravel(), minlength=n)
    on = np.bincount(lab[(arcs > 0) & (binary > 0)], minlength=n)
    out = binary.copy()
    out[np.isin(lab, [k for k in range(1, n) if on[k] > 0.5 * total[k]])] = 0
    return out


def _faint_round_blobs(signal, mask, strong, agar, noise, ref, cfg: Config) -> np.ndarray:
    """
    Colonies where the agar is brighter (near the wall, light shining through
    it) have less contrast and can stay below the main threshold. Blobs above a
    LOWER threshold are added if they are clearly round, colony-sized and do not
    touch an already detected colony. Agar texture at that level only gives
    small, irregular specks.
    """
    t_low = max(agar + cfg.weak_noise_k * noise, 0.5 * cfg.min_contrast * ref) * cfg.threshold_scale
    weak = ((signal > t_low) & (mask > 0)).astype(np.uint8) * 255
    weak = cv2.morphologyEx(weak, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    n, lab = cv2.connectedComponents(weak, connectivity=8)
    if n <= 1:
        return np.zeros_like(strong)
    dist = cv2.distanceTransform(weak, cv2.DIST_L2, 3)
    r_max = np.zeros(n); area = np.bincount(lab.ravel(), minlength=n)
    np.maximum.at(r_max, lab.ravel(), dist.ravel())
    thickness = r_max / np.sqrt(np.maximum(area, 1) / math.pi)
    overlaps = set(np.unique(lab[strong > 0]))
    min_area = math.pi * cfg.min_colony_diameter ** 2           # diameter >= 2 x the smallest colony
    keep = [k for k in range(1, n) if k not in overlaps and area[k] >= min_area
            and thickness[k] >= cfg.weak_min_thickness]
    return np.isin(lab, keep).astype(np.uint8) * 255


# --------------------------------------------------------------------------
# 5. Seeds: distance-transform peaks with saddle-aware suppression
# --------------------------------------------------------------------------
def find_seeds(binary: np.ndarray, cfg: Config):
    dist = cv2.distanceTransform(binary, cv2.DIST_L2, 5)
    dist = cv2.GaussianBlur(dist, (0, 0), 1.0)
    min_r = cfg.min_colony_diameter / 2
    is_max = (dist == cv2.dilate(dist, np.ones((3, 3), np.uint8))) & (dist >= min_r * 0.8)
    ys, xs = np.nonzero(is_max)
    order = np.argsort(-dist[ys, xs])
    accepted: list[tuple[int, int, float]] = []
    for i in order:
        x, y, r = int(xs[i]), int(ys[i]), float(dist[ys[i], xs[i]])
        keep = True
        for ax, ay, ar in accepted:
            d = math.hypot(x - ax, y - ay)
            if d > ar + r + 2:
                continue
            if d < cfg.separation_factor * ar or not _has_saddle(dist, (x, y, r), (ax, ay, ar), cfg):
                keep = False
                break
        if keep:
            accepted.append((x, y, r))
    return dist, accepted


def _has_saddle(dist, p, q, cfg) -> bool:
    """True if the distance map dips between p and q, i.e. two touching discs."""
    (x0, y0, r0), (x1, y1, _) = p, q
    n = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    t = np.linspace(0, 1, n + 1)
    xs = np.round(x0 + (x1 - x0) * t).astype(int)
    ys = np.round(y0 + (y1 - y0) * t).astype(int)
    lowest = float(dist[ys, xs].min())
    return lowest < r0 - max(1.0, cfg.saddle_depth * r0)


# --------------------------------------------------------------------------
# 6. Split touching colonies + measurement
# --------------------------------------------------------------------------
def split_and_measure(binary, dist, seeds, cfg: Config, glare=None):
    """
    Each connected blob is divided among the seeds inside it. A pixel goes to
    the seed minimising (distance to seed centre - seed radius): an additively
    weighted Voronoi split that models touching discs of different sizes
    (a large colony keeps its full disc, a small neighbour gets the rest).
    """
    n_comp, comp = cv2.connectedComponents(binary, connectivity=8)
    seeds_by_comp: dict[int, list[tuple[int, int, float]]] = {}
    for s in seeds:
        seeds_by_comp.setdefault(int(comp[s[1], s[0]]), []).append(s)

    regions = []
    min_area = math.pi * (cfg.min_colony_diameter / 2) ** 2
    for label in range(1, n_comp):
        ys, xs = np.nonzero(comp == label)
        if len(xs) < min_area:
            continue
        comp_seeds = seeds_by_comp.get(label) or [(int(xs.mean()), int(ys.mean()), 0.0)]
        if cfg.residual_seeds:
            comp_seeds = _add_residual_seeds(xs, ys, comp_seeds, min_area, cfg)
        if len(comp_seeds) == 1:
            owner = np.zeros(len(xs), int)
        else:
            sx = np.array([s[0] for s in comp_seeds], np.float32)
            sy = np.array([s[1] for s in comp_seeds], np.float32)
            sr = np.array([s[2] for s in comp_seeds], np.float32)
            cost = np.hypot(xs[:, None] - sx, ys[:, None] - sy) - sr
            owner = np.argmin(cost, axis=1)
        for k in range(len(comp_seeds)):
            sel = owner == k
            area = int(sel.sum())
            if area < min_area:
                continue
            region = _measure(xs[sel], ys[sel], dist)
            if region["aspect"] > cfg.max_aspect_ratio:
                continue  # scratch, hair, reflection streak
            if glare is not None and np.mean(glare[ys[sel], xs[sel]] > 0) > cfg.max_glare_fraction:
                continue  # mostly clipped white: a reflection, not a colony
            regions.append(region)
    return regions


def _add_residual_seeds(xs, ys, seeds, min_area, cfg: Config):
    """
    "Disc peeling": paint each seed's disc over the blob; a sizeable leftover
    part is a colony without its own distance peak (typically a small colony
    attached to a big one) and becomes an extra seed.
    """
    x0, y0 = xs.min() - 1, ys.min() - 1
    blob = np.zeros((ys.max() - y0 + 2, xs.max() - x0 + 2), np.uint8)
    blob[ys - y0, xs - x0] = 255
    seeds = list(seeds)
    for _ in range(3):
        residual = blob.copy()
        for sx, sy, sr in seeds:
            cv2.circle(residual, (sx - x0, sy - y0), int(round(sr * cfg.disc_tolerance + 1)), 0, -1)
        residual = cv2.morphologyEx(residual, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        rdist = cv2.distanceTransform(residual, cv2.DIST_L2, 5)
        n, lab = cv2.connectedComponents(residual, connectivity=8)
        added = False
        for k in range(1, n):
            part = lab == k
            big = max(sr for _, _, sr in seeds)
            if part.sum() < min_area or rdist[part].max() < max(cfg.min_colony_diameter / 2 * 0.8,
                                                               cfg.peel_min_ratio * big):
                continue
            py, px = np.unravel_index(np.argmax(np.where(part, rdist, 0)), rdist.shape)
            seeds.append((int(px + x0), int(py + y0), float(rdist[py, px])))
            added = True
        if not added:
            break
    return seeds


def _measure(xs, ys, dist):
    pts = np.stack([xs, ys], axis=1).astype(np.int32)
    area = len(xs)
    hull = cv2.convexHull(pts)
    # polygon through pixel centres misses half a pixel along the perimeter
    hull_area = cv2.contourArea(hull) + 0.5 * cv2.arcLength(hull, True) + 1
    cov = np.cov(np.stack([xs, ys]).astype(np.float64)) if area > 2 else np.eye(2)
    ev = np.linalg.eigvalsh(cov)
    return dict(x=float(xs.mean()), y=float(ys.mean()), area=area,
                solidity=min(1.0, area / hull_area),
                aspect=float(math.sqrt(max(ev[1], 1e-6) / max(ev[0], 1e-6))),
                r_max=float(dist[ys, xs].max()))


def estimate_cluster_counts(regions, cfg: Config):
    """
    Regions that could not be split but are clearly not a single disc
    (non-convex) are counted as area / area-of-their-largest-inscribed-disc.
    Using the region's own disc instead of a plate-wide median keeps this
    correct when colony sizes differ a lot.
    """
    counts = []
    for r in regions:
        n = 1
        if cfg.estimate_clusters and r["solidity"] < cfg.cluster_solidity and r["r_max"] > 0:
            n = max(1, round(r["area"] / (math.pi * r["r_max"] ** 2)))
        counts.append(n)
    return counts


# --------------------------------------------------------------------------
# Full pipeline
# --------------------------------------------------------------------------
def count_plate(bgr: np.ndarray, plate: Plate, cfg: Config) -> Result:
    crop, plate_mask, scale, x0, y0 = crop_plate(bgr, plate, cfg)
    full_disc = np.zeros_like(plate_mask)
    cv2.circle(full_disc, (round((plate.cx - x0) * scale), round((plate.cy - y0) * scale)), round(plate.r * scale), 255, -1)
    mask, glare, glare_removed = artifact_masks(crop, plate_mask, cfg, full_disc)
    signal, noise, ref = foreground_signal(crop, mask, cfg)
    binary = rejoin_across_glare(binarize(signal, mask, cfg, plate_mask, noise, ref), glare_removed, cfg)
    dist, seeds = find_seeds(binary, cfg)
    regions = split_and_measure(binary, dist, seeds, cfg, glare)
    regions = drop_artifacts(regions, signal, plate, x0, y0, scale, cfg)
    counts = estimate_cluster_counts(regions, cfg)
    result = Result(plate)
    for r, n in zip(regions, counts):
        result.colonies.append(Colony(
            x=x0 + r["x"] / scale, y=y0 + r["y"] / scale,
            radius=math.sqrt(r["area"] / math.pi) / scale, area=r["area"], count=n))
    unselect_small(result.colonies, cfg)
    return result


def _typical_radius(radii) -> float:
    """Area-weighted median: a few real colonies outweigh hundreds of tiny specks."""
    r = np.sort(np.asarray(radii, float)); w = np.cumsum(r ** 2)
    return float(r[np.searchsorted(w, w[-1] / 2)])


def drop_artifacts(regions, signal, plate, x0, y0, scale, cfg: Config):
    """
    Measured on 2,900 labelled yeast colonies vs 3,800 false detections
    (petiteFinder scans): false detections are much FAINTER than real colonies
    (lid reflections, dust shadows, agar texture) and cluster near the RIM
    (wall reflections, grooves). Dropped: peak contrast below
    min_relative_contrast x the typical colony's, or small (< rim_min_size x
    typical) in the outer rim_zone. Real petite colonies are mostly kept.
    """
    if len(regions) < 5 or (cfg.min_relative_contrast <= 0 and cfg.rim_min_size <= 0):
        return regions
    smooth = cv2.GaussianBlur(signal, (0, 0), cfg.signal_smoothing)
    radius = [math.sqrt(r["area"] / math.pi) for r in regions]
    typical_r = _typical_radius(radius)
    peaks = []
    for r, rad in zip(regions, radius):
        k = max(1, int(0.7 * rad)); x, y = int(r["x"]), int(r["y"])
        patch = smooth[max(0, y - k):y + k + 1, max(0, x - k):x + k + 1]
        peaks.append(float(patch.max()) if patch.size else 0.0)
    printed = _printed_text(regions, radius, plate.r * scale, cfg) if cfg.print_density > 0 else [False] * len(regions)
    # typical contrast from real-looking colonies only: dark printed dots would
    # otherwise set it so high that faint colony types count as "faint artifacts"
    big = [p for p, rad, pr in zip(peaks, radius, printed) if rad >= 0.6 * typical_r and not pr]
    typical_peak = float(np.median(big)) if big else 0.0
    keep = []
    for r, rad, peak, is_print in zip(regions, radius, peaks, printed):
        radial = math.hypot(x0 + r["x"] / scale - plate.cx, y0 + r["y"] / scale - plate.cy) / plate.r
        if typical_peak > 0 and peak < cfg.min_relative_contrast * typical_peak:
            continue
        if radial > cfg.rim_zone and rad < cfg.rim_min_size * typical_r:
            continue
        if is_print:
            continue
        keep.append(r)
    return keep


def _printed_text(regions, radius, plate_r, cfg: Config):
    """
    Printed lot numbers (dot-matrix) = many dots of the same size packed far
    more densely than colonies elsewhere on the plate. For each detection, the
    similar-sized neighbours within 6 x its radius are compared with the
    number expected from the plate's average density.
    """
    n = len(regions)
    xy = np.array([[r["x"], r["y"]] for r in regions], float)
    rad = np.array(radius, float)
    area = math.pi * plate_r ** 2
    out = [False] * n
    for i in range(n):
        d = np.hypot(xy[:, 0] - xy[i, 0], xy[:, 1] - xy[i, 1])
        window = 6 * rad[i]
        similar = (d > 0) & (d < window) & (np.abs(rad - rad[i]) < 0.3 * rad[i])
        expected = n * math.pi * window ** 2 / area
        out[i] = similar.sum() >= 6 and similar.sum() > cfg.print_density * max(expected, 0.5)
    return out


def unselect_small(colonies: list[Colony], cfg: Config) -> None:
    """
    Colonies much smaller than the typical colony on the same plate (satellite
    colonies, pinpoint specks, dust, fragments) are kept but not counted.
    Typical = median diameter of the single colonies. Needs >= 5 colonies.
    """
    singles = sorted(c.radius for c in colonies if c.count == 1)
    if cfg.min_relative_size <= 0 or len(singles) < 5:
        return
    if cfg.size_weighting == "area":
        # area-weighted median: a few real colonies outweigh hundreds of tiny specks
        r = np.array(singles); w = np.cumsum(r ** 2)
        typical = float(r[np.searchsorted(w, w[-1] / 2)])
    else:
        typical = singles[len(singles) // 2]
    limit = cfg.min_relative_size * typical
    for c in colonies:
        if c.radius < limit:
            c.included = False


def count_colonies(bgr: np.ndarray, cfg: Config | None = None) -> list[Result]:
    """One Result per detected plate, in reading order."""
    cfg = cfg or Config()
    return [count_plate(bgr, p, cfg) for p in detect_plates(bgr, cfg)]


def draw(bgr: np.ndarray, results: list[Result]) -> np.ndarray:
    out = bgr.copy()
    for i, res in enumerate(results, start=1):
        p = res.plate
        cv2.circle(out, (round(p.cx), round(p.cy)), round(p.r), (255, 128, 0), 3)
        for c in res.colonies:
            colour = (160, 160, 160) if not c.included else (0, 0, 255) if c.count > 1 else (0, 220, 0)
            cv2.circle(out, (round(c.x), round(c.y)), max(3, round(c.radius)), colour, 2)
            if c.count > 1:
                cv2.putText(out, str(c.count), (round(c.x), round(c.y)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2)
        cv2.putText(out, f"#{i}: {res.total}", (round(p.cx - p.r), round(p.cy - p.r) + 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--out", default=None)
    ap.add_argument("--json", default=None, help="write machine-readable results")
    ap.add_argument("--polarity", default="auto", choices=["auto", "bright", "dark"])
    ap.add_argument("--threshold-scale", type=float, default=1.0)
    ap.add_argument("--rim-margin", type=float, default=0.06)
    args = ap.parse_args()

    img = cv2.imread(args.image)
    if img is None:
        raise SystemExit(f"Cannot read {args.image}")
    cfg = Config(polarity=args.polarity, threshold_scale=args.threshold_scale,
                 rim_margin=args.rim_margin)
    results = count_colonies(img, cfg)
    for i, res in enumerate(results, start=1):
        p = res.plate
        print(f"plate {i}: centre=({p.cx:.0f},{p.cy:.0f}) r={p.r:.0f} confident={p.confident} "
              f"regions={len(res.colonies)} clusters={sum(c.count > 1 for c in res.colonies)} "
              f"COLONIES={res.total}")
    if args.out:
        cv2.imwrite(args.out, draw(img, results))
    if args.json:
        import json
        with open(args.json, "w") as f:
            json.dump([{"plate": i, "count": r.total,
                        "circle": [float(r.plate.cx), float(r.plate.cy), float(r.plate.r)],
                        "colonies": [[round(c.x, 1), round(c.y, 1), round(c.radius, 1), c.count]
                                     for c in r.colonies]}
                       for i, r in enumerate(results, start=1)], f, indent=1)


if __name__ == "__main__":
    main()
