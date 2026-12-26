# 制作、导出与排错

在技能目录运行示例命令，把项目路径改成实际工作目录。脚本不请求网络，不会改写输入。仅在需要运行脚本且缺少依赖时安装。建议 Python 3.10 或更新版本。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/example.py example.pptx
python scripts/inspect_office.py example.pptx
```

在 PowerPoint 中打开并导出 PDF。也可用 LibreOffice 批量渲染。先确认环境中有目标字体。Office 和 LibreOffice 的字形、上下标与位置可能不同。

```sh
soffice --headless --convert-to pdf example.pptx
python scripts/export.py example.pdf output --width-cm 16.4 --dpi 600
```

输出目录需为新路径。仅传入白底、每页一张图的 PDF。带页眉、页码、注释或底色的整篇论文不适用。裁边以非白像素为界，保留约 0.6% 宽度的边距。用 `--width-cm` 指定实际插图宽度，栏宽改变后重跑。

| 文件 | 用法与边界 |
|---|---|
| 原生 PPTX | 用于编辑源图，保留可编辑文本、连线和逻辑分组。 |
| preview.pdf | 按指定宽度输出，每页高度随图调整。原文件的照片仍是位图。 |
| fig-01.svg 等 | 文字轮廓化，通过 Word 的“插入图片”使用。简单横竖虚线拆为短线，复杂曲线仍应检查。无法修复源 PDF 已经发生的错位或缺字。 |
| fig-01.png 等 | 按指定宽度、分辨率输出。16.4 cm、600 dpi 约为 3874 像素宽。照片原本缺少的细节无法通过提高导出分辨率恢复。 |
| word-copy.pptx | 每页一张已裁边 PNG。选中图片对象复制，勿复制整张幻灯片。 |
| report.json | 每图列出源 PDF 最小文字字号、折算印刷字号、宽度固定时的高度和 SVG 复渲染差异。文字已转曲或为位图时，字号可能为空。 |

`svg_mean_difference` 为 SVG 和 PDF 按同一大小复渲染后，RGB 三通道中最大的平均绝对差，范围 0–255。用于挑出需要目视比较的图，不能证明版式正确。页面有复杂透明度、裁剪、阴影或渐变时，重点检查边缘和叠放。PDF 生成器可能保留裁剪区域外的内容，公开分享前应从干净母版导出。

## 文字向右溢出

```sh
python scripts/inspect_office.py figures.pptx paper.docx --threshold 12
```

1. 按图内短语或文稿关系核对 SVG 对应的图号。文件名 image10.svg 不代表第十幅图。工具按幻灯片显示顺序报告显式字号及上下标数量，对 SVG 只列明示字号，未解析主题继承、样式表或缩放矩阵。阈值只是筛查线索，不能证明 Office 存在固定的最小字宽。
2. 如果源 PPT 就越界，先检查混排空格、段落边距、自动缩小、字体回退和分组坐标。避免逐字框。若只有粘贴后变形，核对导出字体、下标、字宽和文本锚点。记录出现问题的 Office 版本和粘贴方式。
3. 能改源图时，同步放大画布、字号与几何尺寸，避免只拖拽分组外框。若正文能读而角标太小，单独放大角标并留出宽度。若导出 PDF 正常，首选轮廓 SVG。仍不稳定时使用 PNG。
4. 在最终栏宽查看最密一行和最细线条。能使用目标 Word 时，插入、保存、重开、导出 PDF 后再检查。只在其他程序渲染过就报告实际验证范围。
