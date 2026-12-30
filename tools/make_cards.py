"""Builds the animated cards of the profile README. Needs Pillow.

    python3 tools/make_cards.py <folder with linkz/ and danmin-jikken/>
"""
import base64, io, json, math, sys
from html import escape
from pathlib import Path
from PIL import Image

SRC = Path(sys.argv[1])
OUT = Path(__file__).parent.parent / "cards"
LINKZ = SRC / "linkz/docs/Art/Previews"
DANMIN = SRC / "danmin-jikken/game/assets/sprites"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

def uri(im):
    b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

def strip(frames):
    w, h = frames[0].size
    s = Image.new("RGBA", (w * len(frames), h))
    for i, f in enumerate(frames): s.paste(f, (i * w, 0))
    return s

def layer(sheet, name):
    """One full-canvas layer (first frame) from an Aseprite export."""
    j = json.loads((DANMIN / f"{sheet}.json").read_text())["frames"]
    items = j.items() if isinstance(j, dict) else [(x["filename"], x) for x in j]
    v = dict(items)[f"{name}#0"]; f, s, z = v["frame"], v["spriteSourceSize"], v["sourceSize"]
    im = Image.open(DANMIN / f"{sheet}.png").convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
    c = Image.new("RGBA", (z["w"], z["h"])); c.paste(im, (s["x"], s["y"])); return c

def stack(sheet, names):
    b = layer(sheet, names[0])
    for n in names[1:]: b = Image.alpha_composite(b, layer(sheet, n))
    return b

def card(name, w, h, label, title, line, tags, accent, css, scene, bg="#0d0f14"):
    """The scene on top, a caption bar of 92 px under it."""
    y = h - 92
    chips, x = "", 22
    for t in tags:
        cw = len(t) * 7.3 + 16
        chips += f'<rect x="{x}" y="{y+59}" width="{cw:.0f}" height="20" rx="4" fill="{accent}" fill-opacity=".16"/><text x="{x+8}" y="{y+73}" font-size="12" fill="{accent}">{escape(t)}</text>'
        x += cw + 8
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}" font-family="{MONO}">
<style>image{{image-rendering:pixelated}}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath><clipPath id="s"><rect width="{w}" height="{y}"/></clipPath>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{bg}"/><g clip-path="url(#s)">{scene}</g>
<rect y="{y}" width="{w}" height="92" fill="#14171f"/><rect y="{y}" width="{w}" height="3" fill="{accent}"/>
<text x="22" y="{y+29}" font-size="18" font-weight="700" fill="#f2f0e6">{escape(title)}</text>
<text x="22" y="{y+48}" font-size="13" fill="#a9adba">{escape(line)}</text>{chips}
<path d="M{w-34} {y+20}v18l14-9z" fill="{accent}"/></g>
<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="13.5" fill="none" stroke="#ffffff" stroke-opacity=".13" stroke-width="1.5"/></svg>'''
    (OUT / f"{name}.svg").write_text(svg)
    print(name, len(svg) // 1024, "KB")

# ---------------------------------------------------------------- Danmin Jikken
def danmin():
    hall = Image.open(DANMIN / "corridor.png").convert("RGBA").crop((0, 0, 480, 270)).crop((0, 45, 480, 195))
    mayu = stack("mayu", ["hair_back", "body", "head", "eyes_open", "brows_neutral", "mouth_smile", "arm_l_clasp", "arm_r_clasp"])
    mayu = mayu.crop(mayu.getbbox()); mayu = mayu.crop((0, 0, mayu.width, min(mayu.height, 140)))
    f = json.loads((DANMIN / "finale.json").read_text())["frames"]
    kanji = stack_white()
    css = '''.t{transform:translateY(-330px);animation:t 9s infinite}.b{transform:translateY(330px);animation:b 9s infinite}
.m{opacity:0;animation:m 9s steps(1) infinite}.a{animation:a 9s steps(1) infinite}.z{opacity:0;animation:m 9s steps(1) infinite}
@keyframes t{0%,36%,46%,82%,92%,100%{transform:translateY(-330px)}39%,42%,85%,88%{transform:none}}
@keyframes b{0%,36%,46%,82%,92%,100%{transform:translateY(330px)}39%,42%,85%,88%{transform:none}}
@keyframes m{0%{opacity:0}40%{opacity:1}86%{opacity:0}}@keyframes a{0%{opacity:1}40%{opacity:0}86%{opacity:1}}'''
    scene = f'''<image href="{uri(hall)}" width="960" height="300"/>
<image class="m" href="{uri(mayu)}" x="{480-mayu.width}" y="{300-mayu.height*2}" width="{mayu.width*2}" height="{mayu.height*2}"/>
<image href="{uri(kanji)}" x="40" y="40" width="{kanji.width}" height="{kanji.height}"/>
<text x="42" y="{40+kanji.height+26}" font-size="15" letter-spacing="5" fill="#e9eae4">DANMIN JIKKEN</text>
<g font-size="34" font-weight="700" fill="#e9eae4"><text class="a" x="838" y="76">3:16</text><text class="z" x="838" y="76" fill="#c41a1a">3:17</text></g>
<path class="t" d="M0-20H960V120Q480 190 0 120Z" fill="#060606"/><path class="b" d="M0 320H960V116Q480 186 0 116Z" fill="#060606"/>'''
    card("danmin-jikken", 960, 392, "Danmin Jikken: a pixel-art hospital corridor. The eyes blink, the clock turns 3:17, and a nurse is standing there.",
         "断眠実験 Danmin Jikken", "By day you run the admissions desk of a sleep hospital. By night, don't fall asleep.", ["Go", "pixel art", "4 endings"], "#d9484a", css, scene)

def stack_white():
    k = layer("title", "logo_kanji"); k = k.crop(k.getbbox())
    w = Image.new("RGBA", k.size, (233, 234, 228, 255)); w.putalpha(k.getchannel("A")); return w

# ---------------------------------------------------------------- lizard-script
def lizard():
    fr = strip([Image.open(LINKZ / f"lizard-{i}.png").convert("RGBA") for i in range(6)])
    K, S, N, C, W = "#c792ea", "#a5d66f", "#f0b14a", "#6b7a70", "#e8efe6"
    code = [[("-~> lizards count their toes", C)], [("let", K), (" toes = [", W), ("5, 5, 5, 5", N), ("]", W)], [("let", K), (" sum = ", W), ("0", N)],
            [("for", K), (" (", W), ("let", K), (" i = ", W), ("0", N), ("; i < len(toes); i += ", W), ("1", N), (") {", W)], [("  sum += toes[i]", W)], [("}", W)],
            [("puts", K), ("(", W), ('"Liz has "', S), (" + str(sum) + ", W), ('" toes"', S), (")", W)]]
    css, body, t, T = "", "", 0.3, 11.0
    for i, l in enumerate(code):
        n = sum(len(a) for a, _ in l); d = n * 0.045; p0, p1 = t / T * 100, (t + d) / T * 100; t += d + 0.12
        css += f".k{i}{{transform:translateX(470px);animation:k{i} {T}s infinite}}@keyframes k{i}{{0%,{p0:.1f}%{{transform:none;animation-timing-function:steps({n})}}{p1:.1f}%,100%{{transform:translateX(470px)}}}}"
        spans = "".join(f'<tspan fill="{c}">{escape(a)}</tspan>' for a, c in l)
        y = 34 + i * 21
        body += f'<text x="20" y="{y}" font-size="13.5" xml:space="preserve">{spans}</text><rect class="k{i}" x="18" y="{y-15}" width="470" height="21" fill="#101a14"/>'
    p = t / T * 100
    css += f".o{{animation:o {T}s steps(1) infinite}}@keyframes o{{0%{{opacity:0}}{p:.1f}%{{opacity:1}}}}.w{{animation:w .9s steps(6) infinite}}@keyframes w{{to{{transform:translateX(-576px)}}}}.v{{transform:translateX(190px);animation:v 11s linear infinite}}@keyframes v{{from{{transform:translateX(-100px)}}to{{transform:translateX(490px)}}}}"
    scene = f'''<rect width="480" height="238" fill="#101a14"/>{body}<text class="o" x="20" y="187" font-size="13.5" fill="#7ddc7a">Liz has 20 toes</text>
<rect y="230" width="480" height="8" fill="#2f6b3a"/><g class="v"><svg y="200" width="96" height="32" viewBox="0 0 96 32"><image class="w" href="{uri(fr)}" width="576" height="32"/></svg></g>'''
    card("lizard-script", 480, 330, "lizard-script: code that counts a lizard's toes types itself, prints Liz has 20 toes, and a lizard walks by.",
         "lizard-script", "A language so easy even a lizard gets it", ["Go", "bytecode VM", "team of 3"], "#4fc96b", css, scene)

# ---------------------------------------------------------------- Linkz
def linkz():
    logo = Image.open(LINKZ / "logo.png").convert("RGBA")
    vines = strip([Image.open(LINKZ / f"vines-{i:02d}.png").convert("RGBA") for i in range(24)])
    bloom = strip([Image.open(LINKZ / f"bloom-{i}.png").convert("RGBA") for i in range(10)])
    ban = Image.open(LINKZ / "banner-final-dark-3x.png").convert("RGB").resize((200, 80), Image.NEAREST)
    return logo, vines, bloom, ban

def linkz_card(lx, ly):
    logo, vines, bloom, _ = linkz()
    css = '''.g{transform:translateX(-9200px);animation:g 9s infinite}@keyframes g{0%,6%{transform:none;animation-timing-function:steps(23)}46%,100%{transform:translateX(-9200px)}}
.f{transform:translateX(-3600px);animation:f 9s infinite}@keyframes f{0%,44%{transform:none;animation-timing-function:steps(9)}60%,100%{transform:translateX(-3600px)}}
.fo{animation:fo 9s steps(1) infinite}@keyframes fo{0%{opacity:0}44%{opacity:1}}'''
    scene = f'''<rect width="480" height="238" fill="#121212"/><g transform="translate(40 34)">
<image href="{uri(logo)}" x="{lx*2}" y="{ly*2}" width="{logo.width*2}" height="{logo.height*2}"/>
<svg width="400" height="160" viewBox="0 0 400 160"><image class="g" href="{uri(vines)}" width="9600" height="160"/></svg>
<svg class="fo" width="400" height="160" viewBox="0 0 400 160"><image class="f" href="{uri(bloom)}" width="4000" height="160"/></svg></g>
<text x="240" y="212" text-anchor="middle" font-size="13" fill="#8f8d7c">powered by lizard-script</text>'''
    card("linkz", 480, 330, "Linkz: vines grow around the pixel logo and two lilies bloom.", "Linkz", "A vector art app where the drawing is code", ["lizard-script", "vector art"], "#7a7ff0", css, scene)

# ---------------------------------------------------------------- Super Dwarf Mario Kart
CAMEL = """
..................hhh...
.................hcccc..
......cc....cc...hccec..
.....cccc..cccc..hcccccc
....ccccccccccccc.cc.ccc
....cccccccccccccccc....
...cccccccccccccccc.....
...cdcccccccccccdc......
rr.cccccccccccccc..rr...
rrrrrrrrrrrrrrrrrrrrrrr.
ryyrrrrrrrrrrrrrrrryyrr.
.kkkkrrrrrrrrrrrkkkkrr..
kkwwkkk.......kkwwkk....
kkwwkkk.......kkwwkk....
.kkkkk.........kkkk.....
""".strip("\n").split("\n")

def kart():
    pal = dict(c="#d9a35b", d="#b67f3e", h="#8a5a2b", e="#1a1420", r="#e0455e", y="#ffd23f", k="#15121f", w="#c9cbe0")
    px = "".join(f'<path d="M{x} {y}h1v1h-1z" fill="{pal[ch]}"/>' for y, r in enumerate(CAMEL) for x, ch in enumerate(r) if ch in pal)
    css, bars = "", ""
    cols = ["#ff4f79", "#ff8a3d", "#ffd23f", "#5ee08a", "#3fc7ff", "#8f7bff"]
    for i in range(24):
        h = 34 + 62 * abs(math.sin(i * 0.9) * math.cos(i * 0.37)); d = 0.45 + (i * 7 % 5) * 0.09
        bars += f'<rect class="q" x="{i*20+2}" y="{190-h:.0f}" width="16" height="{h:.0f}" fill="{cols[i*6//24]}" fill-opacity=".45" style="animation-duration:{d:.2f}s;animation-delay:-{i*.13:.2f}s"/>'
    stars = "".join(f'<rect x="{(i*73)%470+5}" y="{(i*37)%80+12}" width="2" height="2" fill="#fff" fill-opacity=".5"/>' for i in range(22))
    road = "".join(f'<rect x="{i*60}" y="208" width="34" height="5" fill="#f4e9c1"/>' for i in range(10))
    curb = "".join(f'<rect x="{i*30}" y="186" width="15" height="6" fill="{"#e0455e" if i%2 else "#f2f0e6"}"/><rect x="{i*30+15}" y="186" width="15" height="6" fill="{"#e0455e" if i%2 else "#f2f0e6"}"/>' for i in range(20))
    coins = "".join(f'<g transform="translate({330+i*150} 158)"><rect class="n" x="-7" y="-9" width="14" height="18" rx="4" fill="#ffd23f" stroke="#b67f3e" stroke-width="2"/></g>' for i in range(5))
    css = '''.q{transform-box:fill-box;transform-origin:50% 100%;animation:q .6s ease-in-out infinite alternate}@keyframes q{from{transform:scaleY(.35)}to{transform:none}}
.r{animation:r .45s linear infinite}@keyframes r{to{transform:translateX(-60px)}}.p{animation:p 2.4s linear infinite}@keyframes p{to{transform:translateX(-150px)}}
.j{animation:j .3s steps(2) infinite alternate}@keyframes j{to{transform:translateY(-3px)}}.n{animation:n .7s ease-in-out infinite alternate}@keyframes n{to{transform:scaleX(.2)}}'''
    scene = f'''<rect width="480" height="238" fill="#1a1433"/>{stars}{bars}<rect y="190" width="480" height="48" fill="#3a3560"/><g class="r">{curb}{road}</g><g class="p">{coins}</g>
<g class="j"><g transform="translate(96 150) scale(4)" shape-rendering="crispEdges">{px}</g></g>'''
    card("super-dwarf-kart", 480, 330, "Super Dwarf Mario Kart Deluxe, Camel Edition: a pixel camel drives a kart past music bars and coins.",
         "Super Dwarf Mario Kart Deluxe", "Camel Edition: songs become race tracks", ["Java", "data structures", "team of 3"], "#ffd23f", css, scene)

# ---------------------------------------------------------------- CatSync
CAT = """
..k..........k.pp.pp
.kwk........kwkpPpPp
.kwwk......kwwkppPpp
.kwwwkkkkkkwwwkpP.Pp
.kwwwwwwwwwwwwkp...p
kwwwwwwwwwwwwwwk....
kwwwwwwwwwwwwwwk....
kwwwekwwwwwwekwk....
kwwwkkwwwwwwkkwk....
kwwwkkwwwwwwkkwk....
kwnnwwwwoowwwnnk....
kwwwwwwwwwwwwwwk....
kwwwwwwwwwwwwwwk....
.kwwwwwwwwwwwwk.....
..kkkkkkkkkkkk......
""".strip("\n").split("\n")

def cat():
    pal = dict(k="#2a2233", w="#fff6ea", e="#ffffff", n="#ffb3c7", o="#ff8fab", p="#ff6fa5", P="#ffa3c4")
    px = "".join(f'<path d="M{x} {y}h1v1h-1z" fill="{pal[ch]}"/>' for y, r in enumerate(CAT) for x, ch in enumerate(r) if ch in pal)
    wave = "".join(f'<rect class="q" x="{256+i*13}" y="{118-h/2:.0f}" width="7" height="{h:.0f}" rx="3" fill="#ff9dbd" style="animation-delay:-{i*.11:.2f}s"/>' for i in range(15) for h in [24 + 62 * abs(math.sin(i * 1.7))])
    css = """.q{transform-box:fill-box;transform-origin:center;animation:q .5s ease-in-out infinite alternate}@keyframes q{from{transform:scaleY(.25)}to{transform:none}}
.h{animation:h 1.6s steps(1) infinite}@keyframes h{0%,24%,50%,78%{opacity:0}12%,36%,62%{opacity:1}}.i{animation:h 1.6s steps(1) -.25s infinite}.d{animation:d 1s steps(2) infinite alternate}@keyframes d{to{transform:translateY(4px)}}"""
    scene = f'''<rect width="480" height="238" fill="#2b1b3a"/><circle cx="118" cy="122" r="104" fill="#3a2550"/><g class="d"><g transform="translate(38 46) scale(10)" shape-rendering="crispEdges">{px}
<path d="M7 11h2v1h-2z" fill="#2a2233"/><path class="h" d="M6 11h4v2h-4z" fill="#8a2f4b"/><path class="i" d="M7 11h2v2h-2z" fill="#8a2f4b"/></g></g>{wave}'''
    card("catsync", 480, 330, "CatSync: a pixel cat with a pink bow moves its mouth to a sound wave.", "CatSync",
         "Give it sprites and a voice, and the cat talks", ["JavaScript", "Web Audio", "one file"], "#ff8fb5", css, scene, "#2b1b3a")

# ---------------------------------------------------------------- Side quests (small cards)
def mini(name, label, title, lines, tag, accent, css, scene):
    text = "".join(f'<text x="172" y="{66+i*19}" font-size="13" fill="#a9adba">{escape(l)}</text>' for i, l in enumerate(lines))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 140" width="480" height="140" role="img" aria-label="{escape(label)}" font-family="{MONO}">
<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><clipPath id="c"><rect width="480" height="140" rx="14"/></clipPath><clipPath id="s"><rect width="152" height="140"/></clipPath>
<g clip-path="url(#c)"><rect width="480" height="140" fill="#14171f"/><g clip-path="url(#s)">{scene}</g><rect x="152" width="3" height="140" fill="{accent}"/>
<text x="172" y="40" font-size="18" font-weight="700" fill="#f2f0e6">{escape(title)}</text>{text}<text x="172" y="122" font-size="12" fill="{accent}">{escape(tag)}</text><path d="M446 25v18l14-9z" fill="{accent}"/></g>
<rect x=".75" y=".75" width="478.5" height="138.5" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".13" stroke-width="1.5"/></svg>'''
    (OUT / f"{name}.svg").write_text(svg); print(name, len(svg) // 1024, "KB")

def minis():
    # Ransom Notes: paper letters pop in and wiggle
    L = [("R", 14, 22, "#e0455e", "#fff", "Georgia,serif", -8), ("a", 56, 30, "#f7f1de", "#15121f", "Impact,sans-serif", 6), ("N", 98, 20, "#15121f", "#ffd23f", "Georgia,serif", -4),
         ("s", 18, 78, "#ffd23f", "#15121f", "Impact,sans-serif", 7), ("O", 60, 82, "#3f7fd9", "#fff", "Georgia,serif", -6), ("m", 100, 76, "#f7f1de", "#e0455e", "'Courier New',monospace", 5)]
    g = "".join(f'<g transform="translate({x+19} {y+20}) rotate({r})"><g class="w" style="animation-delay:-{i*.17:.2f}s"><g class="a" style="animation-delay:{i*.22:.2f}s"><path d="M-19-18l37-2 2 38-38 3z" fill="{b}"/><text y="11" text-anchor="middle" font-size="31" font-weight="700" font-family="{f}" fill="{c}">{t}</text></g></g></g>' for i, (t, x, y, b, c, f, r) in enumerate(L))
    mini("ransom-notes", "Ransom Notes: magazine letters pop in and wiggle.", "Ransom Notes", ["Cut-out magazine letters", "for your photos and videos"], "JavaScript · runs in the browser", "#ff6b81",
         ".w{animation:w .5s steps(2) infinite alternate}@keyframes w{from{transform:rotate(-4deg)}to{transform:rotate(4deg)}}.a{animation:a 6s infinite backwards}@keyframes a{0%{transform:scale(0)}5%{transform:scale(1.25)}8%,92%{transform:none}100%{transform:scale(0)}}",
         f'<rect width="152" height="140" fill="#3b3346"/>{g}')
    # Get Me Out of Here: a plane follows a dotted route between pins
    land = ["0011100011110000", "0111110111111000", "0011100111111100", "0001000011111000", "0011000011100000", "0011100001100110", "0001100001000110", "0001000000000000"]
    dots = "".join(f'<rect x="{x*9+5}" y="{y*13+22}" width="6" height="8" fill="#2f7d6b"/>' for y, r in enumerate(land) for x, v in enumerate(r) if v == "1")
    pin = lambda x, y, c, d: f'<g transform="translate({x} {y})"><path class="n" style="animation-delay:-{d}s" d="M0 0l-6-10a7 7 0 1 1 12 0z" fill="{c}" stroke="#0b1d2a" stroke-width="1.5"/></g>'
    way = "M34 104Q50 20 112 48"
    mini("get-me-out-of-here", "Get Me Out of Here: a plane flies between pins on a pixel map.", "Get Me Out of Here", ["Skills and a pixel map for", "students applying abroad"], "Rust · Claude Code skills", "#5ee0c0",
         ".r{stroke-dasharray:4 5;animation:r 1s linear infinite}@keyframes r{to{stroke-dashoffset:-9}}.n{animation:n .8s ease-in-out infinite alternate}@keyframes n{to{transform:translateY(-5px)}}",
         f'<rect width="152" height="140" fill="#123047"/>{dots}<path class="r" d="{way}" fill="none" stroke="#f2f0e6" stroke-width="2"/>{pin(34,104,"#ffd23f",0)}{pin(112,48,"#ff6b81",.4)}{pin(74,62,"#8f9bff",.8)}<path d="M10 0L-7-7-3 0-7 7z" fill="#fff"><animateMotion dur="4s" repeatCount="indefinite" rotate="auto" path="{way}"/></path>')
    # Crafting Code: bytecode blocks stack up
    blocks = [("ba", 0, 0), ("be", 1, 0), ("ca", 2, 0), ("fe", 0, 1), ("00", 1, 1), ("ff", 0, 2)]
    col = [("#6aa84f", "#8b5e3c"), ("#7f8794", "#5d6470"), ("#4fb8c9", "#2f7f91")]
    b = "".join(f'<g class="b" style="animation-delay:{i*.35:.2f}s"><rect x="{x*40+16}" y="{100-y*40-12}" width="40" height="40" fill="{col[y][1]}"/><rect x="{x*40+16}" y="{100-y*40-12}" width="40" height="11" fill="{col[y][0]}"/><rect x="{x*40+16}" y="{100-y*40-12}" width="40" height="40" fill="none" stroke="#0b0d12" stroke-opacity=".45" stroke-width="2"/><text x="{x*40+36}" y="{100-y*40+19}" text-anchor="middle" font-size="15" font-weight="700" fill="#fff">{t}</text></g>' for i, (t, x, y) in enumerate(blocks))
    mini("crafting-code", "Crafting Code: blocks with bytecode fall and stack up.", "Crafting Code", ["A compilers talk recorded", "inside a block game"], "JVM · LLVM · WebAssembly", "#8ccf6a",
         ".b{animation:b 7s cubic-bezier(.5,0,.8,.6) infinite backwards}@keyframes b{0%{transform:translateY(-150px)}7%,93%{transform:none;opacity:1}100%{transform:none;opacity:0}}",
         f'<rect width="152" height="140" fill="#7db8e8"/><rect x="18" y="16" width="34" height="9" fill="#fff" fill-opacity=".8"/><rect x="92" y="28" width="42" height="9" fill="#fff" fill-opacity=".7"/>{b}<rect y="128" width="152" height="12" fill="#4b7f38"/>')
    # SalaFinder: rooms get booked one after another
    on = [4, 1, 11, 6, 8, 3]
    cells = "".join(f'<rect x="{i%4*32+14}" y="{i//4*32+32}" width="26" height="26" rx="4" fill="#24324d"/>' + (f'<g class="s" style="animation-delay:{on.index(i)*.6:.1f}s"><rect x="{i%4*32+14}" y="{i//4*32+32}" width="26" height="26" rx="4" fill="#4f8ff7"/><path d="M{i%4*32+20} {i//4*32+45}l5 5 9-10" fill="none" stroke="#fff" stroke-width="3"/></g>' if i in on else "") for i in range(12))
    mini("salafinder", "SalaFinder: rooms on a calendar get booked one by one.", "SalaFinder", ["Book classrooms, labs and", "courts at my university"], "React · .NET · team of 2", "#6aa5ff",
         ".s{animation:s 6s infinite backwards}@keyframes s{0%{opacity:0}5%,85%{opacity:1}95%,100%{opacity:0}}",
         f'<rect width="152" height="140" fill="#172238"/><rect x="14" y="14" width="122" height="8" rx="4" fill="#6aa5ff"/>{cells}')

# ---------------------------------------------------------------- Inventory
def inventory():
    items = [("Go", "Go", "#4cc9e8"), ("Py", "Python", "#ffd23f"), ("Jv", "Java", "#f08a4b"), ("C#", "C#", "#a77bf3"), ("TS", "TypeScript", "#4f8ff7"), ("JS", "JavaScript", "#f3dc4e"), ("Lu", "Luau", "#6aa5ff"),
             ("Re", "React", "#61dafb"), (".N", ".NET", "#9a7bff"), ("Fb", "Firebase", "#ffa63d"), ("SQ", "SQL Server", "#e06c75"), ("Rb", "Roblox Studio", "#d7dbe6"), ("As", "Aseprite", "#9fb3c8"), ("Bl", "Blender", "#f5923e")]
    n, T = len(items), len(items) * 0.9
    css = f".u{{animation:u {T}s steps(1) infinite}}.l{{opacity:0;animation:l {T}s steps(1) infinite}}@keyframes l{{0%{{opacity:1}}{100/n:.3f}%{{opacity:0}}}}@keyframes u{{"
    slots = names = ""
    for i, (a, b, c) in enumerate(items):
        x, y = 28 + i % 7 * 70, 52 + i // 7 * 70
        css += f"{i*100/n:.3f}%{{transform:translate({x-28}px,{y-52}px)}}"
        slots += f'<rect x="{x}" y="{y}" width="60" height="60" rx="6" fill="#1b1f2a" stroke="#343a4a" stroke-width="2"/><text x="{x+30}" y="{y+38}" text-anchor="middle" font-size="22" font-weight="700" fill="{c}">{escape(a)}</text>'
        names += f'<text class="l" x="28" y="216" font-size="17" fill="{c}" style="animation-delay:{i*0.9:.1f}s">&gt; {escape(b)}</text>'
    css += "}.y{animation:y 2.4s ease-in-out infinite alternate}@keyframes y{from{stroke-opacity:.35}to{stroke-opacity:1}}@media (prefers-reduced-motion:reduce){.l{opacity:0}}"
    packs = [("SKILLS4BLOXSTUDIO", "Claude Code skills for Roblox Studio", "#ff7a59"), ("ClaudeWD40", "Claude Code skills for web development", "#5ee0c0")]
    pk = ""
    for i, (a, b, c) in enumerate(packs):
        y = 52 + i * 76
        pk += f'<rect class="y" x="552" y="{y}" width="380" height="64" rx="8" fill="#1b1f2a" stroke="{c}" stroke-width="2" style="animation-delay:-{i*1.2}s"/><path d="M582 {y+14}l5 13 13 5-13 5-5 13-5-13-13-5 13-5z" fill="{c}"/><text x="612" y="{y+28}" font-size="17" font-weight="700" fill="#f2f0e6">{a}</text><text x="612" y="{y+48}" font-size="12.5" fill="#a9adba">{b}</text>'
    scene = f'<rect width="960" height="238" fill="#10131b"/><g font-size="14" fill="#a9adba" letter-spacing="2"><text x="28" y="34">INVENTORY</text><text x="552" y="34">SKILL PACKS I MAKE</text></g>{slots}{names}<rect class="u" x="28" y="52" width="60" height="60" rx="6" fill="none" stroke="#fff" stroke-width="3"/>{pk}'
    w, h = 960, 238
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Inventory: {", ".join(b for _, b, _ in items)}. Skill packs: SKILLS4BLOXSTUDIO and ClaudeWD40." font-family="{MONO}"><style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath><g clip-path="url(#c)">{scene}</g><rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".13" stroke-width="1.5"/></svg>'
    (OUT / "inventory.svg").write_text(svg); print("inventory", len(svg) // 1024, "KB")

def logo_place():
    """Finds where the logo sits inside the finished banner."""
    logo, _, _, ban = linkz(); L, B = logo.load(), ban.load(); best = (-1, 0, 0)
    pts = [(x, y) for x in range(0, logo.width, 2) for y in range(0, logo.height, 2) if L[x, y][3] > 200]
    for oy in range(0, 80 - logo.height + 1):
        for ox in range(0, 200 - logo.width + 1):
            s = sum(B[ox + x, oy + y] == L[x, y][:3] for x, y in pts)
            if s > best[0]: best = (s, ox, oy)
    print("logo at", best, "of", len(pts)); return best[1:]

OUT.mkdir(exist_ok=True)
danmin(); lizard(); linkz_card(*logo_place()); kart(); cat(); minis(); inventory()
