# Requires: pip install "pillow>=10.1"
import math, os, random
from html import escape
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BG, RED, HOT, DARK = (7, 7, 10), (220, 20, 60), (255, 23, 68), (58, 10, 18)
WHITE, GREY = (240, 240, 244), (140, 130, 138)

for folder in ["raven", "animations", "dashboard", "dividers", "screenshots"]:
    os.makedirs(f"assets/{folder}", exist_ok=True)

def font(size):
    for name in ["consolab.ttf", "DejaVuSansMono-Bold.ttf", "Menlo.ttc", "cour.ttf"]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)

def text(d, xy, s, size, color=WHITE, anchor="mm"):
    d.text(xy, s, font=font(size), fill=color, anchor=anchor)

def save_gif(path, frames, ms):
    frames = [f.convert("RGB") for f in frames]
    pal = frames[len(frames) // 2].quantize(colors=128)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=True)

# ---------------- RAVEN GEOMETRY ----------------
def mirror(half):
    return half + [(-x, y) for x, y in reversed(half)]

def raven_polys(wings=True, body=True):
    polys = []
    if wings:
        for m in (-1, 1):
            for i in range(10):
                a = math.radians(-36 + i * 10)
                length = 335 - i * 19
                rx, ry = m * 35, 65 + i * 9
                ux, uy = m * math.cos(a), math.sin(a)
                px, py = -uy, ux
                pts = [(rx + px * 13, ry + py * 13),
                       (rx + ux * length * .72 + px * 15, ry + uy * length * .72 + py * 15),
                       (rx + ux * length, ry + uy * length),
                       (rx + ux * length * .68 - px * 10, ry + uy * length * .68 - py * 10),
                       (rx - px * 13, ry - py * 13)]
                fill = (20, 19, 25) if i % 2 else (30, 26, 34)
                polys.append((pts, fill, (125, 14, 32)))
    if body:
        polys.append((mirror([(0, 20), (48, 40), (88, 100), (62, 185), (0, 250)]), (19, 18, 24), (150, 16, 38)))
        for k in range(4):
            y, w = 85 + k * 36, 58 - k * 10
            polys.append(([(-w, y), (0, y + 30), (w, y), (0, y + 12)], (38, 32, 42), (110, 12, 30)))
    polys.append((mirror([(0, -82), (34, -70), (62, -36), (56, 10), (32, 42), (0, 58)]), (27, 25, 33), (185, 20, 48)))
    for m in (-1, 1):
        polys.append(([(m * 8, -70), (m * 70, -105), (m * 52, -48)], (33, 28, 37), (130, 14, 34)))
        polys.append(([(m * 58, -5), (m * 92, 28), (m * 40, 34)], (33, 28, 37), (130, 14, 34)))
    polys.append(([(-25, -4), (0, -24), (25, -4), (13, 52), (0, 98), (-13, 52)], (48, 43, 54), (200, 40, 66)))
    polys.append(([(0, -24), (5, 50), (0, 98), (-5, 50)], (80, 70, 84), None))
    return polys

EYES = [[(m * 15, -30), (m * 49, -45), (m * 42, -24), (m * 21, -18)] for m in (-1, 1)]

def draw_raven(img, cx, cy, s, glow=1.0, wings=True, body=True):
    d = ImageDraw.Draw(img)
    place = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    for pts, fill, line in raven_polys(wings, body):
        d.polygon(place(pts), fill=fill, outline=line, width=max(1, int(s * 1.5)))
    halo = Image.new("RGBA", img.size, (0, 0, 0, 0))
    h = ImageDraw.Draw(halo)
    for eye in EYES:
        h.polygon(place(eye), fill=HOT + (255,), outline=HOT + (255,), width=max(2, int(7 * s)))
    halo = halo.filter(ImageFilter.GaussianBlur(max(1, 9 * s)))
    for _ in range(2):
        img.alpha_composite(Image.blend(Image.new("RGBA", img.size), halo, min(1, glow)))
    d = ImageDraw.Draw(img)
    for eye in EYES:
        d.polygon(place(eye), fill=(255, int(40 + 90 * glow), int(60 + 80 * glow)))

def canvas(w, h):
    return Image.new("RGBA", (w, h), BG + (255,))

def rings(d, cx, cy, r, turn):
    for k, radius in enumerate([r, r * .8, r * .6]):
        box = [cx - radius, cy - radius, cx + radius, cy + radius]
        d.ellipse(box, outline=DARK, width=1)
        for j in range(3):
            start = (turn * 120 * (1 if k % 2 == 0 else -1)) + j * 120
            d.arc(box, start, start + 45, fill=RED, width=3)

def particles(d, w, h, t, count=80, seed=7):
    rng = random.Random(seed)
    for _ in range(count):
        x, y0 = rng.randrange(w), rng.randrange(h)
        speed, size = rng.choice([1, 1, 2]), rng.choice([1, 2, 3])
        y = (y0 - t * h * speed) % h
        d.rectangle([x, y, x + size, y + size], fill=rng.choice([RED, HOT, DARK]))

# ---------------- HERO ----------------
PHRASES = ["INITIALIZING RAVEN OS", "VERIFYING OPERATOR IDENTITY", "LOADING FULL STACK ENGINE",
           "ACTIVATING AI INTELLIGENCE", "AUTOMATION PROTOCOL ENABLED", "ALL SYSTEMS OPERATIONAL"]

def hero():
    frames, n = [], 48
    for f in range(n):
        t = f / n
        img = canvas(960, 480)
        d = ImageDraw.Draw(img)
        rings(d, 480, 170, 165, t)
        particles(d, 960, 480, t, 100)
        draw_raven(img, 480, 125, .8, .65 + .35 * math.sin(t * math.tau * 3))
        d = ImageDraw.Draw(img)
        d.rectangle([250, 328, 710, 478], fill=BG)
        text(d, (483, 362), "VEXNARO-X", 58, RED)
        text(d, (480, 360), "VEXNARO-X", 58)
        text(d, (480, 405), "RAVEN OS // SYSTEM ONLINE", 20, HOT)
        text(d, (480, 431), "CODE BEYOND LIMITS.", 17, GREY)
        phrase, step = PHRASES[f // 8], f % 8
        shown = phrase[:math.ceil(len(phrase) * min(1, (step + 1) / 5))]
        text(d, (480, 460), f"[ {shown}_ ]", 18, WHITE)
        frames.append(img)
    save_gif("assets/raven/raven-hero.gif", frames, 180)

def logo():
    img = canvas(400, 400)
    rings(ImageDraw.Draw(img), 200, 200, 185, 0)
    draw_raven(img, 200, 185, 1.7, 1, wings=False, body=False)
    img.save("assets/raven/raven-logo.png")

def eyes():
    frames = []
    for f in range(36):
        t = f / 36
        img = canvas(960, 260)
        d = ImageDraw.Draw(img)
        particles(d, 960, 260, t, 60, 3)
        blink = f in (29, 30)
        draw_raven(img, 480, 150, 2.3, 0 if blink else .6 + .4 * math.sin(t * math.tau * 2), wings=False, body=False)
        d = ImageDraw.Draw(img)
        text(d, (130, 130), "OBSERVE.", 24, HOT)
        text(d, (830, 130), "ENGINEER.", 24, HOT)
        frames.append(img)
    save_gif("assets/raven/raven-eyes.gif", frames, 100)

def silhouette():
    shapes = ""
    for pts, _, _ in raven_polys():
        p = " ".join(f"{400 + x:.1f},{140 + y:.1f}" for x, y in pts)
        shapes += f'<polygon points="{p}" fill="#15121a" stroke="#dc143c" stroke-width="1.5"/>'
    for eye in EYES:
        p = " ".join(f"{400 + x},{140 + y}" for x, y in eye)
        shapes += f'<polygon points="{p}" fill="#ff1744"/>'
    write("assets/raven/raven-silhouette.svg", 800, 420, shapes)

# ---------------- SVG HELPERS ----------------
def write(path, w, h, body):
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                f'<rect width="{w}" height="{h}" rx="10" fill="#07070a"/>{body}</svg>')

def t(x, y, s, size=16, color="#f0f0f4", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="Consolas,Menlo,monospace" font-size="{size}" '
            f'font-weight="bold" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')

def box(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#100a10" stroke="#dc143c" stroke-width="1.5"/>'

def terminal(path, title, lines, footer=""):
    lh, w = 27, 960
    h = 75 + lh * len(lines) + (80 if footer else 20)
    total = len(lines) * .65 + 5
    body = box(8, 8, w - 16, h - 16) + t(30, 36, title, 15, "#ff1744")
    body += '<line x1="8" y1="50" x2="952" y2="50" stroke="#3a0a12"/>'
    for i, line in enumerate(lines):
        y = 62 + i * lh
        a, b = i * .65 / total, (i * .65 + .55) / total
        color = "#ff1744" if line.startswith("$") else "#f0f0f4"
        body += (f'<clipPath id="c{i}"><rect x="30" y="{y}" height="{lh}" width="900">'
                 f'<animate attributeName="width" values="0;0;900;900;0" keyTimes="0;{a:.4f};{b:.4f};0.97;1" '
                 f'dur="{total}s" repeatCount="indefinite"/></rect></clipPath>'
                 f'<g clip-path="url(#c{i})">{t(30, y + 19, line, 17, color)}</g>')
    if footer:
        for i in range(60):
            x, dur = 30 + i * 15, 1 + (i % 7) * .17
            body += (f'<rect x="{x}" y="{h - 65}" width="7" height="25" fill="#dc143c">'
                     f'<animate attributeName="height" values="6;32;12;25;6" dur="{dur}s" repeatCount="indefinite"/></rect>')
        body += t(930, h - 18, footer, 11, "#8c828a", "end")
    write(path, w, h, body)

def terminals():
    terminal("assets/animations/boot-sequence.svg", "RAVEN OS // BOOT TERMINAL", [
        "$ boot --raven-os", "[ OK ] Initializing Core", "[ OK ] Loading Developer Modules",
        "[ OK ] Connecting AI Intelligence", "[ OK ] Activating Automation Engine",
        "[ OK ] Establishing Digital Identity", "$ system.status", "RAVEN OS: ONLINE",
        "OPERATOR: VEXNARO-X", "MISSION: BUILD THE FUTURE"])
    terminal("assets/animations/typing-terminal.svg", "raven@vexnaro-x:~", [
        "$ whoami", "VEXNARO-X", "$ core_identity", "FULL STACK + AI", "$ execute mission",
        "BUILD INTELLIGENT SOLUTIONS", "$ system philosophy", "LEARN. BUILD. EVOLVE.",
        "$ exit", "THE MISSION CONTINUES."])
    terminal("assets/dashboard/system-overview.svg", "SYSTEM ACTIVITY // VISUALIZATION", [
        "$ raven --watch", "> observe   : reading the problem", "> engineer  : designing the solution",
        "> automate  : removing repetition", "> evolve    : learning from each build"],
        "DECORATIVE ANIMATION - NOT LIVE TELEMETRY")

def glitch():
    style = """<style>
    .a{animation:a 2.4s steps(1) infinite}.b{animation:b 3.1s steps(1) infinite}
    @keyframes a{0%,100%{transform:translate(-3px,0)}20%{transform:translate(-12px,2px)}23%{transform:translate(5px,-2px)}27%{transform:translate(-3px,0)}}
    @keyframes b{0%,100%{transform:translate(3px,0)}55%{transform:translate(12px,-2px)}58%{transform:translate(-6px,2px)}62%{transform:translate(3px,0)}}
    </style>"""
    body = style
    for cls, color in [("a", "#ff1744"), ("b", "#5b0a1c"), ("", "#f0f0f4")]:
        body += f'<g class="{cls}">{t(480, 100, "VEXNARO-X", 82, color, "middle")}</g>'
    body += t(480, 140, "OBSERVE. ENGINEER. AUTOMATE. EVOLVE.", 18, "#dc143c", "middle")
    for y, dur in [(55, 1.9), (82, 2.7)]:
        body += (f'<rect y="{y}" width="120" height="4" fill="#07070a"><animate attributeName="x" '
                 f'values="100;700;250;600;100" dur="{dur}s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    write("assets/animations/glitch-title.svg", 960, 170, body)

# ---------------- DASHBOARDS ----------------
def arsenal():
    groups = [
        ("PROGRAMMING", ["JavaScript", "Python", "Java", "C / C++"]),
        ("FRONTEND", ["HTML5 / CSS3", "React", "Tailwind CSS", "Bootstrap"]),
        ("BACKEND", ["Node.js", "Express.js", "Flask", "REST APIs"]),
        ("DATABASE", ["SQL", "MySQL", "MongoDB", "SQLite"]),
        ("AI // EXPLORE", ["LLMs + RAG", "Vector DBs", "LangChain", "Ollama"]),
        ("AUTOMATION", ["n8n", "Webhooks", "AI Agents", "Tool Calling"]),
        ("INFRA", ["Git / GitHub", "Docker", "Linux / Bash", "Vercel / Render"])]
    body = t(480, 38, "ARSENAL // LOADOUT MAP", 22, "#ff1744", "middle")
    for i, (name, items) in enumerate(groups):
        x, y = (20 + i * 235, 60) if i < 4 else (137 + (i - 4) * 235, 250)
        body += box(x, y, 215, 170) + t(x + 107, y + 30, name, 16, "#ff1744", "middle")
        for j, item in enumerate(items):
            body += t(x + 20, y + 65 + j * 27, "> " + item, 15)
    write("assets/dashboard/tech-arsenal.svg", 960, 440, body)

def architecture():
    layers = [("USER INTERFACE", "HTML / CSS / JavaScript / React"),
              ("APPLICATION ENGINE", "Node.js / Express.js"),
              ("DATA LAYER", "SQL / MongoDB / SQLite"),
              ("INTEGRATION LAYER", "REST API / Authentication / Webhooks"),
              ("DEPLOYMENT", "GitHub / Render / Vercel / Netlify")]
    body = ""
    for i, (name, tech) in enumerate(layers):
        y = 20 + i * 130
        body += box(230, y, 500, 80) + t(480, y + 33, name, 20, "#ff1744", "middle")
        body += t(480, y + 60, tech, 15, anchor="middle")
        body += t(80, y + 46, f"NODE_0{i + 1}", 14, "#8c828a")
        body += f'<circle cx="230" cy="{y + 40}" r="6" fill="#ff1744"/><circle cx="730" cy="{y + 40}" r="6" fill="#ff1744"/>'
        if i < 4:
            body += (f'<line x1="480" y1="{y + 80}" x2="480" y2="{y + 118}" stroke="#dc143c" stroke-width="4" stroke-dasharray="8 5">'
                     f'<animate attributeName="stroke-dashoffset" from="26" to="0" dur="1s" repeatCount="indefinite"/></line>'
                     f'<path d="M470 {y + 116}L480 {y + 130}L490 {y + 116}Z" fill="#ff1744"/>')
    write("assets/dashboard/fullstack-architecture.svg", 960, 640, body)

def ai_lab():
    mods = [(20, 30, "01 GENERATIVE AI", "LLMs, Prompting, APIs"),
            (660, 30, "02 RETRIEVAL", "RAG, Embeddings, Search"),
            (20, 230, "03 AGENTIC", "Agents, Tools, Orchestration"),
            (660, 230, "04 AUTOMATION", "n8n, Webhooks, Workflows"),
            (340, 390, "05 AI ECOSYSTEM", "OpenAI, HF, LangChain, Ollama")]
    layers = [[(375, y) for y in (110, 180, 250)], [(480, y) for y in (75, 145, 215, 285)],
              [(585, y) for y in (110, 180, 250)]]
    body = ""
    for x, y, _, _ in mods:
        body += f'<line x1="{x + 140}" y1="{y + 45}" x2="480" y2="180" stroke="#3a0a12" stroke-width="3"/>'
    for a, b in zip(layers, layers[1:]):
        for i, p in enumerate(a):
            for j, q in enumerate(b):
                body += (f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="#dc143c" stroke-dasharray="6 10" opacity="0.6">'
                         f'<animate attributeName="stroke-dashoffset" from="32" to="0" dur="{1 + (i + j) % 3 * .5}s" repeatCount="indefinite"/></line>')
    for k, (x, y) in enumerate(p for layer in layers for p in layer):
        body += (f'<circle cx="{x}" cy="{y}" r="9" fill="#ff1744"><animate attributeName="r" values="6;12;6" '
                 f'dur="2s" begin="{k * .2}s" repeatCount="indefinite"/></circle>')
    for x, y, name, desc in mods:
        body += box(x, y, 280, 90) + t(x + 140, y + 36, name, 17, "#ff1744", "middle")
        body += t(x + 140, y + 66, desc, 13, anchor="middle")
    write("assets/dashboard/ai-lab.svg", 960, 500, body)

def archive():
    body = ""
    for i in range(3):
        x = 30 + i * 310
        body += box(x, 35, 280, 150) + f'<path d="M{x} 35v-15h100l20 15z" fill="#dc143c"/>'
        body += t(x + 20, 75, f"FILE // RX-00{i + 1}", 18, "#ff1744")
        body += t(x + 20, 110, "STATUS: UNASSIGNED", 14)
        for j, width in enumerate([230, 180, 210]):
            body += f'<rect x="{x + 20}" y="{128 + j * 17}" width="{width}" height="9" fill="#3a0a12"/>'
    body += ('<rect y="20" width="3" height="180" fill="#ff1744"><animate attributeName="x" '
             'values="0;957;0" dur="6s" repeatCount="indefinite"/></rect>')
    write("assets/dashboard/project-archive.svg", 960, 210, body)

def raven_divider():
    body = ('<path d="M20 30H400M560 30H940" stroke="#dc143c" stroke-width="2"/>'
            '<path d="M480 48L462 30L410 12L452 20L470 14L480 5L490 14L508 20L550 12L498 30Z" fill="#15121a" stroke="#ff1744"/>'
            '<circle cx="475" cy="19" r="2" fill="#ff1744"/><circle cx="485" cy="19" r="2" fill="#ff1744"/>')
    write("assets/dividers/raven-divider.svg", 960, 56, body)

# ---------------- ANIMATIONS ----------------
def rain():
    rng, frames, n = random.Random(11), [], 30
    cols = [(rng.randrange(22), rng.choice([1, 2]), [rng.choice("01<>/#$RAVEN") for _ in range(16)])
            for _ in range(29)]
    for f in range(n):
        img = canvas(460, 260)
        d = ImageDraw.Draw(img)
        for c, (off, speed, chars) in enumerate(cols):
            head = int(off + f / n * 22 * speed) % 22
            for k in range(8):
                row = head - k
                if 0 <= row < 16:
                    color = WHITE if k == 0 else (max(40, 240 - k * 28), 10, 40)
                    text(d, (8 + c * 16, 8 + row * 16), chars[row], 15, color)
        frames.append(img)
    save_gif("assets/animations/digital-rain.gif", frames, 90)

def neural():
    layers = [3, 5, 5, 3]
    pts = [[(55 + i * 117, 130 + (j - (n - 1) / 2) * 45) for j in range(n)] for i, n in enumerate(layers)]
    frames, rng = [], random.Random(5)
    edges = [(p, q, rng.random()) for a, b in zip(pts, pts[1:]) for p in a for q in b]
    for f in range(30):
        img = canvas(460, 260)
        d = ImageDraw.Draw(img)
        for p, q, phase in edges:
            d.line([p, q], fill=DARK, width=1)
            if phase > .5:
                u = (f / 30 + phase) % 1
                x, y = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u
                d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=HOT)
        for i, layer in enumerate(pts):
            for j, (x, y) in enumerate(layer):
                r = 8 + 3 * math.sin(f / 30 * math.tau + i + j)
                d.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=WHITE)
        text(d, (230, 244), "NEURAL MESH", 14, GREY)
        frames.append(img)
    save_gif("assets/animations/neural-network.gif", frames, 90)

def scanner():
    frames = []
    for f in range(36):
        img = canvas(460, 260)
        d = ImageDraw.Draw(img)
        angle = f * 10
        for k in range(12):
            d.pieslice([110, 10, 350, 250], angle - (k + 1) * 6, angle - k * 6,
                       fill=(max(7, 150 - k * 12), 7, max(10, 40 - k * 3)))
        for r in (40, 80, 120):
            d.ellipse([230 - r, 130 - r, 230 + r, 130 + r], outline=RED)
        d.line([110, 130, 350, 130], fill=DARK)
        d.line([230, 10, 230, 250], fill=DARK)
        for bx, by in [(280, 80), (170, 165), (265, 200)]:
            age = (angle - math.degrees(math.atan2(by - 130, bx - 230))) % 360
            if age < 100:
                d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=WHITE if age < 30 else HOT)
        text(d, (50, 24), "SCAN", 18, HOT)
        frames.append(img)
    save_gif("assets/animations/red-scanner.gif", frames, 80)

def energy():
    frames = []
    for f in range(30):
        u = f / 30
        img = canvas(960, 180)
        d = ImageDraw.Draw(img)
        particles(d, 960, 180, u, 70, 21)
        for k, color in enumerate([DARK, (130, 10, 35), RED, HOT]):
            line = [(x, 90 + math.sin(x / 960 * math.pi) * (65 - k * 10) *
                     math.sin(x / (38 + k * 9) - u * math.tau * (k % 2 + 1) + k)) for x in range(0, 961, 6)]
            d.line(line, fill=color, width=2 + k // 2)
        frames.append(img)
    save_gif("assets/animations/energy-wave.gif", frames, 80)

def red_divider():
    frames = []
    for f in range(30):
        img = canvas(960, 16)
        d = ImageDraw.Draw(img)
        d.line([0, 8, 960, 8], fill=DARK, width=2)
        x = f / 30 * 1200 - 120
        for k in range(12):
            d.line([x - k * 10, 8, x - k * 10 + 10, 8], fill=(max(60, 255 - k * 18), 15, 50), width=4)
        frames.append(img)
    save_gif("assets/dividers/red-divider.gif", frames, 60)

def ending():
    frames = []
    for f in range(30):
        u = f / 30
        img = canvas(960, 420)
        d = ImageDraw.Draw(img)
        rings(d, 480, 105, 100, u)
        particles(d, 960, 420, u, 90, 42)
        draw_raven(img, 480, 72, .55, .65 + .35 * math.sin(u * math.tau * 2))
        d = ImageDraw.Draw(img)
        d.rectangle([180, 232, 780, 405], fill=BG)
        text(d, (480, 255), '"WHILE OTHERS WATCH THE FUTURE,', 26)
        text(d, (480, 290), 'I BUILD IT."', 26)
        text(d, (480, 345), "VEXNARO-X", 40, HOT)
        text(d, (480, 388), "RAVEN OS // END OF TRANSMISSION", 16, GREY)
        frames.append(img)
    save_gif("assets/dividers/end-transmission.gif", frames, 100)

def screenshots():
    for i in range(1, 4):
        img = canvas(800, 450)
        d = ImageDraw.Draw(img)
        for x in range(0, 800, 40):
            d.line([x, 0, x, 450], fill=(25, 10, 16))
        for y in range(0, 450, 40):
            d.line([0, y, 800, y], fill=(25, 10, 16))
        d.rectangle([20, 20, 780, 430], outline=RED, width=3)
        text(d, (400, 190), f"CLASSIFIED // FILE 0{i}", 38, HOT)
        text(d, (400, 250), "SCREENSHOT PENDING", 24)
        img.convert("RGB").save(f"assets/screenshots/project-0{i}.png")

if __name__ == "__main__":
    for job in [hero, logo, eyes, silhouette, terminals, glitch, arsenal, architecture, ai_lab,
                archive, raven_divider, rain, neural, scanner, energy, red_divider, ending, screenshots]:
        print("Building", job.__name__)
        job()
    print("RAVEN OS assets complete.")
