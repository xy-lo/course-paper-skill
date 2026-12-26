"""Build an editable example. Times are illustrative, not measurements."""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

p = Presentation()
p.slide_width, p.slide_height = Pt(936), Pt(350)
slide = p.slides.add_slide(p.slide_layouts[6])
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = RGBColor.from_string("FFFFFF")
group = slide.shapes.add_group_shape()
group.name = "执行顺序与目标任务完成时间（示意）"
g = group.shapes
ink = "253849"


def label(x, y, w, h, text, color=None, size=18, bold=False):
    coords = tuple(map(Pt, (x, y, w, h)))
    if color:
        shape = g.add_shape(MSO_SHAPE.RECTANGLE, *coords)
        for node in shape._element.xpath("./p:style"):
            shape._element.remove(node)
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor.from_string(color)
        shape.line.color.rgb = RGBColor.from_string(ink)
        shape.line.width = Pt(1)
    else:
        shape = g.add_textbox(*coords)
    shape.name = text
    f = shape.text_frame
    f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
    f.auto_size, f.word_wrap = MSO_AUTO_SIZE.NONE, False
    f.vertical_anchor = MSO_ANCHOR.MIDDLE
    para = f.paragraphs[0]
    para.alignment = PP_ALIGN.CENTER
    run = para.add_run()
    run.text = text
    run.font.name, run.font.size, run.font.bold = "Times New Roman", Pt(size), bold
    run.font.color.rgb = RGBColor.from_string(ink)
    east = OxmlElement("a:ea")
    east.set("typeface", "SimSun")
    run._r.get_or_add_rPr().append(east)


def x(t):
    return 170 + 90 * t


label(10, 3, 150, 34, "时间（示意）")
for t in range(9):
    label(x(t) - 18, 3, 36, 34, str(t))
    line = g.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x(t)), Pt(38), Pt(x(t)), Pt(290))
    for node in line._element.xpath("./p:style"):
        line._element.remove(node)
    line.line.width = Pt(0.8)
    line.line.color.rgb = RGBColor.from_string("BDC7D1")
duration = {"A": 2, "B": 3}
for order, top in [("BA", 43), ("AB", 177)]:
    label(5, top, 160, 44, "先 " + order[0] + " 后 " + order[1], bold=True)
    label(5, top + 49, 160, 44, "外部操作")
    now = 0
    for job in order:
        label(x(now), top, 90 * duration[job], 44, "请求 " + job,
              "CFE5F7" if job == "A" else "ECEFF3", bold=True)
        now += duration[job]
        if job == "A":
            label(x(now), top + 49, 270, 44, f"A 触发，时刻 {now+3} 完成", "F9E4D2")
label(8, 299, 920, 42, "请求 A 的耗时相同。优先执行 A，外部操作可与 B 重叠，目标任务提前 3 个时间单位完成。", size=17)
with Path(sys.argv[1] if len(sys.argv) > 1 else "example.pptx").open("xb") as out:
    p.save(out)
