"""Generates the isometric 3D SVG artwork used in README.md.
Run: python3 scripts/build_3d.py  (writes SVGs into the repo root)"""
import math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C, S = math.cos(math.radians(30)), 0.5

THEMES = {
  "dark": dict(bg1="#120F1C", bg2="#231C36", ink="#F6F0E6", sub="#BEB4CF", line="#3A3150",
               grid="#2C2440", shadow="#000000", glow="#9B6CF0",
               cubes=[("#B794F4","#7C55C2","#5A3A96"),("#F2A7C3","#C06A90","#8E4A6A"),
                      ("#8FD3E8","#4E9DB6","#33728A"),("#F6D88A","#C9A24E","#957637")]),
  "light": dict(bg1="#FBF8FF", bg2="#EEE6F8", ink="#211B30", sub="#5E5474", line="#D8CDE8",
               grid="#E2D8F0", shadow="#5A3A96", glow="#B794F4",
               cubes=[("#C8AEF7","#9572D6","#7353B3"),("#F7BCD2","#D98AAA","#B66889"),
                      ("#A9DEEE","#6FB4CA","#4E91A8"),("#F9E2A6","#DDB868","#B8934A")]),
}
FONT = "font-family=\"'Segoe UI', Inter, Helvetica, Arial, sans-serif\""
SERIF = "font-family=\"Georgia, 'Times New Roman', serif\""

def iso(ox, oy, k):
    def p(x, y, z=0): return (ox + (x - y) * C * k, oy + (x + y) * S * k - z * k)
    return p

def pts(ps): return " ".join(f"{a:.1f},{b:.1f}" for a, b in ps)

def prism(p, x, y, w, d, h, cols, z=0, extra=""):
    top, left, right = cols
    T = [p(x,y,z+h), p(x+w,y,z+h), p(x+w,y+d,z+h), p(x,y+d,z+h)]
    L = [p(x,y+d,z), p(x+w,y+d,z), p(x+w,y+d,z+h), p(x,y+d,z+h)]
    R = [p(x+w,y,z), p(x+w,y+d,z), p(x+w,y+d,z+h), p(x+w,y,z+h)]
    return (f'<g {extra}><polygon points="{pts(L)}" fill="{left}"/>'
            f'<polygon points="{pts(R)}" fill="{right}"/>'
            f'<polygon points="{pts(T)}" fill="{top}"/>'
            f'<polyline points="{pts([T[3],T[0],T[1]])}" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.2"/></g>')

def top_text(p, x, y, z, k, txt, size, fill, weight=700):
    # text lying flat on the top face, reading along the x axis
    ex, ey = p(x, y, z)
    return (f'<text transform="matrix({C:.4f},{S:.4f},{-C:.4f},{S:.4f},{ex:.1f},{ey:.1f})" '
            f'{FONT} font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="middle">{txt}</text>')

def right_text(p, x, y, z, txt, size, fill):
    # text on the right (+x) face, reading along the y axis
    ex, ey = p(x, y, z)
    return (f'<text transform="matrix({-C:.4f},{S:.4f},0,1,{ex:.1f},{ey:.1f})" '
            f'{FONT} font-size="{size}" font-weight="700" fill="{fill}" text-anchor="middle">{txt}</text>')

def left_text(p, x, y, z, txt, size, fill):
    ex, ey = p(x, y, z)
    return (f'<text transform="matrix({C:.4f},{S:.4f},0,1,{ex:.1f},{ey:.1f})" '
            f'{FONT} font-size="{size}" font-weight="700" fill="{fill}" text-anchor="middle">{txt}</text>')

def defs(t, w, h):
    return f'''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t['bg1']}"/><stop offset="1" stop-color="{t['bg2']}"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{t['glow']}" stop-opacity=".55"/><stop offset="1" stop-color="{t['glow']}" stop-opacity="0"/></radialGradient>
<radialGradient id="sh" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{t['shadow']}" stop-opacity=".35"/><stop offset="1" stop-color="{t['shadow']}" stop-opacity="0"/></radialGradient>
</defs>
<style>
.f1{{animation:bob 6s ease-in-out infinite}}.f2{{animation:bob 6s ease-in-out -1.5s infinite}}
.f3{{animation:bob 6s ease-in-out -3s infinite}}.f4{{animation:bob 6s ease-in-out -4.5s infinite}}
.pulse{{animation:pulse 4s ease-in-out infinite}}.dash{{stroke-dasharray:6 8;animation:dash 1.6s linear infinite}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-12px)}}}}
@keyframes pulse{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
@keyframes dash{{to{{stroke-dashoffset:-28}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="{w}" height="{h}" rx="24" fill="url(#bg)"/>'''

def iso_grid(p, n, col, op=".6"):
    out = []
    for i in range(n + 1):
        out.append(f'<line x1="{p(i,0)[0]:.1f}" y1="{p(i,0)[1]:.1f}" x2="{p(i,n)[0]:.1f}" y2="{p(i,n)[1]:.1f}"/>')
        out.append(f'<line x1="{p(0,i)[0]:.1f}" y1="{p(0,i)[1]:.1f}" x2="{p(n,i)[0]:.1f}" y2="{p(n,i)[1]:.1f}"/>')
    return f'<g stroke="{col}" stroke-width="1" opacity="{op}">' + "".join(out) + "</g>"

def hero(t):
    W, H = 1200, 520
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">',
         '<title>Shalini Gupta — Python developer and Computer Science student at the University of Delhi, exploring AI and ML.</title>',
         defs(t, W, H)]
    p = iso(870, 185, 50)
    o.append(f'<ellipse cx="880" cy="300" rx="300" ry="190" fill="url(#glow)" class="pulse"/>')
    o.append(iso_grid(p, 6, t['grid']))
    o.append(prism(p, 0.5, 0.5, 5, 5, 0.35, (t['line'], t['bg2'], t['bg1'])))
    labels = [("Py","Python"),("Dj","Django"),("SQL","Database"),("AI","Next up")]
    spots = [(0.9,0.9),(3.1,0.9),(0.9,3.1),(3.1,3.1)]
    zs = [2.4, 1.6, 1.0, 0.35]
    order = [0,1,2,3]
    for i in order:
        (x, y), (tag, word), col = spots[i], labels[i], t['cubes'][i]
        z = 0.35 if i != 0 else 0.35
        h = [2.6, 1.8, 1.4, 0.9][i]
        cx, cy = p(x+0.75, y+0.75, 0.35)
        o.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="58" ry="22" fill="url(#sh)"/>')
        g = prism(p, x, y, 1.5, 1.5, h, col, z=0.35+0.25)
        tt = top_text(p, x+0.75, y+0.75, 0.6+h, 46, tag, 30, t['bg1'] if t is THEMES['dark'] else '#211B30')
        lt = left_text(p, x+0.75, y+1.5, 0.6+h*0.45, word, 13, "#ffffff")
        o.append(f'<g class="f{i+1}">{g}{tt}</g>')
    # text block
    o.append(f'<text x="64" y="70" {FONT} font-size="13" font-weight="700" letter-spacing="3" fill="{t["sub"]}">SG  ·  SHALINIGUPTA30  ·  NEW DELHI</text>')
    o.append(f'<text x="62" y="170" {SERIF} font-size="34" fill="{t["sub"]}">Hello, I’m</text>')
    o.append(f'<text x="58" y="262" {SERIF} font-size="92" letter-spacing="-3" fill="{t["ink"]}">Shalini</text>')
    o.append(f'<text x="58" y="350" {SERIF} font-size="92" letter-spacing="-3" fill="{t["ink"]}">Gupta<tspan fill="{t["cubes"][0][1]}">.</tspan></text>')
    o.append(f'<text x="64" y="400" {FONT} font-size="21" fill="{t["ink"]}">Python developer &amp; CS student, University of Delhi.</text>')
    o.append(f'<text x="64" y="432" {FONT} font-size="17" fill="{t["sub"]}">Django apps · Databases · A growing interest in AI/ML.</text>')
    o.append(f'<rect x="64" y="458" width="200" height="4" rx="2" fill="{t["cubes"][0][1]}"/><rect x="270" y="458" width="40" height="4" rx="2" fill="{t["cubes"][1][1]}"/><rect x="316" y="458" width="18" height="4" rx="2" fill="{t["cubes"][2][1]}"/>')
    o.append('</svg>')
    return "\n".join(o)

def project(t):
    W, H = 1200, 440
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">',
         '<title>Resume Builder workflow: collect details, store with Django and SQLite, generate a structured resume.</title>',
         defs(t, W, H)]
    o.append(f'<text x="56" y="70" {FONT} font-size="13" font-weight="700" letter-spacing="3" fill="{t["sub"]}">FEATURED PROJECT</text>')
    o.append(f'<text x="54" y="122" {SERIF} font-size="50" letter-spacing="-1" fill="{t["ink"]}">Resume Builder</text>')
    o.append(f'<text x="56" y="160" {FONT} font-size="18" fill="{t["sub"]}">Full-stack Django web app · dynamic forms · SQLite · Bootstrap</text>')
    steps = [("01","Collect","Dynamic forms"),("02","Store","Django + SQLite"),("03","Generate","Structured resume")]
    p = iso(760, 150, 34)
    o.append(f'<ellipse cx="600" cy="320" rx="520" ry="110" fill="url(#glow)" opacity=".6"/>')
    # floor slab
    o.append(prism(p, -0.5, -0.5, 9.4, 2.6, 0.25, (t['line'], t['bg2'], t['bg1'])))
    for i, (n, a, b) in enumerate(steps):
        x = 0.1 + i * 3.2; col = t['cubes'][i]
        h = [1.2, 1.8, 2.4][i]
        g = prism(p, x, 0, 1.8, 1.6, h, col, z=0.25)
        tt = top_text(p, x+0.9, 0.8, 0.25+h, 40, n, 22, '#211B30')
        lt = left_text(p, x+0.9, 1.6, 0.25+h*0.5+0.1, a, 15, '#ffffff')
        o.append(f'<g class="f{i+1}">{g}{tt}{lt}</g>')
        if i < 2:
            a1 = p(x+1.95, 0.8, 0.25); a2 = p(x+3.05, 0.8, 0.25)
            o.append(f'<line x1="{a1[0]:.1f}" y1="{a1[1]:.1f}" x2="{a2[0]:.1f}" y2="{a2[1]:.1f}" stroke="{t["ink"]}" stroke-width="3" class="dash" stroke-linecap="round"/>')
        bx, by = p(x+0.9, 1.6, 0)
        o.append(f'<text x="{bx:.1f}" y="{by+52:.1f}" {FONT} font-size="14" fill="{t["sub"]}" text-anchor="middle">{b}</text>')
    o.append('</svg>')
    return "\n".join(o)

def stack(t):
    W, H = 1200, 400
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">',
         '<title>Toolkit: Python, C++, C, SQL, Django, HTML, CSS, Bootstrap, MySQL, SQLite, Git, Linux.</title>',
         defs(t, W, H)]
    o.append(f'<text x="56" y="70" {FONT} font-size="13" font-weight="700" letter-spacing="3" fill="{t["sub"]}">MY TOOLKIT</text>')
    o.append(f'<text x="54" y="120" {SERIF} font-size="44" letter-spacing="-1" fill="{t["ink"]}">Built from blocks.</text>')
    groups = [("Languages", ["Python","C++","C","SQL"]), ("Web", ["Django","HTML","CSS","BS5"]),
              ("Data &amp; tools", ["MySQL","SQLite","Git","Linux"])]
    o.append(f'<text x="56" y="160" {FONT} font-size="16" fill="{t["sub"]}">Languages · Web · Data &amp; tools</text>')
    p = iso(700, 70, 34)
    o.append(iso_grid(p, 9, t['grid'], ".5"))
    hs = [[1.6,1.0,0.7,1.2],[1.4,0.8,0.8,1.0],[1.1,0.9,1.3,0.7]]
    for gi, (_, items) in enumerate(groups):
        col = t['cubes'][gi]
        for ii, name in enumerate(reversed(items)):
            jj = 3 - ii
            x, y = 0.4 + jj * 2.2, 0.4 + gi * 2.9
            h = hs[gi][jj]
            g = prism(p, x, y, 1.8, 1.8, h, col)
            tt = top_text(p, x+0.9, y+0.9, h, 34, name, 13 if len(name) > 6 else 15, '#211B30')
            o.append(f'<g class="f{(gi+jj)%4+1}">{g}{tt}</g>')
    o.append('</svg>')
    return "\n".join(o)

def connect(t):
    W, H = 1200, 200
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">',
         '<title>Let’s talk — reach Shalini by email or LinkedIn.</title>', defs(t, W, H)]
    p = iso(1000, 40, 26)
    for i, col in enumerate(t['cubes']):
        o.append(f'<g class="f{i+1}">' + prism(p, i*1.6, 1.5 - (i%2)*0.6, 1.2, 1.2, 1.0 + i*0.5, col) + '</g>')
    o.append(f'<text x="56" y="92" {SERIF} font-size="46" letter-spacing="-1" fill="{t["ink"]}">Let’s build something.</text>')
    o.append(f'<text x="58" y="132" {FONT} font-size="18" fill="{t["sub"]}">Open to internships, collaborations and good conversations.</text>')
    o.append('</svg>')
    return "\n".join(o)


def card(t, W, H, title, kicker, name, lines, chips):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">',
         f'<title>{title}</title>', defs(t, W, H)]
    o.append(f'<text x="56" y="70" {FONT} font-size="13" font-weight="700" letter-spacing="3" fill="{t["sub"]}">{kicker}</text>')
    o.append(f'<text x="54" y="128" {SERIF} font-size="54" letter-spacing="-1.5" fill="{t["ink"]}">{name}</text>')
    for i, l in enumerate(lines):
        o.append(f'<text x="56" y="{172+i*28}" {FONT} font-size="18" fill="{t["ink"] if i==0 else t["sub"]}">{l}</text>')
    x = 56
    for c in chips:
        w = 16 + len(c) * 8.2
        o.append(f'<g><rect x="{x}" y="{H-86}" width="{w:.0f}" height="30" rx="8" fill="{t["line"]}" opacity=".9"/>'
                 f'<rect x="{x}" y="{H-90}" width="{w:.0f}" height="30" rx="8" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
                 f'<text x="{x+w/2:.0f}" y="{H-70}" {FONT} font-size="13" font-weight="600" fill="{t["ink"]}" text-anchor="middle">{c}</text></g>')
        x += w + 10
    return o

def echolens(t):
    W, H = 1200, 440
    o = card(t, W, H, "EchoLens: drone and satellite photos turned into labelled object boxes, insights and exportable reports.",
             "PROJECT · AI VISION", "EchoLens",
             ["Aerial imagery in, labelled evidence out.", "Upload a drone or satellite photo, get object boxes,",
              "category counts and a report you can export."], ["Node.js", "Express", "Gemini Vision", "SQLite", "Redis", "Docker"])
    green = ("#BFE3A0", "#7FA862", "#5C8046") if t is THEMES['dark'] else ("#D2EDB8", "#93BA74", "#6F9655")
    p = iso(880, 150, 40)
    o.append(f'<ellipse cx="880" cy="300" rx="280" ry="150" fill="url(#glow)" class="pulse"/>')
    o.append(prism(p, 0, 0, 6, 6, 0.5, (t['line'], t['bg2'], t['bg1'])))
    # terrain tiles
    tiles = [(0.3,0.3,1.6,2.4,0.25,green),(2.1,0.3,1.8,1.1,0.6,t['cubes'][2]),(4.1,0.3,1.6,1.6,0.4,green),
             (2.1,1.6,1.1,1.1,0.9,t['cubes'][0]),(3.4,1.6,0.6,0.6,1.3,t['cubes'][3]),(0.3,3.0,2.6,2.7,0.15,t['cubes'][2]),
             (3.2,3.2,2.5,1.0,0.3,green),(3.2,4.5,1.1,1.2,0.7,t['cubes'][1]),(4.6,4.5,1.1,1.2,0.5,t['cubes'][0])]
    for (x,y,w,d,h,c) in tiles: o.append(prism(p, x, y, w, d, h, c, z=0.5))
    # detection boxes (top face outlines) floating above targets
    for i,(x,y,w,d,z) in enumerate([(2.0,1.5,1.3,1.3,1.6),(4.0,0.2,1.8,1.8,1.1),(3.1,4.4,1.3,1.4,1.4)]):
        q=[p(x,y,z),p(x+w,y,z),p(x+w,y+d,z),p(x,y+d,z)]
        o.append(f'<g class="f{i+1}"><polygon points="{pts(q)}" fill="#7CFC9A" fill-opacity=".12" stroke="#5BE37D" stroke-width="2.2"/>'
                 f'<text x="{q[0][0]:.0f}" y="{q[0][1]-8:.0f}" {FONT} font-size="11" font-weight="700" fill="#5BE37D" text-anchor="middle">#{i+1:02d}</text></g>')
    # scanning drone plate
    o.append('<g class="f2">' + prism(p, 1.6, 1.6, 1.4, 1.4, 0.18, (t['ink'], t['sub'], t['line']), z=3.6) + '</g>')
    a,b = p(2.3,2.3,3.6)
    o.append(f'<line x1="{a:.0f}" y1="{b:.0f}" x2="{a:.0f}" y2="{b+120:.0f}" stroke="#5BE37D" stroke-width="2" class="dash" opacity=".8"/>')
    o.append('</svg>'); return "\n".join(o)

def echomyshow(t):
    W, H = 1200, 440
    o = card(t, W, H, "EchoMyShow: a 3D cinema and live-events booking platform with AI recommendations and sandbox checkout.",
             "PROJECT · FULL STACK + 3D", "EchoMyShow",
             ["Make a night of it.", "Discover films in 3D, ask Echo AI what to watch,",
              "pick seats in a Three.js theatre, check out in a sandbox."], ["Node.js", "Three.js", "SQLite", "Gemini", "19 pages"])
    verm = ("#F08A66", "#C65433", "#94391F")
    seat = (t['ink'], t['sub'], t['line']) if t is THEMES['dark'] else ("#FFFFFF", "#CFC4DE", "#B0A3C4")
    p = iso(860, 120, 36)
    o.append(f'<ellipse cx="900" cy="290" rx="290" ry="150" fill="url(#glow)" class="pulse"/>')
    o.append(prism(p, 0, 0, 8, 7, 0.4, (t['line'], t['bg2'], t['bg1'])))
    # screen at back (y=0 side)
    o.append(f'<g class="pulse">' + prism(p, 0.8, 0.3, 6.4, 0.3, 2.6, verm, z=0.4) + '</g>')
    # tiered rows
    for r in range(4):
        y = 2.0 + r * 1.2; z = 0.4 + r * 0.35
        o.append(prism(p, 0.6, y, 6.8, 1.2, 0.35 + 0.0, (t['line'], t['bg2'], t['bg1']), z=0.4 + r*0.35 - 0.0) if r else '')
        for c in range(7):
            col = verm if (r == 1 and c in (3, 4)) else seat
            o.append(prism(p, 0.9 + c * 0.92, y + 0.3, 0.6, 0.6, 0.45, col, z=z + (0.35 if r else 0)))
    o.append('</svg>'); return "\n".join(o)

for name, fn in [("echolens-3d", echolens), ("echomyshow-3d", echomyshow), ("hero-3d", hero), ("project-3d", project), ("stack-3d", stack), ("connect-3d", connect)]:
    for mode, t in THEMES.items():
        with open(os.path.join(ROOT, f"{name}-{mode}.svg"), "w") as f:
            f.write(fn(t))

def esc(x): return x.replace("&","&amp;").replace("<","&lt;")

def plate(t, title, kicker, heading, lines, foot=None, accent=0):
    """A raised slab with extruded edges; heading in extruded 3D lettering."""
    W = 1200; lh = 30
    H = 172 + len(lines) * lh + (44 if foot else 0)
    D = 16  # extrusion depth
    acc = t['cubes'][accent]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">',
         f'<title>{esc(title)}</title>',
         f'<defs><linearGradient id="face" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg2"]}"/><stop offset="1" stop-color="{t["bg1"]}"/></linearGradient>'
         f'<filter id="ds" x="-5%" y="-5%" width="110%" height="130%"><feDropShadow dx="0" dy="18" stdDeviation="14" flood-color="{t["shadow"]}" flood-opacity=".35"/></filter></defs>']
    x0, y0, w, h = 12, 8, W - 12 - D - 12, H - 8 - D - 12
    # extruded sides (right + bottom)
    o.append(f'<g filter="url(#ds)"><polygon points="{x0+w},{y0+10} {x0+w+D},{y0+D+10} {x0+w+D},{y0+h+D} {x0+w},{y0+h}" fill="{acc[2]}"/>'
             f'<polygon points="{x0+10},{y0+h} {x0+w},{y0+h} {x0+w+D},{y0+h+D} {x0+D+10},{y0+h+D}" fill="{acc[1]}"/>'
             f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="18" fill="url(#face)" stroke="{acc[0]}" stroke-opacity=".55" stroke-width="1.5"/></g>')
    o.append(f'<rect x="{x0+1}" y="{y0+1}" width="{w-2}" height="4" rx="2" fill="{acc[0]}" opacity=".9"/>')
    o.append(f'<text x="48" y="54" {FONT} font-size="12" font-weight="700" letter-spacing="3" fill="{t["sub"]}">{esc(kicker)}</text>')
    # extruded heading: stacked offset copies
    for i in range(4, 0, -1):
        o.append(f'<text x="{46+i*0.7:.1f}" y="{100+i*0.9:.1f}" opacity=".85" {SERIF} font-size="38" letter-spacing="-.5" fill="{acc[2] if i>1 else acc[1]}">{esc(heading)}</text>')
    o.append(f'<text x="46" y="100" {SERIF} font-size="38" letter-spacing="-.5" fill="{t["ink"]}">{esc(heading)}</text>')
    for i, l in enumerate(lines):
        o.append(f'<text x="48" y="{142+i*lh}" {FONT} font-size="18" fill="{t["ink"] if i==0 else t["sub"]}">{esc(l)}</text>')
    if foot:
        fy = 142 + len(lines) * lh + 14
        o.append(f'<g><rect x="48" y="{fy-18}" width="{len(foot)*8.4+28:.0f}" height="30" rx="8" fill="{acc[1]}"/>'
                 f'<rect x="48" y="{fy-22}" width="{len(foot)*8.4+28:.0f}" height="30" rx="8" fill="{acc[0]}"/>'
                 f'<text x="62" y="{fy-2}" {FONT} font-size="14" font-weight="700" fill="#211B30">{esc(foot)} →</text></g>')
    o.append('</svg>'); return "\n".join(o)

PLATES = {
 "about-3d": dict(accent=0, title="About Shalini", kicker="ABOUT", heading="Practical AI, built into the web.",
   lines=["Computer Science at the University of Delhi.",
          "I build web applications that put AI to practical use: reading aerial photos,",
          "recommending films, structuring resumes. Python and Django are where I started;",
          "Node.js and Three.js are where I've been spending my evenings.",
          "Internal SIH ’25 finalist  ·  AICTE MSME Campus Ambassador  ·  AI Industrial Training, InternVision ’25"]),
 "echolens-text-3d": dict(accent=2, title="About EchoLens", kicker="ECHOLENS · DETAILS", heading="A private workspace for aerial imagery.",
   lines=["Four analysis modes: general, infrastructure, agriculture and environmental.",
          "Saved reports, annotated PNG and JSON export, Redis-backed rate limits",
          "and a Docker Compose deployment."], foot="View repository"),
 "echomyshow-text-3d": dict(accent=1, title="About EchoMyShow", kicker="ECHOMYSHOW · DETAILS", heading="An evening, from idea to ticket.",
   lines=["An independent cinema and live-events platform inspired by BookMyShow: 19 pages,",
          "a Three.js theatre preview beside an accessible seat map, account-backed bookings,",
          "and Echo AI for spoiler-free, budget-aware suggestions. Listings and payments are sample data."], foot="View repository"),
 "resume-text-3d": dict(accent=0, title="About Resume Builder", kicker="RESUME BUILDER · DETAILS", heading="Where full-stack started.",
   lines=["My first full-stack Django project: dynamic forms, SQLite storage and a responsive",
          "Bootstrap interface that turns personal details, education, skills and experience",
          "into a structured resume."], foot="View repository"),
 "next-3d": dict(accent=3, title="What's next", kicker="NEXT", heading="Learning in public.",
   lines=["Data preparation, model evaluation and NLP with NumPy, pandas and scikit-learn.",
          "On my list: resume-to-job matching that shows which requirements a resume",
          "actually supports, built on top of Resume Builder."]),
 "beyond-3d": dict(accent=1, title="Beyond code and education", kicker="BEYOND CODE · EDUCATION", heading="Off the keyboard.",
   lines=["Finalist, Internal Smart India Hackathon 2025 — ENIAC Society, Dept. of Computer Science",
          "Campus Ambassador, AICTE MSME  ·  Volunteer, 12-Week Computer Literacy Programme",
          "Code Quest volunteer  ·  Graphic Team, Tech Melange 2024  ·  1st place, Inter-Departmental Volleyball 2025",
          "B.Sc. Computer Science, University of Delhi, 2023–2026",
          "InternVision AI Training  ·  GUVI × HCL DSA & System Design  ·  SQL for Analysts  ·  Splunk Ignite  ·  Network Ninja"]),
}
for _n, _cfg in PLATES.items():
    for _m, _t in THEMES.items():
        with open(os.path.join(ROOT, f"{_n}-{_m}.svg"), "w") as _f: _f.write(plate(_t, **_cfg))
print("ok")
