"""Tidy photos so nobody has to crop or resize by hand.

images/people/   any portrait  -> 640x640 square, centred on the face
images/gallery/  any snapshot  -> at most 1800 px on the long side

iPhone photos (.heic) become .jpg. All lose their embedded metadata (including GPS location). Runs on GitHub
whenever photos change; files that are already tidy are left alone.
"""
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PORTRAIT = 640
GALLERY = 1800
KINDS = {".jpg", ".jpeg", ".png", ".webp"}


def largest_face(img):
    """Return (centre x, centre y, face height) or None."""
    try:
        import cv2
        import numpy as np
    except ImportError:
        return None
    scale = min(1, 900 / max(img.size))
    small = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))))
    grey = cv2.cvtColor(np.asarray(small), cv2.COLOR_RGB2GRAY)
    best = None
    for name in ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml"):
        finder = cv2.CascadeClassifier(cv2.data.haarcascades + name)
        for x, y, w, h in finder.detectMultiScale(grey, 1.05, 7, minSize=(40, 40)):
            if best is None or h > best[2]:
                best = (x + w / 2, y + h / 2, h)
        if best:
            break
    return tuple(v / scale for v in best) if best else None


def crop_portrait(img):
    w, h = img.size
    face = largest_face(img)
    if face:
        cx, cy, fh = face
        side = min(fh * 2.15, w, h)
        left, top = cx - side / 2, cy - side * 0.47
    else:
        side = min(w, h)
        left, top = (w - side) / 2, (h - side) * 0.15
    left = min(max(left, 0), w - side)
    top = min(max(top, 0), h - side)
    box = tuple(round(v) for v in (left, top, left + side, top + side))
    return img.crop(box).resize((PORTRAIT, PORTRAIT), Image.LANCZOS)


def load(path):
    return ImageOps.exif_transpose(Image.open(path))


def flatten(img):
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        base = Image.new("RGBA", img.size, "white")
        base.alpha_composite(img)
        img = base
    return img.convert("RGB")


def has_metadata(path):
    with Image.open(path) as img:
        return bool(img.getexif()) or "xmp" in img.info or "comment" in img.info


def save(img, path):
    # The name (and so every link to it) stays the same, whatever the format.
    fmt = {".png": "PNG", ".webp": "WEBP"}.get(path.suffix.lower(), "JPEG")
    clean = Image.new(img.mode, img.size)
    clean.paste(img)
    clean.save(path, fmt, quality=86, optimize=True)


def photos(folder):
    base = ROOT / "images" / folder
    return sorted(p for p in base.glob("*") if p.suffix.lower() in KINDS)


def convert_heic():
    found = [p for folder in ("people", "gallery") for p in (ROOT / "images" / folder).glob("*")
             if p.suffix.lower() in {".heic", ".heif"}]
    if not found:
        return
    import pillow_heif

    pillow_heif.register_heif_opener()
    for path in found:
        new = path.with_suffix(".jpg")
        if new.exists():
            print(f"::warning::{new.name} already exists, so {path.name} was not converted")
            continue
        flatten(load(path)).save(new, "JPEG", quality=92)
        path.unlink()
        for person in (ROOT / "_people").glob("*.md"):
            text = person.read_text(encoding="utf-8")
            if path.name in text:
                person.write_text(text.replace(path.name, new.name), encoding="utf-8")
        print("converted", path.name)


def main():
    convert_heic()
    for path in photos("people"):
        try:
            with Image.open(path) as probe:
                if probe.size == (PORTRAIT, PORTRAIT) and not has_metadata(path):
                    continue
            img = flatten(load(path))
            # A 640x640 picture was cropped by hand: only clean it.
            save(img if img.size == (PORTRAIT, PORTRAIT) else crop_portrait(img), path)
            print("portrait", path.name)
        except OSError as err:
            print(f"::warning::Could not read {path.name}: {err}")

    for path in photos("gallery"):
        try:
            with Image.open(path) as probe:
                if max(probe.size) <= GALLERY and not has_metadata(path):
                    continue
            img = flatten(load(path))
            img.thumbnail((GALLERY, GALLERY), Image.LANCZOS)
            save(img, path)
            print("gallery ", path.name)
        except OSError as err:
            print(f"::warning::Could not read {path.name}: {err}")


if __name__ == "__main__":
    main()
