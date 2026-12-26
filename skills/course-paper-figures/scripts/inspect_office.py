"""List explicit source sizes and small embedded SVG labels. Read-only."""
import argparse
import re
import zipfile
from xml.etree import ElementTree as ET

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"


def inspect(filename, threshold):
    with zipfile.ZipFile(filename) as z:
        names = z.namelist()
        if "ppt/presentation.xml" in names:
            root = ET.fromstring(z.read("ppt/presentation.xml"))
            rel = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
            paths = {r.get("Id"): r.get("Target") for r in rel}
            for i, slide in enumerate(root.iter(P + "sldId"), 1):
                name = paths[slide.get(R)]
                data = ET.fromstring(z.read(name.lstrip("/") if name.startswith("/") else "ppt/" + name))
                runs = list(data.iter(A + "rPr"))
                sizes = [int(r.get("sz")) / 100 for r in runs if r.get("sz")]
                shifts = sum(r.get("baseline", "0") != "0" for r in runs)
                print(f"第{i}页 形状 {len(list(data.iter(P+'sp')))} 图片 {len(list(data.iter(P+'pic')))}",
                      f"显式最小字号 {min(sizes) if sizes else '未知'} pt 上下标 {shifts}")
        for name in sorted(n for n in names if n.endswith(".svg")):
            root = ET.fromstring(z.read(name))
            small = []
            total = 0
            for el in root.iter():
                if el.tag.split("}")[-1] not in ("text", "tspan"):
                    continue
                total += 1
                match = re.search(r"font-size\s*:\s*([^;]+)", el.get("style", ""))
                size = (match[1] if match else el.get("font-size", "")).strip()
                if re.fullmatch(r"[0-9.]+(?:px|pt)?", size):
                    if float(size.rstrip("pxt")) < threshold:
                        small.append((size, "".join(el.itertext())[:16]))
            print(name, root.get("width"), root.get("height"), "文本元素", total,
                  "小字号元素", len(small), "样例", small[:4])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="+")
    parser.add_argument("--threshold", type=float, default=12)
    args = parser.parse_args()
    for file in args.file:
        inspect(file, args.threshold)
