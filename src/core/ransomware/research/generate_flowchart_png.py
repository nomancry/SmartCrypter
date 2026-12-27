from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1400, 2100
bg = (255, 255, 255)
box_fill = (240, 240, 255)
box_outline = (40, 40, 120)
arrow_color = (40, 40, 40)

font_path = None
# Try to discover a system font
try:
    from pathlib import Path
    font_candidates = [
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/SegoeUI.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in font_candidates:
        if Path(p).exists():
            font_path = p
            break
except Exception:
    font_path = None

if font_path is None:
    # Fall back to default PIL font
    font = ImageFont.load_default()
else:
    font = ImageFont.truetype(font_path, 20)
    font_title = ImageFont.truetype(font_path, 28)

img = Image.new('RGB', (W, H), bg)
d = ImageDraw.Draw(img)

# Simple helper to draw boxes with text centered

def draw_box(x, y, w, h, text, title=False):
    d.rectangle([x, y, x + w, y + h], fill=box_fill, outline=box_outline)
    if title:
        f = font_title
    else:
        f = font
    # Wrap text into multiple lines
    lines = []
    words = text.split(' ')
    line = ''
    for w2 in words:
        if len(line + ' ' + w2) > 30:
            lines.append(line.strip())
            line = w2
        else:
            if line:
                line += ' ' + w2
            else:
                line = w2
    if line:
        lines.append(line)
    # Get total height
    tw = 0
    total_h = 0
    for l in lines:
        try:
            tw2, th2 = d.textsize(l, font=f)
        except Exception:
            try:
                tw2, th2 = f.getmask(l).size
            except Exception:
                tw2, th2 = (len(l) * 6, 12)
        if tw2 > tw:
            tw = tw2
        total_h += th2 + 4
    start_y = y + (h - total_h) // 2
    for l in lines:
        try:
            tw2, th2 = d.textsize(l, font=f)
        except Exception:
            try:
                tw2, th2 = f.getmask(l).size
            except Exception:
                tw2, th2 = (len(l) * 6, 12)
        d.text((x + (w - tw2) // 2, start_y), l, fill=(0, 0, 0), font=f)
        start_y += th2 + 4

# Draw a vertical flow
margin = 120
box_w = W - margin * 2
box_h = 80
x = margin
y = 60

steps = [
    ('START', True),
    ('Environment Check\n(11-layer anti-analysis)', False),
    ('BYOVD Deploy\n(RTCore64/DBUtil)', False),
    ('EDR Fingerprinting\n(AI Detection)', False),
    ('Evolution Engine\n(Mutation Apply)', False),
    ('Conditional Execution\n(EDR-Specific)', False),
    ('Target Selection\n(AI Prioritization)', False),
    ('Encryption Process\n(Hybrid AES/RSA)', False),
    ('Persistence\n(UEFI Bootkit)', False),
    ('Exfiltration\n(DNS AAAA Tunnel)', False),
    ('Cleanup\n(Anti-Forensic)', False),
    ('END', True),
]

# Draw main flow boxes and connectors
for label, is_title in steps:
    draw_box(x, y, box_w, box_h, label, title=is_title)
    # Draw arrow to next except for the last
    if label != 'END':
        # Arrow line
        d.line([(x + box_w // 2, y + box_h), (x + box_w // 2, y + box_h + 50)], fill=arrow_color, width=3)
        # Arrow head
        ahx = x + box_w // 2
        ahy = y + box_h + 50
        d.polygon([(ahx - 7, ahy - 10), (ahx + 7, ahy - 10), (ahx, ahy)], fill=arrow_color)
    y += box_h + 70

# Add the EDR branch conditions next to Conditional Execution
cond_y = 60 + (box_h + 70) * 5
branch_box_w = int((W - margin * 2 - 40) / 3)
branch_box_h = 70
branch_x = x

branches = ['CrowdStrike\n(Heaven\'s Gate)', 'SentinelOne\n(Kernel Mode)', 'Default\n(Normal Execution)']

for i, b in enumerate(branches):
    bx = margin + i * (branch_box_w + 20)
    by = cond_y + box_h + 20
    # Line from conditional execution center to branch
    cond_center_x = x + box_w // 2
    cond_center_y = cond_y + box_h
    d.line([(cond_center_x, cond_center_y), (bx + branch_box_w // 2, by)], fill=arrow_color, width=3)
    d.polygon([(bx + branch_box_w // 2 - 6, by - 8), (bx + branch_box_w // 2 + 6, by - 8), (bx + branch_box_w // 2, by)], fill=arrow_color)
    draw_box(bx, by, branch_box_w, branch_box_h, b)

# Small caption on bottom
caption = 'Flowchart: CuCy-Crypt v4.0 Operational Flow — Generated from project metadata'
try:
    cw, ch = d.textsize(caption, font=font)
except Exception:
    try:
        cw, ch = font.getmask(caption).size
    except Exception:
        cw, ch = (len(caption) * 6, 12)
d.text(((W - cw) // 2, H - 60), caption, fill=(80, 80, 80), font=font)

out = os.path.join(os.path.dirname(__file__), 'CuCy.png')
img.save(out)
print('Wrote', out)
