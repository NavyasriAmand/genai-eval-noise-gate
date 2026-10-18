"""Generate evidence chart and wallpaper-composited glassmorphic social preview."""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def _glass_panel(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    tint_rgba: tuple[int, int, int, int],
    border_rgba: tuple[int, int, int, int],
    blur_radius: int = 18,
) -> None:
    x0, y0, x1, y1 = box
    crop = canvas.crop(box).filter(ImageFilter.GaussianBlur(blur_radius))
    tint = Image.new("RGBA", (x1 - x0, y1 - y0), tint_rgba)
    frosted = Image.alpha_composite(crop.convert("RGBA"), tint)
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, x1 - x0, y1 - y0), radius=radius, fill=255)
    canvas.paste(frosted, (x0, y0), mask)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rounded_rectangle(box, radius=radius, outline=border_rgba, width=2)


def build_chart(m: dict) -> None:
    out = ROOT / "docs" / "evidence" / "eval_noise_gate_overview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.7), dpi=160)
    fig.patch.set_facecolor("#F9F7FD")
    for ax in (ax1, ax2):
        ax.set_facecolor("#FFFFFF")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    names = [s["slice_name"].replace("_", "\n") for s in m["slices"]]
    imps = [s["improvements"] for s in m["slices"]]
    regs = [s["regressions"] for s in m["slices"]]
    x = range(len(names))
    w = 0.36
    ax1.bar([i - w / 2 for i in x], imps, width=w, color="#86BADA", label="Fail->Pass (Gain)")
    ax1.bar([i + w / 2 for i in x], regs, width=w, color="#DBAAD7", label="Pass->Fail (Regress)")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(names, fontsize=8.5)
    ax1.set_ylabel("Item Count")
    ax1.set_title("Paired Slice Flip Asymmetry", fontsize=11, fontweight="bold")
    ax1.legend(frameon=False, fontsize=8.5)

    mdes = [f"{r['mde_pct']}%" for r in m["power_curve"]]
    ns = [r["required_n"] for r in m["power_curve"]]
    bars = ax2.bar(mdes, ns, color="#9F99D1", edgecolor="#3E3868", width=0.52)
    for b, v in zip(bars, ns):
        ax2.text(b.get_x() + b.get_width() / 2, v + 120, str(v), ha="center", fontweight="bold")
    ax2.set_xlabel("Minimum Detectable Effect (MDE)")
    ax2.set_ylabel("Required Paired Eval Items (80% Power)")
    ax2.set_title("Statistical Power Frontier (alpha=0.05)", fontsize=11, fontweight="bold")
    fig.tight_layout(pad=2.0)
    fig.savefig(out, dpi=160)
    plt.close(fig)


def build_social_preview(m: dict) -> None:
    bg_path = ROOT / "docs" / "bg-prismatic-crystal.jpg"
    bg = Image.open(bg_path).convert("RGBA").resize((1280, 640), Image.Resampling.LANCZOS)
    scrim = Image.new("RGBA", (1280, 640), (38, 34, 62, 132))
    canvas = Image.alpha_composite(bg, scrim)

    _glass_panel(
        canvas,
        (54, 46, 1226, 594),
        radius=28,
        tint_rgba=(34, 30, 58, 152),
        border_rgba=(219, 170, 215, 138),
        blur_radius=20,
    )
    draw = ImageDraw.Draw(canvas, "RGBA")

    f_pill = _font("/usr/share/fonts/truetype/remy-style-packs/PlusJakartaSans-Bold.ttf", 15)
    f_title = _font("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 48)
    f_sub = _font("/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf", 22)
    f_lbl = _font("/usr/share/fonts/truetype/remy-style-packs/PlusJakartaSans-Bold.ttf", 14)
    f_val = _font("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 33)
    f_foot = _font("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 16)

    pill_text = "GENAI EVALUATION & RELEASE GATE"
    pill_w = int(draw.textbbox((0, 0), pill_text, font=f_pill)[2]) + 44
    draw.rounded_rectangle(
        (94, 84, 94 + pill_w, 120),
        radius=18,
        fill=(159, 153, 209, 86),
        outline=(255, 227, 179, 200),
        width=1,
    )
    draw.text((116, 93), pill_text, fill=(255, 252, 255, 255), font=f_pill)
    draw.text((94, 140), "genai-eval-noise-gate", fill=(255, 255, 255, 255), font=f_title)
    draw.text(
        (94, 204),
        "Paired McNemar significance, regression asymmetry, and LLM-as-a-Judge bias auditing.",
        fill=(238, 236, 250, 242),
        font=f_sub,
    )

    kpis = [
        ("NET ACCURACY DELTA", f"+{m['net_delta_pct']:.1f}%", (134, 186, 218, 255)),
        ("MCNEMAR CHI2", f"{m['mcnemar_stat']:.2f}", (219, 170, 215, 255)),
        ("JUDGE INFLATION", f"+{m['judge_inflation_pct']:.1f}%", (255, 227, 179, 255)),
        ("LINE COVERAGE", f"{m['coverage_line_pct']:.1f}%", (255, 255, 255, 255)),
    ]
    card_w, gap, start_x, y0, y1 = 256, 22, 94, 286, 456
    for i, (lbl, val, accent) in enumerate(kpis):
        x0 = start_x + i * (card_w + gap)
        x1 = x0 + card_w
        _glass_panel(
            canvas,
            (x0, y0, x1, y1),
            radius=20,
            tint_rgba=(255, 255, 255, 32),
            border_rgba=(219, 170, 215, 102),
            blur_radius=12,
        )
        d2 = ImageDraw.Draw(canvas, "RGBA")
        d2.rounded_rectangle((x0 + 20, y0 + 22, x0 + 62, y0 + 27), radius=3, fill=accent)
        d2.text((x0 + 20, y0 + 44), lbl, fill=(235, 232, 248, 235), font=f_lbl)
        d2.text((x0 + 20, y0 + 82), val, fill=(255, 255, 255, 255), font=f_val)

    d3 = ImageDraw.Draw(canvas, "RGBA")
    d3.line((94, 502, 1186, 502), fill=(255, 255, 255, 56), width=1)
    d3.text(
        (94, 526),
        "Navyasri Amand  |  Python 3.12 + SQLite  |  Zero Runtime Dependencies",
        fill=(242, 240, 252, 235),
        font=f_foot,
    )
    out = ROOT / "assets" / "social-preview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out, "PNG", optimize=True)


def main() -> None:
    m = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    build_chart(m)
    build_social_preview(m)
    print("Generated evidence chart and glassmorphic social preview.")


if __name__ == "__main__":
    main()
