"""Build a local, single-image viewer for a finished personal IP brand delivery."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import struct
from urllib.parse import quote


FILES = (
    "01_IP品牌近景封面.png", "02_IP特征说明.png", "03_IP标准三视图.png",
    "04_IP五种画风与材质延展.png", "05_IP标准配色.png", "06-A_个人IP_LOGO.png",
    "06-B_个人IP_LOGO背景.png", "07_IP表情设定.png", "08-1_大字强对比型.png",
    "08-2_生活拼贴Vlog型.png", "08-3_深色聚焦型.png", "08-4_清爽知识笔记型.png",
    "08-5_教程演示对照型.png", "08-6_网格数字步骤型.png",
)


def text_field(record, key):
    value = record[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} 需要填写实际内容")
    return escape(value.strip())


def png_size(path):
    with path.open("rb") as stream:
        header = stream.read(24)
    if len(header) != 24 or header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        raise ValueError(f"{path.name} 缺少 PNG 文件头")
    width, height = struct.unpack(">II", header[16:24])
    if not width or not height:
        raise ValueError(f"{path.name} 尺寸无效")
    return width, height


def palette_html(colors):
    if not isinstance(colors, list) or not colors:
        raise ValueError("请提供原图标准色与实际使用的应用色")
    rows = []
    groups = set()
    for color in colors:
        group = text_field(color, "group")
        if group not in {"标准色", "应用色"}:
            raise ValueError(f"未知色组 {group}")
        groups.add(group)
        name = text_field(color, "name")
        code = text_field(color, "hex").upper()
        if not re.fullmatch(r"#[0-9A-F]{6}", code):
            raise ValueError(f"{name} 的 HEX 无效")
        rgb = ", ".join(str(int(code[i:i + 2], 16)) for i in (1, 3, 5))
        rows.append(f'<li><i style="background:{code}"></i><span>{group} · {name}'
                    f'<br><code>{code} · RGB {rgb}</code></span></li>')
    if groups != {"标准色", "应用色"}:
        raise ValueError("色值清单缺少标准色或应用色")
    return '<h3>用色清单</h3><ul class="palette">' + "".join(rows) + "</ul>"


def image_page(directory, index, filename, notes, palette):
    link = quote(filename)
    width, height = png_size(directory / filename)
    title = escape(Path(filename).stem.replace("_", " · ", 1))
    design = text_field(notes, "design")
    method = text_field(notes, "method")
    prompts = notes["prompts"]
    if not isinstance(prompts, list) or any(not isinstance(p, str) or not p.strip() for p in prompts):
        raise ValueError(f"{filename} 的 prompts 应为实际提示词列表")
    prompt_html = "".join(f"<pre>{escape(p)}</pre>" for p in prompts)
    if not prompts:
        prompt_html = "<p>本页通过下列制作步骤完成，无独立生图提示词。</p>"
    return f"""<article id="p{index}">
    <h2>{title}</h2>
    <a class="picture" href="{link}" aria-label="查看原尺寸，{title}">
      <img src="{link}" alt="{title}" width="{width}" height="{height}">
    </a>
    <div class="actions"><span>{width} × {height} px · PNG</span>
      <a href="{link}">打开原图</a><a href="{link}" download>保存 PNG</a></div>
    <p>{design}</p>
    <details><summary>提示词与制作方式</summary>{prompt_html}<p class="method">{method}</p></details>
    {palette if filename == FILES[4] else ""}
    </article>"""


def build(directory, manifest):
    records = manifest["images"]
    if set(records) != set(FILES):
        missing = sorted(set(FILES) - set(records))
        extra = sorted(set(records) - set(FILES))
        raise ValueError(f"图目与交付清单不符。缺少 {missing}，多出 {extra}")
    palette = palette_html(manifest["colors"])
    pages, options = [], []
    for index, filename in enumerate(FILES, start=1):
        pages.append(image_page(directory, index, filename, records[filename], palette))
        title = escape(Path(filename).stem.replace("_", " · ", 1))
        options.append(f'<option value="p{index}">{title}</option>')
    template = Path(__file__).resolve().parents[1] / "assets" / "gallery.html"
    html = template.read_text(encoding="utf-8").replace("<!--OPTIONS-->", "\n".join(options))
    html = html.replace("<!--PAGES-->", "\n".join(pages))
    destination = directory / "品牌视觉看图册.html"
    destination.write_text(html, encoding="utf-8")
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="存有十四张成品 PNG 的目录")
    parser.add_argument("manifest", type=Path, help="制作记录 JSON")
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
        print(build(args.directory, data))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"看图册生成失败：{error}\n")
