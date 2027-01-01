# /// script
# requires-python = "==3.15.*"
# dependencies = [
#   "budoux==0.11.0",
#   "pillow==13.0.0",
#   "pyyaml==6.0.5",
#   "resvg-py==0.6.0",
# ]
# ///
"""記事一覧用のサムネイルを生成する。単独で実行する場合は mise thumbnails。"""

import hashlib
import re
from functools import cache
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

import budoux
import resvg_py
import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "content/posts"
# Blowfishが「feature」で始まる画像を自動認識する。この名前は生成専用。
OUTPUT = "featured-rakublog.webp"
FONT_URL = (
    "https://raw.githubusercontent.com/google/fonts/b8f2790b12018153309b61335c4887ce939fde37/"
    "ofl/zenkakugothicnew/ZenKakuGothicNew-Black.ttf"
)
FONT_HASH = "795819a979184981842994d8f4eb9e14ce443d687bd5e731d6ca67ded8f92261"
PARSER = budoux.load_default_japanese_parser()


@cache
def font_path():
    # 開発環境とCIで同じフォントを使い、タイトルの折り返し位置をそろえる。
    path = ROOT / "resources/_gen/thumbnails/ZenKakuGothicNew-Black.ttf"
    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != FONT_HASH:
        with urlopen(FONT_URL, timeout=30) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != FONT_HASH:
            raise ValueError("フォントのハッシュ値が一致しません")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path


@cache
def logo_mask():
    # ヘッダーと同じSVGの輪郭を使う。
    path = ROOT / "assets/img/rakublog-logo.svg"
    data = resvg_py.svg_to_bytes(svg_path=str(path), width=320, height=330, skip_system_fonts=True)
    return Image.open(BytesIO(data)).getchannel("A").resize((160, 165), Image.Resampling.LANCZOS)


def wrap(chunks, font, max_lines):
    lines = [""]
    for chunk in chunks:
        if font.getlength(lines[-1] + chunk) <= 1024:
            lines[-1] += chunk
        elif len(lines) < max_lines and font.getlength(chunk.lstrip()) <= 1024:
            lines.append(chunk.lstrip())
        else:
            return None
    return [line.rstrip() for line in lines]


def layout(title):
    # 日本語の文節と英単語の境目を優先し、長いURLなどが収まらない場合だけ文字単位にする。
    phrases = [
        word for chunk in PARSER.parse(title) for word in re.split(r"(?<=\S)(?= [A-Za-z0-9])", chunk)
    ]
    for chunks in (phrases, title):
        for count, largest, smallest in [(2, 124, 84), (3, 108, 68), (4, 82, 46), (5, 64, 28)]:
            for size in range(largest, smallest - 1, -2):
                font = ImageFont.truetype(font_path(), size)
                if lines := wrap(chunks, font, count):
                    return font, lines
    raise ValueError(f"サムネイルに収まらないタイトルです: {title}")


def render(title):
    card = Image.new("RGB", (1200, 800), "white")
    draw = ImageDraw.Draw(card)
    burgundy = "#881337"
    ivory = "#fff2d7"
    footer_top = 570
    font, lines = layout(title)
    pitch = round(font.size * 1.36)
    top = font.getbbox(lines[0], anchor="ls")[1]
    bottom = (len(lines) - 1) * pitch + font.getbbox(lines[-1], anchor="ls")[3]
    baseline = round((footer_top - top - bottom) / 2)
    for i, line in enumerate(lines):
        draw.text((84, baseline + i * pitch), line, font=font, anchor="ls", fill="black")

    # えんじ色の帯の中央にラインとロゴをそろえる。
    draw.rectangle((0, footer_top, card.width, card.height), fill=burgundy)
    y = (footer_top + card.height) // 2
    draw.polygon([(0, y - 12), (748, y - 12), (739, y + 12), (0, y + 12)], fill=ivory)
    for x in (764, 802, 840):
        draw.polygon([(x, y - 12), (x + 23, y - 12), (x + 14, y + 12), (x - 9, y + 12)], fill=ivory)
    logo = logo_mask()
    draw.bitmap((953, y - logo.height // 2), logo, fill=ivory)
    stream = BytesIO()
    card.save(stream, format="WEBP", lossless=True, method=6)
    return stream.getvalue()


def needs_thumbnail(folder, params):
    if params.get("hidefeatureimage"):
        return False
    if image := params.get("featureimage"):
        return image == OUTPUT
    return not any(
        file.name != OUTPUT
        and file.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".svg", ".tiff", ".bmp"}
        and re.search("feature|cover|thumbnail", file.name, re.I)
        for file in folder.iterdir()
    )


def main():
    updated = 0
    for post in sorted(POSTS.rglob("index.md")):
        parts = re.split(r"^---[ \t]*$", post.read_text(encoding="utf-8"), maxsplit=2, flags=re.M)
        if len(parts) != 3 or parts[0].strip():
            raise ValueError(f"YAML形式のフロントマターが必要です: {post}")
        params = {k.lower(): v for k, v in yaml.safe_load(parts[1]).items()}
        output = post.with_name(OUTPUT)
        if not needs_thumbnail(post.parent, params):
            # 後から写真を追加したとき、Blowfishが以前の生成画像を拾わないようにする。
            if output.is_file():
                output.unlink()
                print("生成画像を削除:", output.relative_to(ROOT))
                updated += 1
            continue
        title = " ".join(str(params.get("title") or "").split())
        if not title:
            raise ValueError(f"記事のタイトルが必要です: {post}")
        data = render(title)
        if output.exists() and output.read_bytes() == data:
            continue
        output.write_bytes(data)
        print("生成:", output.relative_to(ROOT))
        updated += 1
    print(f"サムネイルを{updated}件更新しました")


if __name__ == "__main__":
    main()
