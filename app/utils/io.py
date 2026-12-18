# ruff: noqa
# type: ignore
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageOps


def round_profile_image(path, radius: int = 200, feather: int = 30,
                        center_y: float = 0.25, center_x: float = 0.5,
                        suffix: str = "_img", overwrite: bool = True) -> Path:
    """Crop to a square, solid circle of `radius` px, then fade over `feather` px.
    center_y / center_x: crop position (0 = top/left, 0.5 = middle, 1 = bottom/right).
    Lower center_y moves the window up, showing more forehead/headroom."""
    path = Path(path)
    out = path.with_name(f"{path.stem}{suffix}.png")

    if out.exists() and not overwrite:
        return out

    total = 2 * (radius + feather)

    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGBA")
        im = ImageOps.fit(im, (total, total), method=Image.LANCZOS,
                          centering=(center_x, center_y))

        c = total / 2
        y, x = np.mgrid[0:total, 0:total]
        r = np.hypot(x + 0.5 - c, y + 0.5 - c)

        width = max(feather, 1.5)
        t = np.clip((radius + width - r) / width, 0, 1)
        alpha = t * t * (3 - 2 * t)

        im.putalpha(Image.fromarray((alpha * 255).astype(np.uint8), "L"))
        im.save(out, "PNG")
    return out


def round_profile_images(paths, radius: int = 200, feather: int = 30,
                         center_y: float = 0.25, center_x: float = 0.5,
                         suffix: str = "_img", workers: int | None = None,
                         overwrite: bool = True) -> list[Path]:
    """Process many images in parallel. Results keep the input order."""
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(
            lambda p: round_profile_image(p, radius, feather, center_y, center_x,
                                          suffix, overwrite), paths))