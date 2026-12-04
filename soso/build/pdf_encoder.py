from io import BytesIO
from soso.digests import pixels


def optimize_pdf(path, photo_hashes=(), seen=None):
    """Encode opted-in opaque photos; keep text/vectors and other rasters intact.

    300 ppi is the print target, with 20% headroom before resampling. A shared
    image uses its largest placement anywhere in the document, including crops.
    """
    import fitz
    from PIL import Image, ImageFile

    doc = fitz.open(path)
    images = {}
    for page in doc:
        for info in page.get_image_info(xrefs=True):
            xref = info["xref"]
            if not xref or info["width"] < 128 or info["height"] < 128:
                continue
            # Transform describes the full image, not just the clipped viewport.
            a, b, c, d, _, _ = info["transform"]
            width = (a * a + b * b) ** 0.5
            height = (c * c + d * d) ** 0.5
            if not width or not height:
                continue
            size = (
                min(info["width"], round(width / 72 * 300)),
                min(info["height"], round(height / 72 * 300)),
            )
            if xref in images:
                prev = images[xref][1]
                size = (max(prev[0], size[0]), max(prev[1], size[1]))
            images[xref] = (page.number, size, (info["width"], info["height"]))
    photo_hashes = set(photo_hashes)
    changed = 0
    replaced_pages = set()
    for xref, (number, size, original) in images.items():
        resize = min(original[0] / max(size[0], 1), original[1] / max(size[1], 1)) > 1.2
        # Soft masks / indexed graphics require extra handling: leave untouched.
        # Nonstandard sample depths or decode maps need a separate color path.
        if doc.xref_get_key(xref, "BitsPerComponent")[1] != "8":
            continue
        if doc.xref_get_key(xref, "Decode")[0] != "null":
            continue
        extracted = doc.extract_image(xref)
        if extracted.get("smask"):
            continue
        with Image.open(BytesIO(extracted["image"])) as im:
            if im.mode not in {"RGB", "L"}:
                continue
            pixel_hash = pixels(im)
            if seen is not None:
                seen.add(pixel_hash)
            photo = pixel_hash in photo_hashes
            if not photo:
                continue
            opaque = im.mode in {"RGB", "L"}
            # Suitable source JPEGs pass through: don't add a needless generation.
            jpeg = photo and opaque and (extracted.get("ext") != "jpeg" or resize)
            if not resize and not jpeg:
                continue
            if resize:
                im.thumbnail(size, Image.Resampling.LANCZOS)
            stream = BytesIO()
            if jpeg:
                # Pillow's optimized 4:4:4 encoder needs room for noisy images.
                ImageFile.MAXBLOCK = max(ImageFile.MAXBLOCK, im.width * im.height * 4)
                im.save(stream, format="JPEG", quality=90, subsampling=0, optimize=True)
            else:
                im.save(stream, format="PNG", optimize=True)
        # Do not inflate a compact original JPEG merely to lower its resolution.
        if len(stream.getvalue()) >= len(doc.xref_stream_raw(xref)):
            continue
        # Reuse the original PDF color interpretation (including ICC profiles).
        colorspace = doc.xref_get_key(xref, "ColorSpace")[1]
        doc[number].replace_image(xref, stream=stream.getvalue())
        doc.xref_set_key(xref, "ColorSpace", colorspace)
        changed += 1
        replaced_pages.add(number)
    if changed:
        # replace_image() inserts a temporary image name on the selected page.
        # The original draw operators still reference the old name (now updated
        # in place), but the temporary Resources entry keeps another stream live.
        # Remove names not painted before garbage collection and compression.
        for number in sorted(replaced_pages):
            doc[number].clean_contents(sanitize=True)
        output = doc.tobytes(garbage=4, deflate=True)
        if len(output) < path.stat().st_size:
            path.write_bytes(output)
    doc.close()
    return changed
