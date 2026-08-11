from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "作业材料" / "转录结果.md"
TARGET = ROOT / "作业材料" / "02-转录结果截图.png"


def main() -> None:
    text = SOURCE.read_text(encoding="utf-8")
    font_path = Path(r"C:\Windows\Fonts\msyh.ttc")
    title_font = ImageFont.truetype(str(font_path), 30)
    body_font = ImageFont.truetype(str(font_path), 22)

    lines = []
    for paragraph in text.splitlines():
        if not paragraph.strip():
            lines.append("")
            continue
        lines.extend(wrap(paragraph, width=54, break_long_words=True))
        if len(lines) >= 30:
            break

    image = Image.new("RGB", (1200, 1500), "#f7f7f5")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((45, 35, 1155, 1465), radius=18, fill="white", outline="#d9d9d6", width=2)
    draw.text((85, 75), "转录结果.md", font=title_font, fill="#222222")
    draw.text((85, 125), "手册示例音频 · faster-whisper base · 无时间戳", font=body_font, fill="#777777")

    y = 180
    for line in lines:
        draw.text((85, y), line, font=body_font, fill="#2d2d2d")
        y += 39
        if y > 1410:
            break

    image.save(TARGET)
    print(TARGET)


if __name__ == "__main__":
    main()
