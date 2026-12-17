"""Shared colour helpers for the paint tools.

sRGB 0-255 -> CIE Lab (D65), and the plain CIE76 colour difference (delta E): about 2 is the smallest difference a person
notices side by side, 10 is clearly a different shade, 25+ is a different colour.
"""
import numpy as np
from PIL import Image


def load_rgb(path, size=None):
    im = Image.open(path)
    alpha = None
    if im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info):
        im = im.convert('RGBA')
        alpha = np.asarray(im)[..., 3] if size is None else np.asarray(im.resize(size, Image.BILINEAR))[..., 3]
    im = im.convert('RGB')
    if size is not None:
        im = im.resize(size, Image.LANCZOS)
    return np.asarray(im).astype(np.float64), alpha


def rgb_to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = c @ m.T
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], axis=-1)


def delta_e(lab1, lab2):
    return np.sqrt(((lab1 - lab2) ** 2).sum(axis=-1))


def chroma(lab):
    return np.sqrt(lab[..., 1] ** 2 + lab[..., 2] ** 2)


def to_hex(rgb):
    r, g, b = [int(round(max(0, min(255, v)))) for v in rgb]
    return '#%02X%02X%02X' % (r, g, b)


def box_pixels(arr, box):
    """box = [x0, y0, x1, y1] as fractions 0..1 of the image."""
    h, w = arr.shape[:2]
    x0, y0, x1, y1 = box
    xa, xb = int(round(x0 * w)), max(int(round(x0 * w)) + 1, int(round(x1 * w)))
    ya, yb = int(round(y0 * h)), max(int(round(y0 * h)) + 1, int(round(y1 * h)))
    return arr[ya:yb, xa:xb].reshape(-1, arr.shape[-1])
