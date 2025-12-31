from PIL import Image, ImageOps
import math


def _fit_to_aspect_pad(img: Image.Image, aspect, fill=(255,255,255)):
    w, h = img.size
    if w > h:
        long, short = w, h
    else:
        long, short = h, w
        aspect = 1 / aspect
    img_ratio = long / short
    if abs(img_ratio - aspect) < 1e-9:
        return img.copy()
    if img_ratio > aspect:  # image too wide -> pad top/bottom
        w_out = w
        h_out = round(w / aspect)
        top = (h_out - h) // 2
        bottom = h_out - h - top
        padded = ImageOps.expand(img, border=(0, top, 0, bottom), fill=fill)
        return padded
    else:  # image too tall -> pad left/right
        h_out = h
        w_out = round(h * aspect)
        left = (w_out - w) // 2
        right = w_out - w - left
        padded = ImageOps.expand(img, border=(left, 0, right, 0), fill=fill)
        return padded

def _crop_to_aspect_fill(img: Image.Image, aspect, anchor='center'):
    w, h = img.size
    if w > h:
        long, short = w, h
    else:
        long, short = h, w
        aspect = 1 / aspect
    img_ratio = long / short
    if abs(img_ratio - aspect) < 1e-9:
        return img.copy()
    if img_ratio > aspect:  # too wide -> crop width
        w_crop = round(h * aspect)
        left = (w - w_crop) // 2
        right = left + w_crop
        return img.crop((left, 0, right, h))
    else:  # too tall -> crop height
        h_crop = round(w / aspect)
        top = (h - h_crop) // 2
        bottom = top + h_crop
        return img.crop((0, top, w, bottom))
    

def fit_page(img: Image.Image, method='pad', aspect=math.sqrt(2.0), fill=(255,255,255)):
    """Fit an image to a given aspect ratio using specified method. sqrt(2) is A series aspect ratio."""
    if method == 'pad':
        fitted = _fit_to_aspect_pad(img, aspect=aspect, fill=fill)
    elif method == 'crop':
        fitted = _crop_to_aspect_fill(img, aspect=aspect)
    else:
        raise ValueError(f"Unknown method: {method}")
    return fitted

