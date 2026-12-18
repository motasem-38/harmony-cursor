"""Asset-derived previews and diagnostic overlays; never used as cursor inputs."""
import argparse
import json
import math
from pathlib import Path
from statistics import mean

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from render import ROOT, hotspot, image_for, load_manifest, render

BG = (22, 27, 41, 255)
FG = (244, 244, 235)
FONT = "/usr/share/fonts/rsms-inter-fonts/InterDisplay-Regular.ttf"
REFERENCE_BOXES = {
    "link": [708, 34, 884, 240], "grabbing": [1013, 85, 1174, 239], "grab": [1285, 32, 1469, 240],
    "pointer": [194, 363, 280, 447], "help": [488, 344, 593, 447], "text": [807, 357, 864, 447],
    "precision": [1082, 354, 1181, 448], "unavailable": [1385, 354, 1480, 447],
    "background": [189, 537, 308, 644], "busy": [487, 532, 596, 642], "progress": [783, 534, 887, 642],
    "wait": [1090, 535, 1176, 640], "move": [1371, 530, 1498, 646],
    "vertical-resize": [208, 721, 268, 831], "horizontal-resize": [479, 743, 605, 810],
    "nw-se-resize": [786, 722, 887, 825], "ne-sw-resize": [1080, 721, 1187, 825], "scroll": [1405, 722, 1467, 824]
}


def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.load_default(size=size)


def centered(draw, x, y, text, size, color=FG):
    draw.text((x, y), text, font=font(size), fill=color, anchor="mt")


def background(size, style):
    color = BG if style == "dark" else (248, 246, 240, 255)
    image = Image.new("RGBA", size, color)
    if style == "checker":
        draw = ImageDraw.Draw(image)
        for y in range(0, size[1], 12):
            for x in range(0, size[0], 12):
                draw.rectangle((x, y, x + 11, y + 11), fill=(170, 174, 183) if (x // 12 + y // 12) % 2 else (225, 226, 230))
    return image


def overview(roles):
    image = background((1600, 1460), "dark")
    draw = ImageDraw.Draw(image)
    draw.text((72, 42), "HARMONY CURSOR", font=font(54), fill=FG)
    draw.text((76, 110), "DARK EDITION  /  VECTOR-BUILT CURSOR ASSETS", font=font(20), fill=(132, 156, 179))
    by_id = {r["id"]: r for r in roles}
    for x, name in zip((360, 800, 1240), ("link", "grabbing", "grab")):
        role = by_id[name]
        image.alpha_composite(render(role, 220), (x - 110, 150))
        centered(draw, x, 370, role["label"], 26)
    draw.line((72, 425, 1528, 425), fill=(69, 82, 101), width=1)
    for index, role in enumerate([r for r in roles if r["reference"] and r["id"] not in ("link", "grabbing", "grab")]):
        x, y = 192 + index % 5 * 304, 452 + index // 5 * 178
        image.alpha_composite(image_for(role, 128), (x - 64, y))
        centered(draw, x, y + 126, role["label"].replace(" (hourglass)", ""), 24)
    draw.line((72, 1002, 1528, 1002), fill=(69, 82, 101), width=1)
    draw.text((76, 1020), "SUPPLEMENTAL SYSTEM ROLES", font=font(18), fill=(132, 156, 179))
    for index, role in enumerate([r for r in roles if not r["reference"]]):
        x, y = 248 + index % 4 * 368, 1060 + index // 4 * 142
        image.alpha_composite(render(role, 80), (x - 40, y))
        centered(draw, x, y + 84, role["label"], 20)
    draw.text((76, 1403), "14 NATIVE SIZES  ·  3 ANIMATED STATES  ·  WINDOWS / XCURSOR / MOUSECAPE", font=font(18), fill=(132, 156, 179))
    path = ROOT / "previews/overview/Harmony-Cursor-Preview.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(path)


def sheets(roles):
    folder = ROOT / "previews/actual-size"
    folder.mkdir(parents=True, exist_ok=True)
    sizes = [16, 20, 24, 28, 32, 36, 40, 48, 56]
    for style in ("dark", "light", "checker"):
        image = background((1170, 70 + len(roles) * 78), style)
        draw = ImageDraw.Draw(image)
        color = FG if style == "dark" else (45, 49, 59)
        for col, size in enumerate(sizes):
            centered(draw, 272 + col * 100, 20, f"{size}px", 16, color)
        for row, role in enumerate(roles):
            y = 70 + row * 78
            draw.text((18, y + 22), role["label"], font=font(16), fill=color)
            for col, size in enumerate(sizes):
                image.alpha_composite(image_for(role, size), (272 + col * 100 - size // 2, y + (70 - size) // 2))
        image.convert("RGB").save(folder / f"16-56-{style}.png")
    for size in (64, 72, 96, 128, 256):
        width, height = 5 * (size + 70), 6 * (size + 65)
        image = background((width, height), "checker")
        draw = ImageDraw.Draw(image)
        for index, role in enumerate(roles):
            x, y = (index % 5) * (size + 70) + 35, (index // 5) * (size + 65) + 8
            image.alpha_composite(image_for(role, size), (x, y))
            centered(draw, x + size // 2, y + size + 8, role["label"], 13, (30, 33, 39))
        image.convert("RGB").save(folder / f"{size}-checker.png")
    for role in roles:
        folder = ROOT / "previews/individual" / role["id"]
        folder.mkdir(parents=True, exist_ok=True)
        image_for(role, 256).save(folder / "transparent.png")
        for style in ("dark", "light", "checker"):
            image = background((288, 288), style)
            image.alpha_composite(image_for(role, 256), (16, 16))
            image.save(folder / f"{style}.png")
        image = background((288, 288), "checker")
        image.alpha_composite(image_for(role, 256), (16, 16))
        x, y = hotspot(role, 256)
        draw = ImageDraw.Draw(image)
        draw.line((x + 8, y + 16, x + 24, y + 16), fill=(255, 55, 100), width=1)
        draw.line((x + 16, y + 8, x + 16, y + 24), fill=(255, 55, 100), width=1)
        image.save(folder / "hotspot.png")
    folder = ROOT / "previews/animated"
    folder.mkdir(parents=True, exist_ok=True)
    for role in roles:
        if not role.get("animation"):
            continue
        frames = [image_for(role, 128, frame) for frame in range(role["animation"]["frames"])]
        frames[0].save(folder / f'{role["id"]}.png', save_all=True, append_images=frames[1:],
                       duration=50, loop=0, disposal=1, blend=0)
        opaque = []
        for frame in frames:
            image = background((128, 128), "dark")
            image.alpha_composite(frame)
            opaque.append(image.convert("RGB"))
        opaque[0].save(folder / f'{role["id"]}.gif', save_all=True, append_images=opaque[1:], duration=50,
                       loop=0, disposal=2)


def reference_mask(image, white_only=False):
    image = image.convert("RGB")
    values = []
    for r, g, b in image.getdata():
        white = min(r, g, b) > 170 and max(r, g, b) - min(r, g, b) < 55
        if white_only:
            values.append(255 if white else 0)
        else:
            # Board body sheen (RGB 25–40) and white↔body blends are ink; the navy
            # backdrop (b-r ≈ 19) is not.
            body = max(r, g, b) < 10 or (max(r, g, b) < 55 and b - r < 15)
            cyan = r < 90 and g > 130 and b > 160
            gray = min(r, g, b) > 55 and max(r, g, b) < 170
            values.append(255 if white or body or cyan or gray else 0)
    mask = Image.new("L", image.size)
    mask.putdata(values)
    return mask


def fit_mask(mask):
    bounds = mask.getbbox()
    if not bounds:
        return Image.new("L", (96, 96))
    crop = mask.crop(bounds)
    # Normalize both masks to the same length in BOTH directions: thumbnail() never
    # upscales, so a reference crop smaller than 88 px (the pointer) was compared 1:1
    # against the 88 px-normalized output — a ~13% linear scale bias in the metric.
    scale = 88 / max(crop.size)
    if scale != 1:
        crop = crop.resize((max(1, round(crop.width * scale)), max(1, round(crop.height * scale))),
                           Image.Resampling.LANCZOS)
    output = Image.new("L", (96, 96))
    output.paste(crop, ((96 - crop.width) // 2, (96 - crop.height) // 2))
    return output.point(lambda v: 255 if v >= 128 else 0)


def lab(rgb):
    linear = [v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4 for v in rgb]
    r, g, b = linear
    xyz = ((.4124564 * r + .3575761 * g + .1804375 * b) / .95047,
           .2126729 * r + .7151522 * g + .0721750 * b,
           (.0193339 * r + .1191920 * g + .9503041 * b) / 1.08883)
    x, y, z = [v ** (1 / 3) if v > (6 / 29) ** 3 else v / (3 * (6 / 29) ** 2) + 4 / 29 for v in xyz]
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def contour_distance(a, b):
    def distance_map(mask):
        w, h = mask.size
        distance = [0.0 if value else float("inf") for value in mask.getdata()]
        for direction in (1, -1):
            rows = range(h) if direction == 1 else range(h - 1, -1, -1)
            columns = range(w) if direction == 1 else range(w - 1, -1, -1)
            for y in rows:
                for x in columns:
                    index = y * w + x
                    for dx, dy, cost in ((-direction, 0, 1), (0, -direction, 1), (-direction, -direction, math.sqrt(2)), (direction, -direction, math.sqrt(2))):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h:
                            distance[index] = min(distance[index], distance[ny * w + nx] + cost)
        return distance
    da, db = distance_map(a), distance_map(b)
    return (mean(db[i] for i, value in enumerate(a.getdata()) if value)
            + mean(da[i] for i, value in enumerate(b.getdata()) if value)) / 2


def comparisons(roles, reference):
    with Image.open(reference) as original:
        original = original.convert("RGB")
    folder = ROOT / "previews/comparison"
    folder.mkdir(parents=True, exist_ok=True)
    samples = {"outline": [829, 400, 830, 401], "body": [240, 410, 241, 411],
               "accent": [1125, 568, 1138, 580], "secondary": [791, 579, 800, 598], "detail": [813, 160, 819, 185]}
    colors = {}
    for key, box in samples.items():
        pixels = list(original.crop(box).getdata())
        measured = tuple(round(mean(p[c] for p in pixels)) for c in range(3))
        token = load_manifest()["palette"][key]
        target = tuple(int(token[i:i + 2], 16) for i in (1, 3, 5))
        colors[key] = {"reference_box": box, "measured_rgb": measured, "chosen_token": token,
                       "delta_e_76": round(math.dist(lab(measured), lab(target)), 4),
                       "note": "D65 CIELAB distance from selected screenshot core, not recovery of the original palette."}
    (folder / "palette-measurements.json").write_text(json.dumps(colors, indent=2) + "\n")
    metrics = {}
    sheet = background((1200, 18 * 160 + 80), "dark")
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 20), "REFERENCE / VECTOR OUTPUT / CONTOUR OVERLAY (red=reference, cyan=output)", font=font(19), fill=FG)
    for row, role in enumerate([r for r in roles if r["reference"]]):
        crop = original.crop(REFERENCE_BOXES[role["id"]])
        out = image_for(role, 256)
        source_mask = out.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
        ref_mask = reference_mask(crop)
        a, b = fit_mask(ref_mask), fit_mask(source_mask)
        av = [v / 255 for v in a.getdata()]
        bv = [v / 255 for v in b.getdata()]
        intersection = sum(x and y for x, y in zip(av, bv))
        union = sum(x or y for x, y in zip(av, bv))
        ma, mb = mean(av), mean(bv)
        va = mean((x - ma) ** 2 for x in av)
        vb = mean((x - mb) ** 2 for x in bv)
        covariance = mean((x - ma) * (y - mb) for x, y in zip(av, bv))
        ssim = ((2 * ma * mb + .01 ** 2) * (2 * covariance + .03 ** 2)) / ((ma * ma + mb * mb + .01 ** 2) * (va + vb + .03 ** 2))
        ae = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(3)), a.filter(ImageFilter.MinFilter(3)))
        be = ImageChops.subtract(b.filter(ImageFilter.MaxFilter(3)), b.filter(ImageFilter.MinFilter(3)))
        overlay = Image.new("RGB", (96, 96), BG[:3])
        overlay.paste((255, 85, 105), mask=ae)
        overlay.paste((33, 202, 250), mask=be)
        ref_bounds, output_bounds = ref_mask.getbbox(), source_mask.getbbox()
        metrics[role["id"]] = {"silhouette_iou": round(intersection / union, 4), "global_binary_ssim": round(ssim, 4),
                                "symmetric_contour_chamfer_96px": round(contour_distance(ae, be), 4),
                                "reference_bounds_in_crop": ref_bounds, "output_bounds_at_256": output_bounds,
                                "note": "Thresholded screenshot comparison after independent uniform fit; not proof of visual approval."}
        y = 80 + row * 160
        draw.text((20, y + 20), role["label"], font=font(20), fill=FG)
        c = crop.copy()
        c.thumbnail((140, 140), Image.Resampling.LANCZOS)
        sheet.paste(c, (280 + (140 - c.width) // 2, y))
        o = out.copy()
        o.thumbnail((140, 140), Image.Resampling.LANCZOS)
        sheet.alpha_composite(o, (470, y))
        sheet.paste(overlay.resize((140, 140), Image.Resampling.NEAREST), (680, y))
        draw.text((855, y + 35), f'IoU {metrics[role["id"]]["silhouette_iou"]:.3f}\nSSIM {ssim:.3f}', font=font(18), fill=FG)
        overlay.resize((576, 576), Image.Resampling.NEAREST).save(folder / f'{role["id"]}-contour.png')
    sheet.convert("RGB").save(folder / "reference-vs-output.png")
    (folder / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    (folder / "reference-regions.json").write_text(json.dumps(REFERENCE_BOXES, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    roles = load_manifest()["cursors"]
    overview(roles)
    sheets(roles)
    if args.reference:
        comparisons(roles, args.reference)
