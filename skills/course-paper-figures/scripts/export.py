"""Export one figure per PDF page to Word-ready files. No Office automation."""
import argparse
import json
import math
import re
from pathlib import Path

import fitz
from lxml import etree as ET
from PIL import Image, ImageChops, ImageStat
from pptx import Presentation
from pptx.util import Cm


def raster(page, scale=1):
    pm = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    return Image.frombytes("RGB", (pm.width, pm.height), pm.samples)


def segments(root):
    # Some readers ignore stroke-dasharray. Expand simple orthogonal guides.
    for node in root.xpath(".//*[@stroke-dasharray]"):
        a = node.attrib
        match = re.fullmatch(r"M([-\d.]+) ([-\d.]+)([HV])([-\d.]+)", a.get("d", ""))
        if not match or "stroke-dashoffset" in a or a.get("fill") != "none":
            continue
        pattern = list(map(float, re.split(r"[, ]+", a["stroke-dasharray"].strip())))
        if len(pattern) != 2 or min(pattern) <= 0:
            continue
        x, y, axis, end = match.groups()
        start = float(x if axis == "H" else y)
        delta = float(end) - start
        period = sum(pattern)
        count = math.ceil(abs(delta) / period)
        if count > 10000:
            continue
        paths = []
        for i in range(count):
            u = start + math.copysign(i * period, delta)
            v = start + math.copysign(min(i * period + pattern[0], abs(delta)), delta)
            paths.append(f"M{u} {y}H{v}" if axis == "H" else f"M{x} {u}V{v}")
        a["d"] = "".join(paths)
        del a["stroke-dasharray"]


def outline(page, width_cm, rect):
    root = ET.fromstring(page.get_svg_image(text_as_path=True).encode())
    root.set("viewBox", f"{rect.x0} {rect.y0} {rect.width} {rect.height}")
    # Expand glyph references. Retain clip paths and embedded photographs.
    paths = {el.get("id"): el for el in root.xpath(".//*[local-name()='defs']/*[local-name()='path'][@id]")}
    href = "{http://www.w3.org/1999/xlink}href"
    for use in root.xpath(".//*[local-name()='use']"):
        ref = use.get(href, "").lstrip("#")
        if ref not in paths or set(paths[ref].attrib) - {"d", "id"}:
            continue
        if "x" in use.attrib or "y" in use.attrib:
            continue
        use.tag = "{http://www.w3.org/2000/svg}path"
        use.attrib.pop(href)
        use.attrib.pop("data-text", None)
        use.set("d", paths[ref].get("d", ""))
    segments(root)
    if root.xpath(".//*[local-name()='text' or local-name()='tspan']"):
        raise ValueError("SVG 仍含文本，请检查源 PDF")
    root.set("width", f"{width_cm*10:.4f}mm")
    root.set("height", f"{width_cm*10*rect.height/rect.width:.4f}mm")
    return ET.tostring(root, encoding="utf-8")


def export(source, folder, width, dpi):
    folder.mkdir(parents=True, exist_ok=False)
    copy = Presentation()
    cropped = fitz.open()
    report = []
    with fitz.open(source, filetype="pdf") as doc:
        for i, page in enumerate(doc, 1):
            if page.rotation:
                page.remove_rotation()
            scale = min(2, 3000 / max(page.rect.width, page.rect.height))
            bounds = ImageChops.invert(raster(page, scale)).getbbox()
            if not bounds:
                raise ValueError(f"第 {i} 页为空白，请检查。")
            rect = fitz.Rect([v / scale for v in bounds])
            pad = rect.width * .006
            rect = (rect + (-pad, -pad, pad, pad)) & page.rect
            w = width * 72 / 2.54
            h = w * rect.height / rect.width
            target = cropped.new_page(width=w, height=h)
            target.show_pdf_page(target.rect, doc, i-1, clip=rect)
            name = f"fig-{i:02}"
            target.get_pixmap(dpi=dpi).save(folder / (name + ".png"))
            svg = outline(page, width, rect)
            (folder / (name + ".svg")).write_bytes(svg)
            with fitz.open(stream=svg, filetype="svg") as check:
                reference = raster(target, 2)
                actual = raster(check[0], 2).resize(reference.size)
                difference = max(ImageStat.Stat(ImageChops.difference(reference, actual)).mean)
            sizes = [s["size"] for b in page.get_text("dict", flags=0)["blocks"]
                     for line in b.get("lines", []) for s in line["spans"] if s["text"].strip()]
            report.append(dict(figure=name, min_source_pt=round(min(sizes), 2) if sizes else None,
                               min_print_pt=round(min(sizes)*w/rect.width, 2) if sizes else None,
                               svg_mean_difference=round(difference, 2),
                               height_cm=round(width*h/w, 4)))
    cropped.save(folder / "preview.pdf", garbage=4, deflate=True)
    cropped.close()
    copy.slide_width = Cm(width + .2)
    copy.slide_height = Cm(max(2.54, max(row["height_cm"] for row in report) + .2))
    for row in report:
        slide = copy.slides.add_slide(copy.slide_layouts[6])
        height = Cm(row["height_cm"])
        slide.shapes.add_picture(str(folder / (row["figure"] + ".png")), Cm(.1),
                                 (copy.slide_height-height)//2, Cm(width), height)
    copy.save(folder / "word-copy.pptx")
    (folder / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"已导出 {len(report)} 图。请对照 preview.pdf 检查 SVG 和印刷字号。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("out", type=Path, help="新建输出目录")
    parser.add_argument("--width-cm", type=float, default=16.4)
    parser.add_argument("--dpi", type=int, default=600)
    args = parser.parse_args()
    if not 2.54 <= args.width_cm <= 140 or not 72 <= args.dpi <= 1200:
        parser.error("请检查插入宽度和分辨率。")
    export(args.pdf, args.out, args.width_cm, args.dpi)
