from io import BytesIO
from soso.digests import pixels


def optimize_web_image(path, photo_hashes, seen, *, reading_view=None):
    from PIL import Image, ImageOps

    with Image.open(path) as im:
        if getattr(im, "is_animated", False) or im.mode not in {
            "RGB",
            "RGBA",
            "L",
            "P",
        }:
            if reading_view is not None:
                raise ValueError(f"Unsupported reading figure: {path}")
            return None
        pixel_hash = pixels(im)
        im = ImageOps.exif_transpose(im)
        opaque = im.mode in {"RGB", "L"} or (
            "A" in im.getbands() and im.getchannel("A").getextrema() == (255, 255)
        )
        if opaque:
            seen.add(pixel_hash)
        photo = opaque and pixel_hash in photo_hashes
        lossless = not photo
        resized = photo and max(im.size) > 1600
        if reading_view is not None:
            edge, lossless, *extras = reading_view
            if extras and extras[0] or not extras and not lossless:
                im = basalt_reading_plate(im)
                im.thumbnail((edge, edge), Image.Resampling.LANCZOS)
            else:
                im.thumbnail((edge, edge), Image.Resampling.LANCZOS)
        elif photo:
            im.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        stream = BytesIO()
        im.save(
            stream,
            format="WEBP",
            lossless=lossless,
            quality=90,
            method=6,
            exact=True,
            **(
                {"icc_profile": im.info["icc_profile"]}
                if im.info.get("icc_profile")
                else {}
            ),
        )
    data = stream.getvalue()
    # Do not discard resolution for a negligible storage gain.
    if reading_view is not None:
        if len(data) >= path.stat().st_size:
            raise ValueError(
                f"Reading figure should be smaller than its master: {path}"
            )
        return data
    return data if len(data) < path.stat().st_size * (0.9 if resized else 1) else None


def basalt_reading_plate(source):
    """Pair the intact 25 mm field with a labeled crop from its upper half."""
    from PIL import Image, ImageDraw, ImageFont

    bounds = (0.37, 0.19, 0.67, 0.42)
    crop = source.crop(
        tuple(round(bound * source.size[i % 2]) for i, bound in enumerate(bounds))
    )
    source.thumbnail((1080, 1080), Image.Resampling.LANCZOS)
    crop.thumbnail((source.width, 620), Image.Resampling.LANCZOS)
    out = Image.new("RGB", (source.width, source.height + crop.height + 62), "#101820")
    out.paste(source, (0, 0))
    out.paste(crop, ((out.width - crop.width) // 2, source.height + 62))
    draw = ImageDraw.Draw(out)
    box = tuple(round(bound * source.size[i % 2]) for i, bound in enumerate(bounds))
    draw.rectangle(box, outline="#70dbff", width=5)
    draw.text(
        (out.width // 2, source.height + 31),
        "Boxed area · fine crystalline groundmass",
        fill="white",
        font=ImageFont.load_default(size=32),
        anchor="mm",
    )
    if "icc_profile" in source.info:
        out.info["icc_profile"] = source.info["icc_profile"]
    return out
