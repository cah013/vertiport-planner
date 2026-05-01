from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
BASE_PPTX = ROOT / "Vertiport_Planner_Pitch_Deck_v2.pptx"
OUTPUT_PPTX = ROOT / "Vertiport_Planner_Pitch_Deck_v3_SWOT_Analysis.pptx"
BG_IMAGE = ROOT / "assets" / "swot_slide_bg.png"


def rgb(hex_code: str) -> RGBColor:
    hex_code = hex_code.replace("#", "")
    return RGBColor(int(hex_code[0:2], 16), int(hex_code[2:4], 16), int(hex_code[4:6], 16))


def ensure_background(path: Path, size: tuple[int, int] = (2000, 1125)) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    width, height = size
    top = (241, 249, 255)
    bottom = (187, 213, 235)

    base = Image.new("RGBA", size, (255, 255, 255, 255))
    px = base.load()
    for y in range(height):
        t = y / (height - 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)) + (255,)
        for x in range(width):
            px[x, y] = color

    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    draw.ellipse((-120, height - 420, 680, height + 220), fill=(255, 255, 255, 90))
    draw.ellipse((width - 780, -180, width + 80, 520), fill=(255, 255, 255, 70))
    draw.ellipse((width * 0.54, height * 0.34, width * 0.92, height * 0.98), fill=(213, 232, 248, 72))
    draw.pieslice((-120, height - 260, width + 140, height + 260), 180, 360, fill=(153, 190, 219, 78))
    draw.pieslice((120, height - 190, width + 220, height + 330), 180, 360, fill=(204, 226, 242, 90))

    # Fine line accents to echo the light technical style in the reference.
    accent = Image.new("RGBA", size, (0, 0, 0, 0))
    a = ImageDraw.Draw(accent)
    a.arc((width - 600, 120, width - 240, 480), 210, 25, fill=(122, 177, 223, 70), width=4)
    a.arc((110, height - 450, 520, height - 70), 205, 10, fill=(122, 177, 223, 55), width=3)
    accent = accent.filter(ImageFilter.GaussianBlur(0.5))

    base = Image.alpha_composite(base, overlay.filter(ImageFilter.GaussianBlur(26)))
    base = Image.alpha_composite(base, accent)
    base.save(path)


def add_textbox(slide, x, y, w, h, text, font_name="Aptos", font_size=12, color="0D2B45",
                bold=False, italic=False, align=PP_ALIGN.LEFT, margin=0.0, line_spacing=1.15):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)

    first = True
    for raw_line in text.split("\n"):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.text = raw_line
        p.alignment = align
        p.line_spacing = line_spacing
        if p.runs:
            run = p.runs[0]
        else:
            run = p.add_run()
            run.text = raw_line
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = rgb(color)
    return box


def set_shape_fill(shape, color: str, transparency: float = 0.0) -> None:
    fill = shape.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)
    fill.transparency = transparency


def set_shape_line(shape, color: str | None = None, width_pt: float = 1.0, transparency: float = 0.0) -> None:
    line = shape.line
    if color is None:
        line.fill.background()
        return
    line.color.rgb = rgb(color)
    line.width = Pt(width_pt)
    line.transparency = transparency


def add_card(slide, x, y, w, h):
    shadow = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, x + Inches(0.05), y + Inches(0.06), w, h
    )
    set_shape_fill(shadow, "9AB9D7", transparency=0.72)
    set_shape_line(shadow, None)

    card = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, x, y, w, h)
    set_shape_fill(card, "F8FCFF", transparency=0.03)
    set_shape_line(card, "C7DCF1", width_pt=1.1)
    return card


def add_badge(slide, x, y, label: str, fill_color: str, line_color: str) -> None:
    badge = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, Inches(0.34), Inches(0.34))
    set_shape_fill(badge, fill_color)
    set_shape_line(badge, line_color, width_pt=1.1)
    add_textbox(
        slide,
        x,
        y + Inches(0.005),
        Inches(0.34),
        Inches(0.30),
        label,
        font_size=10.5,
        color="0D2B45",
        bold=True,
        align=PP_ALIGN.CENTER,
    )


def add_divider(slide, x, y, w):
    divider = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, Inches(0.012))
    set_shape_fill(divider, "D6E6F5")
    set_shape_line(divider, None)


def add_section(slide, x, y, w, title, badge, badge_fill, badge_line, bullets):
    add_badge(slide, x, y, badge, badge_fill, badge_line)
    add_textbox(
        slide,
        x + Inches(0.44),
        y - Inches(0.005),
        w - Inches(0.44),
        Inches(0.28),
        title,
        font_size=15,
        color="0D2B45",
        bold=True,
    )
    bullet_text = "\n".join([f"• {item}" for item in bullets])
    add_textbox(
        slide,
        x,
        y + Inches(0.43),
        w,
        Inches(0.98),
        bullet_text,
        font_size=9.2,
        color="23394D",
        line_spacing=1.08,
    )


def build_slide():
    ensure_background(BG_IMAGE)

    prs = Presentation(BASE_PPTX)
    slide = prs.slides.add_slide(prs.slide_layouts[0])

    slide_width = prs.slide_width
    slide_height = prs.slide_height

    slide.shapes.add_picture(str(BG_IMAGE), 0, 0, width=slide_width, height=slide_height)

    # Title block
    add_textbox(
        slide,
        Inches(0.55),
        Inches(0.24),
        Inches(3.2),
        Inches(0.22),
        "STRATEGIC POSITIONING",
        font_size=10.5,
        color="6B849A",
        bold=True,
    )
    add_textbox(
        slide,
        Inches(0.55),
        Inches(0.43),
        Inches(5.6),
        Inches(0.38),
        "SWOT Analysis — Vertiport Planner",
        font_size=23,
        color="1F2937",
        bold=True,
    )
    add_textbox(
        slide,
        Inches(0.55),
        Inches(0.79),
        Inches(6.7),
        Inches(0.28),
        "Vertiport Planner sits in the early-stage decision layer between raw GIS analysis and operational management.",
        font_size=11.2,
        color="34495E",
    )
    add_textbox(
        slide,
        Inches(8.12),
        Inches(0.46),
        Inches(1.25),
        Inches(0.16),
        "VERTIPORT PLANNER",
        font_size=8.5,
        color="7B94A7",
        bold=True,
        align=PP_ALIGN.RIGHT,
    )

    # Main cards
    left_x, right_x = Inches(0.48), Inches(5.32)
    card_y = Inches(1.28)
    card_w, card_h = Inches(4.18), Inches(3.24)
    add_card(slide, left_x, card_y, card_w, card_h)
    add_card(slide, right_x, card_y, card_w, card_h)

    add_divider(slide, left_x + Inches(0.30), card_y + Inches(1.55), card_w - Inches(0.60))
    add_divider(slide, right_x + Inches(0.30), card_y + Inches(1.55), card_w - Inches(0.60))

    left_inner_x = left_x + Inches(0.28)
    right_inner_x = right_x + Inches(0.28)
    inner_w = Inches(3.62)

    add_section(
        slide,
        left_inner_x,
        card_y + Inches(0.24),
        inner_w,
        "Strengths",
        "S",
        "E6F4FF",
        "71AFE6",
        [
            "Owns the early-stage vertiport planning gap",
            "Unifies screening, feasibility and planning",
            "Localized for Shenzhen / GBA decision contexts",
            "More usable than raw GIS workflows",
        ],
    )
    add_section(
        slide,
        left_inner_x,
        card_y + Inches(1.80),
        inner_w,
        "Weaknesses",
        "W",
        "EEF5FF",
        "94B3D1",
        [
            "Broad scope raises product complexity",
            "Approval feasibility is hard to model precisely",
            "Dependent on external data and policy refreshes",
            "Less mature than GIS or operations incumbents",
        ],
    )
    add_section(
        slide,
        right_inner_x,
        card_y + Inches(0.24),
        inner_w,
        "Opportunities",
        "O",
        "EAF8FF",
        "79BFE8",
        [
            "White space between GIS, consulting and operations",
            "Demand for faster, repeatable site screening",
            "Low-altitude policy and infrastructure momentum",
            "Strong niche in localized CAAC / GBA support",
        ],
    )
    add_section(
        slide,
        right_inner_x,
        card_y + Inches(1.80),
        inner_w,
        "Threats",
        "T",
        "F2F6FB",
        "A8B8CA",
        [
            "Large platforms can move into vertiport planning",
            "Standards and regulations are still moving",
            "Buyers may stay with consultants or GIS workflows",
            "Slower eVTOL adoption may delay demand",
        ],
    )

    # Bottom takeaway banner
    banner_shadow = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(0.82) + Inches(0.05),
        Inches(4.73) + Inches(0.05),
        Inches(8.36),
        Inches(0.67),
    )
    set_shape_fill(banner_shadow, "99B9D6", transparency=0.76)
    set_shape_line(banner_shadow, None)

    banner = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(0.82),
        Inches(4.73),
        Inches(8.36),
        Inches(0.67),
    )
    set_shape_fill(banner, "EAF4FF")
    set_shape_line(banner, "D1E4F7", width_pt=1.0)

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.94), Inches(4.86), Inches(0.08), Inches(0.40))
    set_shape_fill(accent, "1E88E5")
    set_shape_line(accent, None)

    add_textbox(
        slide,
        Inches(1.14),
        Inches(4.81),
        Inches(1.25),
        Inches(0.16),
        "BOTTOM TAKEAWAY",
        font_size=9.5,
        color="6A8398",
        bold=True,
    )

    takeaway = slide.shapes.add_textbox(Inches(1.14), Inches(5.00), Inches(7.82), Inches(0.22))
    tf = takeaway.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.line_spacing = 1.0

    run1 = p.add_run()
    run1.text = "Own the "
    run1.font.name = "Aptos"
    run1.font.size = Pt(13.5)
    run1.font.color.rgb = rgb("1F2937")
    run1.font.bold = True

    run2 = p.add_run()
    run2.text = '"should we build here?" '
    run2.font.name = "Aptos"
    run2.font.size = Pt(13.5)
    run2.font.color.rgb = rgb("1E88E5")
    run2.font.bold = True

    run3 = p.add_run()
    run3.text = "decision layer between GIS analysis and operational management."
    run3.font.name = "Aptos"
    run3.font.size = Pt(13.5)
    run3.font.color.rgb = rgb("1F2937")
    run3.font.bold = True

    prs.save(OUTPUT_PPTX)

    reopened = Presentation(OUTPUT_PPTX)
    assert len(reopened.slides) == len(prs.slides)
    last_slide_text = " ".join(shape.text for shape in reopened.slides[-1].shapes if hasattr(shape, "text"))
    assert "SWOT Analysis" in last_slide_text
    assert "BOTTOM TAKEAWAY" in last_slide_text
    print(f"Saved {OUTPUT_PPTX}")
    print(f"Slides: {len(reopened.slides)}")


if __name__ == "__main__":
    build_slide()
