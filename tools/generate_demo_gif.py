from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "docs" / "media"
OUTPUT = MEDIA / "order-recovery-agent-mesh.gif"
SIZE = (1240, 860)
PANEL_SIZE = (580, 750)

SCENES = [
    ("policy-exception.png", "01  POLICY EXCEPTION", "Expedited replacement recommended", "A2A delegation · 4 MCP calls · Human approval"),
    ("standard-replacement.png", "02  STANDARD REPLACEMENT", "Standard replacement approved", "Deterministic tools · Risk 10/100 · No approval"),
    ("manual-review.png", "03  MANUAL REVIEW", "Route to specialist review", "Repeated claims · No inventory · Risk 100/100"),
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def compose(path: Path, eyebrow: str, headline: str, detail: str, progress: float) -> Image.Image:
    source = Image.open(path).convert("RGB")
    top_crop_height = 765
    decision_crop_height = 1000
    top = ImageOps.fit(source.crop((0, 0, source.width, min(top_crop_height, source.height))), PANEL_SIZE, method=Image.Resampling.LANCZOS)
    decision_start = max(0, source.height - decision_crop_height)
    decision = ImageOps.fit(source.crop((0, decision_start, source.width, source.height)), PANEL_SIZE, method=Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", SIZE, "#0f1f18")
    draw = ImageDraw.Draw(canvas)
    draw.text((28, 15), eyebrow, font=font(17, True), fill="#f2c94c")
    draw.text((28, 37), headline, font=font(19, True), fill="#ffffff")
    draw.rounded_rectangle((920, 18, 1210, 50), radius=5, fill="#173b2e")
    draw.text((944, 27), "TOOLS  ·  MCP  ·  A2A", font=font(12, True), fill="#b9dfce")

    panel_y = 72
    canvas.paste(top, (28, panel_y))
    canvas.paste(decision, (632, panel_y))
    draw.rounded_rectangle((27, 822, 1212, 846), radius=6, fill="#f7faf6")
    draw.text((45, 827), detail, font=font(12, True), fill="#176b4d")

    track_right = 1212
    marker_x = round(28 + (track_right - 28) * progress)
    draw.line((28, 64, track_right, 64), fill="#29483b", width=3)
    draw.line((28, 64, marker_x, 64), fill="#f2c94c", width=4)
    return canvas


def create_gif() -> None:
    scenes = [compose(MEDIA / path, eyebrow, headline, detail, index / (len(SCENES) - 1)) for index, (path, eyebrow, headline, detail) in enumerate(SCENES)]
    frames: list[Image.Image] = []

    for scene_index, scene in enumerate(scenes):
        if scene_index:
            previous = scenes[scene_index - 1]
            for step in range(1, 7):
                blend = step / 7
                frames.append(Image.blend(previous, scene, blend))
        frames.extend([scene.copy() for _ in range(22)])

    quantized = [frame.quantize(colors=192, method=Image.Quantize.MEDIANCUT) for frame in frames]
    quantized[0].save(
        OUTPUT,
        save_all=True,
        append_images=quantized[1:],
        duration=90,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"Created {OUTPUT} ({len(frames)} frames, {OUTPUT.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    create_gif()
