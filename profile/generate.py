#!/usr/bin/env python3
"""Generate Sayeem3051 profile README cards v2: bold colour-block design, animated.
Original code. Layout/design language inspired by a reference profile; all data is Sayeem's."""
import html, itertools, json, pathlib, re

OUT = pathlib.Path(__file__).parent / "dist" / "cards"
_data_file = pathlib.Path(__file__).parent / "data.json"
DATA = json.loads(_data_file.read_text()) if _data_file.exists() else {}
OUT.mkdir(parents=True, exist_ok=True)
_counter = itertools.count()

LIGHT = dict(bg="#f7f5ef", card="#141416", ink="#141416", muted="#6f6c66", line="#e2ddd1", sub="#54514b")
DARK = dict(bg="#141416", card="#141416", ink="#fbfaf5", muted="#a9a69f", line="#2c2c33", sub="#a9a69f")
LIME, PURPLE, ORANGE, BLUE, TEAL, DARKBG = "#c8f25a", "#5b34f2", "#ffb21e", "#2f9bff", "#2ee6c8", "#0d0d10"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "Arial,Helvetica,sans-serif"

def esc(s): return html.escape(str(s), quote=True)

STYLE = """<style>
.rise{animation:rise .7s cubic-bezier(.2,.8,.2,1) both}
.fade{animation:fade .9s ease-out both}
.pop{transform-box:fill-box;transform-origin:center;animation:pop .55s cubic-bezier(.3,1.4,.5,1) both}
.growx{transform-box:fill-box;transform-origin:0 50%;animation:growx .9s cubic-bezier(.2,.8,.2,1) both}
.growy{transform-box:fill-box;transform-origin:50% 100%;animation:growy .8s cubic-bezier(.2,.8,.2,1) both}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.2s ease-in-out infinite alternate}
.floaty{animation:floaty 5s ease-in-out infinite alternate}
.spin{transform-box:fill-box;transform-origin:center;animation:spin 16s linear infinite}
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:translateY(0)}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{from{opacity:0;transform:scale(.55)}60%{opacity:1;transform:scale(1.06)}to{opacity:1;transform:scale(1)}}
@keyframes growx{from{opacity:0;transform:scaleX(0)}to{opacity:1;transform:scaleX(1)}}
@keyframes growy{from{opacity:0;transform:scaleY(0)}to{opacity:1;transform:scaleY(1)}}
@keyframes pulse{from{opacity:.55;transform:scale(.82)}to{opacity:1;transform:scale(1.18)}}
@keyframes floaty{from{transform:translateY(0)}to{transform:translateY(-12px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""

def animate(body):
    n = [0]
    def delay():
        n[0] += 1
        return min(n[0] * 0.055, 1.25)
    def text_repl(m):
        tag = m.group(0)
        if 'class=' in tag: return tag
        return tag.replace('<text ', f'<text class="rise" style="animation-delay:{delay():.2f}s" ', 1)
    body = re.sub(r'<text [^>]*>', text_repl, body)
    def rect_repl(m):
        tag = m.group(0)
        if 'class=' in tag: return tag
        w = float(re.search(r'width="([0-9.]+)"', tag).group(1))
        h = float(re.search(r'height="([0-9.]+)"', tag).group(1))
        cls = "fade" if w > 400 and h > 80 else ("growx" if w > 90 and h <= 42 else "pop")
        return tag.replace('<rect ', f'<rect class="{cls}" style="animation-delay:{delay():.2f}s" ', 1)
    body = re.sub(r'<rect [^>]+/>', rect_repl, body)
    def circle_repl(m):
        tag = m.group(0)
        if 'class=' in tag: return tag
        return tag.replace('<circle ', f'<circle class="pulse" style="animation-delay:{delay():.2f}s" ', 1)
    body = re.sub(r'<circle [^>]+/>', circle_repl, body)
    return body

def svg(w, h, label, body):
    if w >= 300 and h >= 120:
        body += sparkle(w-36, h-36, 11, LIME, "spin")
        body += f'<circle class="pulse" cx="{w-62}" cy="{h-36}" r="4" fill="{ORANGE}"/>'
    cid = f"c{next(_counter)}"
    clipped = (f'<defs><clipPath id="{cid}"><rect x="8" y="8" width="{w-16}" height="{h-16}" rx="30"/></clipPath></defs>'
               f'<g clip-path="url(#c{cid[1:]})">{body}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}"><title>{esc(label)}</title>{STYLE}{animate(clipped)}</svg>\n')

def save(name, label, make):
    for suffix, p in (("light", LIGHT), ("dark", DARK)):
        w, h, body = make(p)
        (OUT / f"{name}-{suffix}.svg").write_text(svg(w, h, label, body))

def T(x, y, s, size=16, fill="#141416", weight=400, family=SANS, anchor="start", spacing=None):
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{sp}>{esc(s)}</text>'

def bg(w, h, fill):
    return f'<rect x="8" y="8" width="{w-16}" height="{h-16}" rx="30" fill="{fill}"/>'

def sparkle(cx, cy, r, fill, cls="pop"):
    return (f'<path class="{cls}" d="M{cx} {cy-r} Q{cx+r*.18} {cy-r*.18} {cx+r} {cy} Q{cx+r*.18} {cy+r*.18} {cx} {cy+r} '
            f'Q{cx-r*.18} {cy+r*.18} {cx-r} {cy} Q{cx-r*.18} {cy-r*.18} {cx} {cy-r} Z" fill="{fill}"/>')

def wave(x, y, w, color, amp=7):
    pts, step = [], 14
    for i in range(int(w/step)+1):
        pts.append(f"{'M' if i==0 else 'L'}{x+i*step} {y + (amp if i % 2 else -amp)}")
    return f'<path class="fade" d="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>'

def dots(x, y, cols, rows, color, gap=17, r=3.4):
    out = []
    for j in range(rows):
        for i in range(cols):
            op = 0.25 + ((i*7 + j*13) % 10) / 13
            out.append(f'<circle cx="{x+i*gap}" cy="{y+j*gap}" r="{r}" fill="{color}" opacity="{op:.2f}"/>')
    return "".join(out)

def rings(cx, cy, radii, color="#26262e"):
    return "".join(f'<circle class="fade" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="1.5"/>' for r in radii)

def arrow(cx, cy, fill="#0d0d10", color="#fbfaf5", r=17):
    return (f'<circle class="pulse" cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'
            f'<path class="fade" d="M{cx-6} {cy+6} L{cx+6} {cy-6} M{cx-1} {cy-7} L{cx+7} {cy-7} L{cx+7} {cy+1}" '
            f'fill="none" stroke="{color}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')

def check(cx, cy):
    return (f'<circle class="pop" cx="{cx}" cy="{cy}" r="13" fill="{TEAL}"/>'
            f'<path class="fade" d="M{cx-6} {cy} L{cx-1.5} {cy+5} L{cx+7} {cy-5}" fill="none" stroke="#0d0d10" '
            f'stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>')

def wrap(s, n):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    return lines

# ---------------- hero ----------------
def hero(p):
    b = bg(900, 440, DARKBG) + rings(672, 248, (96, 132, 168, 204, 240))
    b += f'<circle class="floaty" cx="688" cy="240" r="116" fill="{LIME}"/>'
    b += f'<rect class="pop" x="548" y="292" width="108" height="108" rx="26" fill="{PURPLE}" transform="rotate(-12 602 346)"/>'
    b += f'<path class="fade" d="M892 300 A150 150 0 0 0 742 432 L892 432 Z" fill="{ORANGE}"/>'
    b += sparkle(530, 150, 13, LIME) + sparkle(792, 352, 24, "#ffffff", "spin")
    b += f'<rect x="516" y="40" width="340" height="34" rx="17" fill="{LIME}"/><circle cx="540" cy="57" r="6" fill="{DARKBG}"/>'
    b += T(556, 62, "OPEN TO CLOUD ENGINEER ROLES", 13, DARKBG, 700, MONO, spacing=1.2)
    b += T(48, 66, "GITHUB.COM/SAYEEM3051", 14, LIME, 700, MONO, spacing=2.5)
    b += T(44, 162, "Abkari", 98, "#fbfaf5", 800) + T(44, 258, "Sayeem", 98, LIME, 800)
    b += T(48, 302, "Cloud & AI Developer", 27, "#fbfaf5", 700)
    b += T(48, 332, "I build, deploy and troubleshoot cloud systems.", 16.5, "#a9a69f")
    for x, w, label in ((48, 224, "AWS · Linux · Docker"), (286, 252, "Python · GitHub Actions")):
        b += f'<rect x="{x}" y="352" width="{w}" height="34" rx="17" fill="#25252b"/>'
        b += T(x+w/2, 374, label, 14, "#fbfaf5", 600, anchor="middle")
    b += T(48, 414, "Bengaluru, India · saeemabkari6@gmail.com", 13.5, "#8a867d", 400, MONO)
    return 900, 440, b
save("hero-v2", "Abkari Sayeem, Cloud and AI Developer, open to cloud engineer roles", hero)

# ---------------- stats (purple) / activity (lime) ----------------
def stats(p):
    b = bg(450, 560, PURPLE)
    b += T(38, 62, "GITHUB · SINCE 2024", 13, LIME, 700, MONO, spacing=2) + sparkle(392, 168, 17, LIME)
    b += T(34, 172, str(DATA.get("public_repos", 48)), 118, "#ffffff", 800)
    b += T(38, 212, "public repositories", 24, "#ffffff", 700)
    b += T(38, 242, f'{DATA.get("original_projects", 19)} original projects · {DATA.get("forks_of_others", 29)} forks', 15, "#cfc4ff", 500, MONO)
    bars = [("Py", 13), ("JS", 3), ("TS", 3), ("HTML", 1), ("Nb", 1)]
    x = 42
    for label, v in bars:
        h = 22 + v * 6
        b += f'<rect class="growy" x="{x}" y="{356-h}" width="34" height="{h}" rx="9" fill="{"#c8f25a" if label=="Py" else "#8f76ff"}"/>'
        b += T(x+17, 380, label, 12, "#cfc4ff", 600, MONO, "middle")
        x += 76
    tiles = [("FOLLOWERS", str(DATA.get("followers", 9))), ("FOLLOWING", str(DATA.get("following", 7))),
             ("STARS EARNED", str(DATA.get("stars_earned", 6))), ("FORKS", str(DATA.get("forks_earned", 2))),
             ("ISSUES FILED", "3"), ("SINCE", "2024")]
    for i, (k, v) in enumerate(tiles):
        tx, ty = 38 + (i % 3) * 130, 404 + (i // 3) * 74
        b += f'<rect x="{tx}" y="{ty}" width="118" height="62" rx="14" fill="#6d4bff"/>'
        b += T(tx+14, ty+24, k, 10.5, "#cfc4ff", 700, MONO, spacing=0.5)
        b += T(tx+14, ty+52, v, 25, "#ffffff", 800)
    return 450, 560, b
save("stats", "48 public repositories, 9 followers, 6 stars earned, on GitHub since 2024", stats)

def activity(p):
    b = bg(450, 560, LIME)
    b += T(38, 62, "OPEN SOURCE · EVERY DAY", 13, "#3d4d12", 700, MONO, spacing=2) + wave(330, 56, 84, DARKBG)
    b += T(34, 158, "Daily", 86, DARKBG, 800)
    b += T(38, 196, "one real commit a day", 19, "#3d4d12", 700, MONO)
    b += f'<rect x="38" y="216" width="216" height="46" rx="23" fill="{DARKBG}"/>'
    b += T(146, 246, "Always Building", 20, LIME, 800, anchor="middle")
    b += f'<circle class="fade" cx="362" cy="140" r="42" fill="none" stroke="{DARKBG}" stroke-width="10"/>'
    b += T(362, 154, "3", 36, DARKBG, 800, anchor="middle")
    b += T(362, 206, "ISSUES FILED", 11, "#3d4d12", 700, MONO, "middle", 1)
    b += T(362, 230, "in repos I", 15, DARKBG, 600, anchor="middle") + T(362, 252, "don't own", 15, DARKBG, 600, anchor="middle")
    b += dots(44, 300, 22, 3, DARKBG, gap=17, r=3.2)
    y = 392
    for repo, num in (("mitmproxy/mitmproxy", "#8801"), ("prometheus/client_python", "#1332"), ("docker/docker-py", "#3485")):
        b += check(54, y-6) + T(80, y, repo, 16.5, DARKBG, 700) + T(414, y, num, 14, "#3d4d12", 700, MONO, "end")
        y += 46
    b += T(38, 536, "Preparing for Google Summer of Code 2027", 14.5, "#3d4d12", 600, MONO)
    return 450, 560, b
save("activity", "Daily open source contributor, 3 issues filed, preparing for GSoC 2027", activity)

# ---------------- languages (blue) ----------------
def languages(p):
    palette = [LIME, DARKBG, ORANGE, "#ffffff", PURPLE]
    raw = DATA.get("languages") or [["Python", 62], ["JavaScript", 14], ["TypeScript", 14], ["HTML", 5], ["Jupyter Notebook", 5]]
    data = [(name.replace("Jupyter Notebook", "Jupyter"), pct, palette[i % len(palette)]) for i, (name, pct) in enumerate(raw)]
    b = bg(900, 340, BLUE)
    b += f'<path class="fade" d="M892 8 L892 168 A160 160 0 0 1 732 8 Z" fill="{ORANGE}"/>'
    b += f'<rect class="pop" x="596" y="66" width="150" height="40" rx="20" fill="{LIME}" transform="rotate(-24 671 86)"/>'
    b += sparkle(764, 196, 30, "#ffffff", "spin") + dots(520, 52, 6, 4, "#0d4d80", gap=16, r=3)
    b += T(44, 64, "LANGUAGES · WHAT I BUILD WITH MOST", 13.5, "#083a63", 700, MONO, spacing=2)
    b += T(40, 172, data[0][0], 96, DARKBG, 800) + T(452, 172, f"{data[0][1]}%", 50, "#ffffff", 800)
    x = 44
    for name, pct, color in data:
        w = 812 * pct / 100
        b += f'<rect x="{x}" y="208" width="{max(w-8,14)}" height="26" rx="13" fill="{color}"/>'
        x += w
    x, y = 44, 278
    for name, pct, color in data:
        label = f"{name} {pct}%"
        if x + len(label) * 10 > 860:
            x, y = 44, y + 36
        b += f'<rect x="{x}" y="{y-14}" width="16" height="16" rx="4" fill="{color}"/>'
        b += T(x+24, y, label, 17, DARKBG, 700)
        x += 24 + len(label) * 10.2 + 36
    return 900, 340, b
save("languages", "Top language Python 62 percent, JavaScript 14, TypeScript 14, HTML 5, Jupyter 5", languages)

# ---------------- history (orange) / merges (dark) ----------------
def history(p):
    b = bg(450, 430, "#ff7a3d") + sparkle(388, 92, 20, PURPLE)
    b += T(38, 62, "JOURNEY · SINCE 2024", 13, "#6b2d08", 700, MONO, spacing=2)
    b += T(34, 168, "2026", 104, DARKBG, 800)
    b += T(38, 210, "BCA (AI) graduate", 25, DARKBG, 800)
    b += T(38, 240, "from first repo to open source", 15.5, "#6b2d08", 500, MONO)
    b += ('<path class="fade" d="M44 372 C140 366 190 330 238 318 C300 302 340 268 402 252 L402 402 L44 402 Z" fill="#e85f1f"/>'
          '<path class="fade" d="M44 372 C140 366 190 330 238 318 C300 302 340 268 402 252" fill="none" stroke="#0d0d10" stroke-width="3.5"/>')
    for cx, cy, yr, label in ((44, 372, "'24", "joined"), (238, 318, "'25", "Labmentix"), (402, 252, "'26", "graduate")):
        b += f'<circle cx="{cx}" cy="{cy}" r="8" fill="{PURPLE if yr=="\'26" else "#ff7a3d"}" stroke="{DARKBG}" stroke-width="3"/>'
        b += T(cx, 420, yr, 13, "#6b2d08", 700, MONO, "middle")
    return 450, 430, b
save("history", "Journey: joined GitHub 2024, Labmentix internship 2025, BCA AI graduate 2026", history)

def merges(p):
    b = bg(450, 430, DARKBG)
    b += T(38, 62, "LATEST ISSUES", 13, TEAL, 700, MONO, spacing=2)
    b += T(414, 62, "upstream, live", 13, "#8a867d", 400, MONO, "end")
    items = [("block_list accepts status codes that", "are not three digits", "mitmproxy/mitmproxy #8801 · today"),
             ("empty metric name accepted via", "__name__ label", "prometheus/client_python #1332"),
             ("parse_env_file rejects indented", "comment lines", "docker/docker-py #3485")]
    b += f'<path class="fade" d="M52 104 L52 372" stroke="#33333c" stroke-width="2" stroke-dasharray="3 7"/>'
    y = 118
    for l1, l2, meta in items:
        b += check(52, y-6)
        b += T(84, y, l1, 17.5, "#fbfaf5", 700) + T(84, y+26, l2, 17.5, "#fbfaf5", 700)
        b += T(84, y+54, meta, 13.5, "#8a867d", 400, MONO)
        y += 104
    b += T(38, 404, "Fixes ready · PRs after maintainer reply", 13.5, TEAL, 600, MONO)
    return 450, 430, b
save("merges", "Latest open source issues in mitmproxy, prometheus and docker-py", merges)

# ---------------- oss (teal) / graph (dark) ----------------
def oss(p):
    b = bg(900, 300, TEAL) + wave(500, 58, 84, DARKBG) + sparkle(620, 58, 12, DARKBG)
    b += T(44, 62, "OPEN SOURCE · REPOS I DON'T OWN", 13.5, "#07594a", 700, MONO, spacing=2)
    b += T(40, 184, "3", 118, DARKBG, 800)
    b += T(140, 140, "open-source", 34, DARKBG, 800) + T(140, 182, "issues filed", 34, DARKBG, 800)
    b += T(44, 226, "with tested fixes ready", 16, "#07594a", 600)
    x = 44
    for chip in ("mitmproxy", "prometheus", "docker-py"):
        w = 34 + len(chip) * 9.5
        b += f'<rect x="{x}" y="244" width="{w}" height="34" rx="17" fill="{DARKBG}"/>'
        b += T(x+w/2, 266, chip, 14.5, LIME, 700, MONO, "middle")
        x += w + 12
    b += f'<rect x="596" y="86" width="262" height="168" rx="18" fill="#25c9ab"/>'
    b += T(620, 118, "TOP REPOS", 12, "#07594a", 700, MONO, spacing=2)
    y = 152
    for repo, n in (("mitmproxy", "1 issue"), ("prometheus", "1 issue"), ("docker-py", "1 issue")):
        b += T(620, y, repo, 16, DARKBG, 700) + T(834, y, n, 13.5, "#07594a", 600, MONO, "end")
        b += f'<path class="fade" d="M620 {y+14} L834 {y+14}" stroke="#1aa88c" stroke-width="1.5"/>'
        y += 42
    return 900, 300, b
save("oss", "3 open source issues filed in mitmproxy, prometheus and docker-py", oss)

def graph(p):
    b = bg(900, 300, DARKBG)
    b += T(44, 62, "FOCUS · LAST 12 MONTHS", 13.5, "#8a867d", 700, MONO, spacing=2)
    b += T(856, 62, "GSoC 2027 target", 15, LIME, 700, MONO, "end")
    b += T(42, 122, "Cloud · AI · Linux", 46, "#fbfaf5", 800)
    rows = [("Cloud Support", 0.92, LIME), ("AI & GenAI", 0.84, TEAL), ("Open Source", 0.78, PURPLE), ("Linux & Docker", 0.7, ORANGE)]
    y = 162
    for label, frac, color in rows:
        b += T(44, y+5, label, 16, "#fbfaf5", 700)
        b += f'<rect x="230" y="{y-13}" width="626" height="20" rx="10" fill="#25252b"/>'
        b += f'<rect x="230" y="{y-13}" width="{626*frac:.0f}" height="20" rx="10" fill="{color}"/>'
        y += 36
    return 900, 300, b
save("graph", "Focus areas: cloud support, AI, open source, Linux and Docker", graph)

# ---------------- now / experience / education ----------------
def now(p):
    dark = p is DARK
    b = bg(900, 340, DARKBG if dark else "#f7f5ef")
    ink = "#fbfaf5" if dark else DARKBG
    muted = "#8a867d" if dark else "#6f6c66"
    b += f'<rect class="growy" x="38" y="42" width="6" height="256" rx="3" fill="{LIME if dark else "#5c8f00"}"/>'
    b += T(66, 70, "NOW", 15, LIME if dark else "#5c8f00", 800, MONO, spacing=3)
    b += T(128, 70, "currently", 17, muted, 500, MONO)
    rows = [("BUILDING", "Cloud & AI projects, open-source fixes"),
            ("OPEN SOURCE", "Contributing daily · one real commit a day"),
            ("LEARNING", "AWS, Linux, Docker, cloud support"),
            ("LOOKING FOR", "IT / Cloud Support · Bengaluru or Remote (India)"),
            ("LATEST", "mitmproxy#8801 · block_list status-code bug")]
    y = 122
    for k, v in rows:
        b += T(66, y, k, 13, muted, 700, MONO, spacing=1) + T(252, y, v, 19, ink, 700)
        y += 46
    return 900, 340, b
save("now", "Now: building cloud and AI projects, contributing daily, looking for IT and cloud support roles", now)

def experience(p):
    dark = p is DARK
    b = bg(450, 390, DARKBG if dark else "#f7f5ef")
    ink = "#fbfaf5" if dark else DARKBG
    muted = "#8a867d" if dark else "#6f6c66"
    b += f'<path class="fade" d="M442 390 A110 110 0 0 0 332 280 L442 390 Z" fill="{PURPLE}"/>'
    b += T(38, 60, "EXPERIENCE", 13, muted, 700, MONO, spacing=2)
    b += T(414, 96, "2", 62, LIME if dark else "#5c8f00", 800, anchor="end")
    b += T(414, 122, "ROLES SO FAR", 10.5, muted, 700, MONO, "end", 1)
    items = [("Labmentix", "Intern · Apr – Oct 2025", "Data Science certificate"),
             ("Open Source", "Contributor · 2026 – present", "Cloud, DevOps & Python repos"),
             ("Cloud & AI Projects", "Builder · 2024 – present", "19 original public projects")]
    b += f'<path class="fade" d="M50 150 L50 340" stroke="#33333c" stroke-width="2"/>'
    y = 162
    for title, meta, sub in items:
        b += f'<circle cx="50" cy="{y-6}" r="8" fill="{PURPLE}" stroke="{LIME}" stroke-width="2.5"/>'
        b += T(76, y, title, 20, ink, 800) + T(76, y+26, meta, 13.5, muted, 500, MONO) + T(76, y+50, sub, 14.5, muted)
        y += 82
    return 450, 390, b
save("experience", "Experience: Labmentix intern, open source contributor, cloud and AI project builder", experience)

def education(p):
    dark = p is DARK
    b = bg(450, 390, DARKBG if dark else "#f7f5ef") + rings(442, 8, (46, 78, 110), "#8a5a12" if dark else "#e2c98f")
    ink = "#fbfaf5" if dark else DARKBG
    muted = "#8a867d" if dark else "#6f6c66"
    b += T(38, 60, "EDUCATION", 13, muted, 700, MONO, spacing=2)
    b += T(38, 108, "BCA, Artificial Intelligence", 23, ink, 800)
    b += T(38, 138, "Mangaluru · 2026", 15, muted, 500, MONO)
    b += T(414, 218, "AI", 66, LIME if dark else "#5c8f00", 800, anchor="end")
    b += T(38, 196, "CERTIFICATES & BADGES", 12, muted, 700, MONO, spacing=1.5)
    y = 232
    for item in ("Data Science certificate · Labmentix", "Layer5 Design Pioneer badge", "AWS · Linux · Docker · in progress"):
        b += f'<circle cx="46" cy="{y-5}" r="4.5" fill="{PURPLE}"/>'
        b += T(64, y, item, 16, ink, 600)
        y += 40
    b += T(38, 360, "and counting", 14, muted, 500, MONO)
    return 450, 390, b
save("education", "BCA in Artificial Intelligence 2026, Data Science certificate, Layer5 badge", education)

def more(label, color):
    def make(p):
        b = bg(450, 92, DARKBG)
        b += T(38, 58, label, 19, "#fbfaf5", 700) + arrow(398, 46, color, DARKBG, 19)
        return 450, 92, b
    return make
save("more-certs", "Layer5 Design Pioneer badge", more("Layer5 Design Pioneer badge", PURPLE))
save("more-experience", "Full profile on LinkedIn", more("Full profile on LinkedIn", LIME))

# ---------------- headings / projects / shipped ----------------
def head(title, sub):
    def make(p):
        b = bg(900, 104, DARKBG) + sparkle(52, 52, 14, LIME, "spin")
        b += T(82, 64, title, 30, "#fbfaf5", 800)
        b += T(856, 60, sub, 13.5, "#8a867d", 400, MONO, "end")
        return 900, 104, b
    return make
save("head-projects", "Featured projects", head("Featured projects", "6 pieces · click a card to open it"))
save("head-shipped", "Recently shipped", head("Recently shipped", "latest pushes · public repos"))
save("head-writing", "Portfolio", head("Portfolio", "github.com/Sayeem3051"))
save("head-connect", "Connect", head("Connect", "say hi anywhere"))

PROJECTS = [
    ("python-context-engineer", "Perfect LLM context from your Python codebase, automatically", "Python", LIME),
    ("document-analysis", "Ask questions on PDFs with LLM-powered Q&A and summaries", "Python · LangChain", PURPLE),
    ("rag-interview-assistant", "RAG assistant that helps prepare for interviews", "Python · RAG", BLUE),
    ("Taskpilot-cloud-deployment", "TaskPilot app deployed on the cloud", "JavaScript · Cloud", "#ff7a3d"),
    ("samcart-cloud-deployment", "E-commerce app with cloud deployment on AWS", "TypeScript · AWS", TEAL),
    ("Federated_Learning_CAIAS", "Federated learning project with a web interface", "HTML · ML", ORANGE),
]
def project_card(name, desc, meta, color):
    def make(p):
        dark = p is DARK
        b = bg(450, 350, DARKBG if dark else "#ffffff")
        ink = "#fbfaf5" if dark else DARKBG
        muted = "#8a867d" if dark else "#6f6c66"
        b += f'<rect x="24" y="24" width="402" height="138" rx="20" fill="{color}"/>'
        b += T(48, 126, name[0].upper(), 76, DARKBG, 800)
        b += wave(300, 128, 84, DARKBG, 6) + arrow(392, 56, DARKBG, "#ffffff", 18)
        y = 212
        for part in wrap(name, 25)[:2]:
            b += T(36, y, part, 24, ink, 800); y += 30
        for part in wrap(desc, 36)[:2]:
            b += T(36, y+4, part, 15.5, muted); y += 23
        b += f'<circle cx="44" cy="318" r="6" fill="{color}"/>'
        b += T(60, 324, meta, 14, muted, 600, MONO)
        b += f'<rect x="346" y="302" width="68" height="28" rx="14" fill="{LIME}"/>'
        b += T(380, 321, "OPEN", 12.5, DARKBG, 800, MONO, "middle", 1)
        return 450, 350, b
    return make
for name, desc, meta, color in PROJECTS:
    save(f"project-{name.lower()}", f"{name}: {desc}", project_card(name, desc, meta, color))

SHIPPED = [
    ("python-context-engineer", "LLM context builder for Python codebases", "Python", "DEC 2026"),
    ("Taskpilot-cloud-deployment", "TaskPilot deployed on the cloud", "JavaScript", "DEC 2026"),
    ("Portfolio", "Personal portfolio website", "TypeScript", "AUG 2026"),
    ("samcart-cloud-deployment", "E-commerce cloud deployment", "TypeScript", "JUL 2026"),
    ("Federated_Learning_CAIAS", "Federated learning project", "HTML", "MAR 2026"),
    ("movie-streaming", "Movie streaming web app", "TypeScript", "FEB 2026"),
]
def shipped_card(name, desc, lang, when):
    def make(p):
        dark = p is DARK
        b = bg(450, 236, DARKBG if dark else "#ffffff")
        ink = "#fbfaf5" if dark else DARKBG
        muted = "#8a867d" if dark else "#6f6c66"
        b += T(36, 56, when, 12.5, LIME if dark else "#5c8f00", 700, MONO, spacing=1.5)
        b += arrow(398, 50, "#25252b" if dark else "#e8e4d8", "#fbfaf5" if dark else DARKBG, 17)
        y = 104
        for part in wrap(name, 27)[:2]:
            b += T(36, y, part, 22, ink, 800); y += 28
        for part in wrap(desc, 38)[:2]:
            b += T(36, y+2, part, 14.5, muted); y += 21
        b += T(36, 212, lang, 13.5, muted, 600, MONO)
        return 450, 236, b
    return make
for name, desc, lang, when in SHIPPED:
    save(f"repo-{name.lower()}", f"{name}: {desc}, updated {when}", shipped_card(name, desc, lang, when))

# ---------------- blog / stack / connect / footer ----------------
def blog(p):
    dark = p is DARK
    b = bg(900, 210, DARKBG if dark else "#f7f5ef")
    ink = "#fbfaf5" if dark else DARKBG
    b += f'<path class="fade" d="M892 84 A126 126 0 0 0 766 202 L892 202 Z" fill="{ORANGE}"/>'
    b += sparkle(820, 150, 16, DARKBG)
    b += T(44, 64, "PORTFOLIO", 13, LIME if dark else "#5c8f00", 700, MONO, spacing=2.5)
    b += T(42, 118, "Building cloud, AI and open source in public", 29, ink, 800)
    b += T(44, 162, "github.com/Sayeem3051/Portfolio", 16, "#8a867d", 500, MONO)
    return 900, 210, b
save("blog", "Portfolio: building cloud, AI and open source in public", blog)

def stack(p):
    dark = p is DARK
    b = bg(900, 430, DARKBG if dark else "#f7f5ef") + rings(892, 422, (70, 112, 154), "#8a5a12" if dark else "#e2c98f")
    ink = "#fbfaf5" if dark else DARKBG
    muted = "#8a867d" if dark else "#6f6c66"
    b += f'<path class="fade" d="M892 300 A122 122 0 0 0 770 422 L892 422 Z" fill="{ORANGE}"/>'
    b += T(44, 68, "Tech stack", 36, ink, 800)
    b += T(856, 64, "22 tools · daily drivers", 14, muted, 400, MONO, "end")
    rows = [("CLOUD & SUPPORT", [("AWS", "#ff9900"), ("Linux", "#f5c518"), ("Docker", "#2496ed"),
                                  ("Actions", "#2088ff"), ("Network", "#2ee6c8"), ("Windows", "#00adef")]),
            ("LANGUAGES", [("Python", "#3776ab"), ("JS", "#f7df1e"), ("TS", "#3178c6"),
                           ("SQL", "#e38c00"), ("Bash", "#4eaa25")]),
            ("AI / ML", [("TensorFlow", "#ff6f00"), ("PyTorch", "#ee4c2c"), ("sklearn", "#f7931e"),
                         ("LangChain", "#1c8a5a"), ("OpenCV", "#5c3ee8")]),
            ("WEB & TOOLS", [("Flask", "#3a3a42"), ("FastAPI", "#009688"), ("Streamlit", "#ff4b4b"),
                             ("Git", "#f05033"), ("MySQL", "#4479a1"), ("Supabase", "#3ecf8e")])]
    y = 104
    for label, items in rows:
        b += T(44, y+34, label, 12.5, muted, 700, MONO, spacing=1)
        x = 238
        for name, color in items:
            b += f'<rect x="{x}" y="{y}" width="86" height="54" rx="14" fill="{color}"/>'
            size = 14 if len(name) <= 7 else 11.5
            b += T(x+43, y+34, name, size, "#ffffff" if color not in ("#f7df1e", "#f5c518") else DARKBG, 800, anchor="middle")
            x += 98
        y += 76
    return 900, 430, b
save("stack", "Tech stack: AWS, Linux, Docker, Python, Flask, TensorFlow, PyTorch and more", stack)

SOCIALS = [("github", "GitHub", "Sayeem3051", "G"), ("linkedin", "LinkedIn", "in/sayeem3051", "in"),
           ("email", "Email", "saeemabkari6@gmail.com", "@"), ("portfolio", "Portfolio", "Sayeem3051/Portfolio", "P")]
def social(label, value, glyph):
    def make(p):
        dark = p is DARK
        b = bg(450, 128, DARKBG if dark else "#ffffff")
        ink = "#fbfaf5" if dark else DARKBG
        muted = "#8a867d" if dark else "#6f6c66"
        b += f'<circle class="pop" cx="62" cy="64" r="27" fill="{"#fbfaf5" if dark else DARKBG}"/>'
        b += T(62, 73, glyph, 20, DARKBG if dark else "#fbfaf5", 800, anchor="middle")
        b += T(108, 60, label, 21, ink, 800)
        b += T(108, 90, value, 14 if len(value) < 24 else 12.5, muted, 400, MONO)
        return 450, 128, b
    return make
for key, label, value, glyph in SOCIALS:
    save(f"social-{key}", f"{label}: {value}", social(label, value, glyph))

def footer(p):
    b = bg(900, 320, DARKBG) + wave(392, 66, 98, ORANGE)
    b += f'<circle class="floaty" cx="762" cy="146" r="98" fill="{LIME}"/>'
    b += f'<rect class="pop" x="560" y="238" width="118" height="34" rx="17" fill="{ORANGE}" transform="rotate(32 619 255)"/>'
    b += sparkle(842, 52, 16, "#ffffff", "spin")
    b += T(48, 72, "LET'S TALK", 14, LIME, 700, MONO, spacing=3)
    b += T(46, 152, "Let's build something", 54, "#fbfaf5", 800)
    b += T(46, 214, "together.", 54, LIME, 800)
    b += T(48, 276, "saeemabkari6@gmail.com · github.com/Sayeem3051", 15.5, "#8a867d", 400, MONO)
    return 900, 320, b
save("footer", "Let's build something together", footer)

for key, label in (("email", "Email me"), ("linkedin", "LinkedIn"), ("github", "GitHub")):
    def cta(p, label=label):
        b = f'<rect x="8" y="8" width="434" height="84" rx="22" fill="{LIME}"/>' + sparkle(404, 50, 13, DARKBG, "spin")
        b += T(225, 62, label + " →", 23, DARKBG, 800, anchor="middle")
        return 450, 100, b
    save(f"cta-{key}", label, cta)

print("cards:", len(list(OUT.glob("*.svg"))))
