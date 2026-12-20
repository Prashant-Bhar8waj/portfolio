"""Builds my website into site/: four plain HTML pages and one stylesheet.

Headings and the menu are written in my handwriting. The font itself is not put on the web: every
piece of text is turned into an outline (an SVG path) here. Run: python3 build.py
Needs matplotlib and Pillow, and the font in ~/ERA/handwriting_font.
"""
import html
import shutil
from pathlib import Path

from matplotlib.font_manager import FontProperties
from matplotlib.path import Path as MPath
from matplotlib.textpath import TextPath
from PIL import Image

HERE = Path(__file__).parent
OUT = HERE / "site"
PROJECTS = HERE.parent
FONT = FontProperties(fname=str(Path.home() / "ERA/handwriting_font/PrashantHandwriting.ttf"))
NOTES = Path.home() / "ERA/handwriting_font/video_notes"
INK, BLUE, ORANGE, GREEN, RED, GREY = "#222222", "#2F80ED", "#E8590C", "#12936B", "#D62828", "#8a8a8a"
EMAIL = "prashant.bhar8waj@gmail.com"
GITHUB = "https://github.com/Prashant-Bhar8waj"
LINKEDIN = "https://www.linkedin.com/in/prashant-bhar8waj/"


TALL = {"t": 1.18}        # my t is only as tall as an a; next to h and l it looks too small on a screen
def hw_path(text, size, x=0.0):
    """SVG path data for text in my handwriting, baseline at y = 0 (y grows downwards). Returns (d, width, top, bottom).

    The font draws a letter differently depending on its neighbours, so the text is laid out as a
    whole and each letter is drawn with exactly the shape and place the font chose for it."""
    from matplotlib import _text_helpers
    from matplotlib.ft2font import LoadFlags
    from matplotlib.textpath import text_to_path
    font = text_to_path._get_font(FONT)
    font.set_size(100, 72)
    k = size / 100
    d, top, bottom, right = [], 0.0, 0.0, 0.0
    for item in list(_text_helpers.layout(text, font)):
        font.load_glyph(item.glyph_index, flags=LoadFlags.NO_HINTING)
        v, c = font.get_path()
        if len(v) == 0:
            continue
        sy = TALL.get(item.char, 1.0)
        ox = x + item.x * k
        P = lambda q: f"{q[0] * k + ox:.1f},{-q[1] * k * sy:.1f}"
        i = 0
        while i < len(c):
            if c[i] == MPath.MOVETO:
                d.append("M" + P(v[i])); i += 1
            elif c[i] == MPath.LINETO:
                d.append("L" + P(v[i])); i += 1
            elif c[i] == MPath.CURVE3:
                d.append("Q" + P(v[i]) + " " + P(v[i + 1])); i += 2
            elif c[i] == MPath.CURVE4:
                d.append("C" + P(v[i]) + " " + P(v[i + 1]) + " " + P(v[i + 2])); i += 3
            else:
                d.append("Z"); i += 1
        top, bottom = min(top, -v[:, 1].max() * k * sy), max(bottom, -v[:, 1].min() * k * sy)
        right = max(right, ox + v[:, 0].max() * k)
    return "".join(d), right, top, bottom


def hw(text, size=30, color=INK, cls="hw"):
    """Text in my handwriting as an inline SVG outline."""
    d, width, top, bottom = hw_path(text, size)
    pad = size * 0.12
    w, h = width + 2 * pad, (bottom - top) + 2 * pad
    return (f'<svg class="{cls}" role="img" aria-label="{html.escape(text)}" viewBox="{-pad:.1f} {top - pad:.1f} {w:.1f} {h:.1f}" '
            f'width="{w:.0f}" height="{h:.0f}"><path fill="{color}" d="{d}"/></svg>')


def wobbly(points, amp=0.7, seed=0):
    """A polyline as if drawn by hand."""
    import random
    r = random.Random(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(points[:-1], points[1:]):
        n = max(2, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 / 7))
        out += [(x0 + (x1 - x0) * k / n + r.uniform(-amp, amp), y0 + (y1 - y0) * k / n + r.uniform(-amp, amp)) for k in range(n)]
    out.append(points[-1])
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in out)


def doodle(kind):
    """A small sketch for a project heading, 56 x 44, drawn with wobbly lines."""
    import math
    L = lambda pts, c=INK, w=2, seed=0, fill="none": f'<path d="{wobbly(pts, 0.6, seed)}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    circ = lambda cx, cy, r, n=14: [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    box = lambda x, y, w, h: [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    p = []
    if kind == "stereo":
        p += [L(box(3, 26, 13, 10), seed=1), L(box(40, 26, 13, 10), seed=2), L([(9, 26), (28, 5)], BLUE, 1.6, 3), L([(46, 26), (28, 5)], ORANGE, 1.6, 4),
              L(circ(28, 5, 2.4, 8), RED, 2, 5, RED)]
    elif kind == "chip":
        p += [L(box(16, 10, 24, 24), seed=1)] + [L([(x, 10), (x, 4)], GREY, 1.6, x) for x in (21, 28, 35)] + \
             [L([(x, 34), (x, 40)], GREY, 1.6, x) for x in (21, 28, 35)] + [L([(16, y), (10, y)], GREY, 1.6, y) for y in (16, 22, 28)] + \
             [L([(40, y), (46, y)], GREY, 1.6, y) for y in (16, 22, 28)] + [L(box(23, 17, 10, 10), GREEN, 1.8, 9)]
    elif kind == "eye":
        top = [(4 + 4 * k, 22 - 11 * math.sin(math.pi * k / 8)) for k in range(9)]
        bot = [(4 + 4 * k, 22 + 11 * math.sin(math.pi * k / 8)) for k in range(9)]
        p += [L(top, seed=1), L(bot, seed=2), L(circ(20, 22, 5), BLUE, 2, 3), L([(42, 14), (54, 14)], GREY, 1.6, 4), L([(42, 22), (52, 22)], GREY, 1.6, 5),
              L([(42, 30), (54, 30)], GREY, 1.6, 6)]
    elif kind == "gear":
        g = []
        for k in range(8):
            a0 = 2 * math.pi * k / 8
            for fr, r in ((0, 10), (0.15, 15), (0.4, 15), (0.55, 10)):
                a = a0 + fr * 2 * math.pi / 8
                g.append((22 + r * math.cos(a), 22 + r * math.sin(a)))
        g.append(g[0])
        p += [L(g, seed=1), L(circ(22, 22, 4), ORANGE, 2, 2), L(box(40, 6, 14, 10), BLUE, 1.6, 3), L([(43, 16), (41, 21), (47, 16)], BLUE, 1.6, 4)]
    elif kind == "board":
        for r_ in range(3):
            for c_ in range(4):
                x, y = 6 + c_ * 11 + r_ * 2.5, 8 + r_ * 10 - c_ * 1.2
                p.append(L([(x, y), (x + 10, y - 1), (x + 12, y + 9), (x + 2, y + 10), (x, y)], INK, 1.5, r_ * 4 + c_, INK if (r_ + c_) % 2 == 0 else "none"))
    elif kind == "ruler":
        p += [L(box(3, 24, 50, 12), seed=1)] + [L([(x, 24), (x, 29 if k % 2 else 32)], INK, 1.4, x) for k, x in enumerate(range(8, 52, 5))] + \
             [L([(8, 12), (48, 12)], RED, 1.8, 7), L([(8, 12), (13, 8)], RED, 1.8, 8), L([(8, 12), (13, 16)], RED, 1.8, 9), L([(48, 12), (43, 8)], RED, 1.8, 10),
              L([(48, 12), (43, 16)], RED, 1.8, 11)]
    elif kind == "lens":
        lens = [(24 + 5 * math.sin(math.pi * k / 10), 4 + 3.6 * k) for k in range(11)] + [(24 - 5 * math.sin(math.pi * k / 10), 40 - 3.6 * k) for k in range(11)]
        p += [L(lens, seed=1)] + [L([(2, y), (24, y), (52, 22)], c, 1.6, y) for y, c in ((10, BLUE), (22, ORANGE), (34, GREEN))]
    return f'<svg class="doodle" viewBox="0 0 56 44" width="56" height="44" aria-hidden="true">{"".join(p)}</svg>'


def squiggle(color=ORANGE, width=230):
    """A hand-drawn underline that draws itself when the page opens."""
    d = wobbly([(2, 7), (width * 0.45, 5), (width - 2, 8)], 1.1, 3)
    return (f'<svg class="rule" viewBox="0 0 {width} 12" width="{width}" height="12" aria-hidden="true">'
            f'<path pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/></svg>')


PAGES = [("index.html", "about"), ("made.html", "things I've made"), ("thesis.html", "my thesis"), ("notes.html", "notes")]


TAB_COLOURS = ["#FFD9A8", "#BFDDF9", "#BFE6D3", "#F6C7C7"]


def page(file, title, body, banner=False):
    tabs = "".join(f'<a href="{f}" style="--tab:{col}"{" class=here" if f == file else ""}>{hw(label, 20)}</a>'
                   for (f, label), col in zip(PAGES, TAB_COLOURS))
    top = ('<img class="banner" src="img/banner.svg" alt="Prashant Bhardwaj, computer vision for industrial inspection">'
           if banner else "")
    # the banner on the about page already has my name, so it is not written a second time above it
    name = "<span></span>" if banner else f'<a class="name" href="index.html">{hw("Prashant Bhardwaj", 38)}</a>'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="Prashant Bhardwaj. Computer vision: 3D with cameras, defect detection, light fields.">
<link rel="stylesheet" href="style.css">
</head>
<body>
<div id="desk">
<header>
{name}
<p class="links"><a href="{GITHUB}">github</a> <a href="{LINKEDIN}">linkedin</a> <a href="mailto:{EMAIL}">email</a></p>
</header>
<nav>{tabs}</nav>
<div id="sheet">
{top}
<main>
{body}
</main>
<footer>
<p>Plain HTML, built with a small Python script. The headings and notes are in my own handwriting.</p>
</footer>
</div>
</div>
</body>
</html>
"""


def h1(text):
    return f"<h1>{hw(text, 36, INK)}{squiggle()}</h1>"


def note(text, color=BLUE, size=19):
    """A remark written next to something, slightly tilted."""
    return f'<span class="note">{hw(text, size, color)}</span>'


def h2(text, icon=None, remark=None):
    left = (doodle(icon) if icon else "") + hw(text, 25)
    right = note(remark, ORANGE) if remark else ""
    return f'<h2><span class="title">{left}</span>{right}</h2>'


def fig(src, alt, caption=""):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure><img src="img/{src}" alt="{html.escape(alt)}" loading="lazy">{cap}</figure>'


# ------------------------------------------------------------------ the pages
ABOUT = f"""
{h1("about me")}
<div class="photo"><span class="tape"></span><img src="img/prashant.jpg" alt="Prashant Bhardwaj">{note("that is me", INK, 17)}</div>
<p>My name is Prashant Bhardwaj. I work on computer vision, and here are a few facts about me.</p>
<ul class="facts">
<li>I studied Visual Computing (M.Sc.) at Saarland University in Saarbrücken. All my exams are done and the
certificate is being issued.</li>
<li>My master's thesis is called LUMINA. It classifies defects on industrial parts from five camera views at once.
It was <mark>graded 1.0</mark> and the paper is under submission. There is more on the <a href="thesis.html">thesis</a> page.</li>
<li>Since June 2023 I have worked at K|Lens in Saarbrücken on camera-based inspection. I set up and calibrate
their light-field cameras, and I train detection and segmentation models that run on production lines.</li>
<li>Before I came to Germany I did a B.Tech. in Electrical and Electronics Engineering at Sharda University in
India. I finished first in my programme and got the Vice-Chancellor's Gold Medal. I also spent an exchange
semester in Manisa, Turkey.</li>
<li>I like to build things from scratch until I understand them: stereo matching, camera calibration, a light
field decoder. They are on the <a href="made.html">things I've made</a> page. Each one says what came out, with
numbers, and what it cannot do.</li>
<li>I like setting up hardware too. At work that means cameras, lighting and a motorised stage. In a university
course my team built a small robot that moves a plant along a rail to the brightest spot.</li>
<li>I write Python every day, and C++ when it is needed. Most of what I do uses PyTorch, OpenCV and NumPy.</li>
<li>I keep my study notes in my own handwriting, as a font, with drawings in the same style. The headings on
this site use that font. A few drawings are on the <a href="notes.html">notes</a> page.</li>
<li>I speak Hindi and English. My German is at A2/B1 and I use it every day.</li>
</ul>
{h2("things that went wrong")}
<p>Not everything worked the first time. A few examples:</p>
<ul class="facts">
<li>My calibration code once returned a focal length of 8800 px for a camera that has 800. One check on the
starting values was too loose, and one run out of thirty slipped through it.</li>
<li>My inspection agent got 32 of 60 requests right in its first full run. The model had the right answers. My
own parser threw them away because a closing tag was missing. After the fix it got 59.</li>
<li>The same model, asked for a verdict without help, made up its own rule: "any defect with a score above 0.9
counts as a critical defect". Nobody had told it that.</li>
<li>I quantised a detector to 8 bits to make it faster. On a Xeon server it became twice as fast. On my MacBook
it became slower.</li>
<li>My handwritten t is so short that I had to stretch it by 18% for the headings on this site.</li>
</ul>

<div class="sticky">
{hw("looking for a job", 23)}
{hw("or a PhD position", 23)}
{hw("in computer vision", 23)}
<p>If you have one, or want to ask about anything on this site, write to me at
<a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div>
"""


def project(title, repo, text, figures, icon=None, remark=None):
    figs = "".join(figures)
    return f"""{h2(title, icon, remark)}
{text}
{figs}
<p class="more"><a href="{GITHUB}/{repo}">code and full write-up on github</a></p>
"""


MADE = f"""
{h1("things I've made")}
<p>These are small projects, each built to understand one thing properly. They use public data, or pictures I
render myself so that the right answer is known. Every one says what came out, with numbers, and lists what it
does not cover.</p>

{project("stereo depth and a pick pose", "stereo-sgm",
"<p>I wrote semi-global matching in NumPy and took it from calibration all the way to the pose a gripper needs to "
"pick a box face. On four Middlebury scenes it keeps more pixels than OpenCV's SGBM, with an error rate within "
"2 points of it. It is about 15 times slower.</p>",
[fig("stereo_cloud.gif", "A point cloud from my stereo matcher, turning, with a pick frame on a box",
     "Depth from my matcher as a point cloud, with the pose for picking the box.")], "stereo", "keeps more pixels than OpenCV")}

{project("a PCB defect detector in 3 MB", "edge_defect_detector",
"<p>I trained YOLO11n on PCB defects, quantised it to 8 bits and run it from C++. Quantising the whole network "
"destroys it. It only works if the nodes that decode the boxes stay in float. Then it is twice as fast on a Xeon, "
"but slower on an Apple M4 Pro.</p>",
[fig("edge_detections.gif", "Defects found on circuit board scans", "What the 3 MB model finds. Thin white boxes are the labels."),
 fig("edge_tradeoff.png", "Time, accuracy and size of each model version")], "chip", "3 MB, 8 bits")}

{project("a vision-language model against a small detector", "vlm_defect_inspection",
"<p>I tested Florence-2, Grounding DINO and Qwen3-VL against a small detector on the same defects. Without "
"training, none of them finds the defects. After fine-tuning, Florence-2 reaches F1 0.95 against 0.94 for "
"YOLO11n, but takes 16 times as long per image.</p>",
[fig("vlm_f1.png", "F1 of every method on the 500 test images")], "eye", "0.95 against 0.94")}

{project("an inspection agent with local models", "inspection_agent",
"<p>A local Qwen3 model answers questions about circuit boards by calling inspection tools over MCP. The question "
"was where the acceptance rules should sit. With the rules in the prompt, the 4B model gets 52 of 60 requests "
"right. When code applies the rules, it gets 59. The rules themselves are made up for the project.</p>",
[fig("agent_timeline.png", "One run of the agent, step by step, with the time of each step")], "gear", "59 of 60")}

{project("camera calibration from scratch", "camera_calibration",
"<p>I wrote Zhang's method and the refinement by hand and tested them on pictures rendered through a camera "
"whose true numbers I know. It gives the same numbers as OpenCV. The more interesting result: boards held "
"straight on fit just as well as tilted ones, but the focal length comes out about 2% off instead of 0.035%.</p>",
[fig("calib_tilt.png", "Three ways of holding the board: the fit looks the same, the result does not")], "board", "2% off, and the fit looks perfect")}

{project("a stereo rig, in millimetres", "stereo-rig-depth",
"<p>Two cameras, from calibration to depth in millimetres, and what happens when one of them turns a little. "
"A turn of 0.05 degrees moves depth at 1 m by 9 mm, and the usual row check does not see it. Three pictures of "
"the calibration board bring the error back under 0.1 mm.</p>",
[fig("rig_drift.png", "What each kind of drift does to the row check and to depth")], "ruler", "0.05 degrees = 9 mm")}

{project("light fields from scratch", "Light_Field_Camera",
"<p>Views, refocusing, depth and decoding a raw microlens image, on a real Lytro photo and on a scene I rendered. "
"On the rendered scene, depth from the slopes in epipolar images has 0.8% bad pixels. The microlens grid comes "
"out of a white image to within 0.00005 px.</p>",
[fig("lf_parallax.gif", "The view moving around inside the lens opening"),
 fig("lf_refocus.gif", "The focus changing after the shot",
     "Both from one exposure. Photo from the Stanford Lytro Light Field Archive (Sunder Raj, Lowney, Shah and Wetzstein, 2016).")], "lens", "focus after the shot")}

{h2("older things")}
<ul class="facts">
<li><a href="{GITHUB}/PlantBot">Leaf It To Us</a>, a plant-care robot from a university course, built in a team.
Two microcontrollers and a camera move a plant along a 30 cm rail to the brightest spot, and you talk to it over
Telegram. There is a <a href="https://www.youtube.com/watch?v=hGKTMSq7f1w">video</a>.</li>
<li><a href="https://graphics.cg.uni-saarland.de/courses/cg1-2024/RC/chansey/">MemorySynthesizer</a>, a Monte Carlo
path tracer in C++ that a fellow student and I wrote for the rendering competition of the computer graphics
course.</li>
<li><a href="{GITHUB}/The_Residual">The Residual</a>, a static blog I build with a Python script, where I write
about what I learn.</li>
<li>Earlier: <a href="{GITHUB}/Model_Explainability">explanation methods under attack</a>,
<a href="{GITHUB}/CIFAR-100">five classifiers on CIFAR-100 with Grad-CAM</a>, and
<a href="{GITHUB}/Sagemaker-Ci-Cd-Pipeline-with-AWS-Serverless-Deployment">a training pipeline on AWS SageMaker</a>.</li>
</ul>
"""

THESIS = f"""
{h1("my thesis")}
<p>LUMINA: Learning Unified Multi-View Industrial Inspection with Neural Attention. It is my master's thesis at
Saarland University, done together with K|Lens and DFKI and supervised by Prof. Philipp Slusallek and
Dr. Faranak Shamsafar. It was graded 1.0, and a paper is under submission.</p>

{fig("lumina.png", "Five views go through a frozen backbone, attention between views, gates and one decision",
     "The idea in one drawing.")}

{h2("the problem")}
<p>An inspection station often has several cameras looking at the same part. A defect can be clear in one view
and invisible in the others. Most models still look at one picture at a time.</p>

{h2("what I built")}
<p>One transformer takes five views together, four calibrated and one not, on top of a frozen DINOv2 backbone.
Two things made it work.</p>
<p>The first is where the views look at each other. A point seen by one camera can only appear along one line in
another camera, the epipolar line. I let the attention between views look only in bands around these lines. That
roughly halved its cost and improved the accuracy.</p>
<p>The second is gates that learn how much to trust each view. In the ablation they account for almost all of
the gain from using several views. Without them, adding views made the model worse.</p>

{h2("what came out")}
<p><mark>About 97% AUROC</mark> on REAL-IAD, a set of 150,000 images in 30 categories. That is around 10 points above the
best baseline, and I retrained every baseline on the same splits. A model with the same labels but only one view
reaches about 70%. A label-free variant of LUMINA reaches about 95%, a fully unsupervised one about 89%.</p>
<p>One model for all 30 categories does about as well as 30 separate ones, in a quarter of the training time.</p>

{h2("where it does not help")}
<p>For defects smaller than about 50 pixels the method brings nothing. That is a limit of the image resolution.</p>
<p>The paper is not public yet, so there is no PDF or code here. If you want to know more, write to me.</p>
"""

NOTES_PAGE = f"""
{h1("notes")}
<p>I learn best from short sentences and a drawing. So I keep my study notes as pages in my own handwriting,
with drawings in the same style, and read them in Apple Notes and Obsidian. The tool that builds them is on
<a href="{GITHUB}/Handwriting-Notes">github</a>. These are four drawings from my notes on cameras and 3D.</p>

{fig("note_calibration.jpg", "Where to hold the calibration board: all in the middle is poor, everywhere and tilted is good",
     "From the calibration notes: where to hold the board.")}
{fig("note_epi.jpg", "In an epipolar plane image each scene point draws a line, and its lean is the depth",
     "From the light field notes: the lean of the line is the depth.")}
{fig("note_epipolar.jpg", "A pixel in one photo is a ray in space, and the second camera sees that ray as a line",
     "From the structure from motion notes: why a match must lie on a line.")}
{fig("note_icp.jpg", "Point to point and point to plane alignment of two scans",
     "From the point cloud notes: two ways to line up two scans.")}
"""

CSS = f"""
html{{background:#DDD3BF}}
body{{margin:0;font:16px/26px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;color:#333}}
#desk{{max-width:820px;margin:0 auto;padding:22px 14px 70px}}
a{{color:{BLUE}}}
header{{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:6px 20px;margin:0 6px 14px}}
.name{{display:inline-block;transform:rotate(-1.2deg)}}
svg.hw{{max-width:100%;height:auto;vertical-align:middle}}
.links{{margin:0;font-size:14px;letter-spacing:.04em}}
.links a{{color:#5d5545;margin-left:14px}}

/* index tabs sticking out of the notebook */
nav{{display:flex;flex-wrap:wrap;gap:0 6px;padding-left:18px;position:relative;z-index:1}}
nav a{{background:var(--tab);padding:7px 14px 3px;border-radius:12px 14px 0 0;text-decoration:none;
      box-shadow:0 -1px 0 rgba(0,0,0,.08) inset;transform:translateY(5px);transition:transform .15s}}
nav a:hover{{transform:translateY(1px)}}
nav a.here{{background:#FBF7EE;transform:translateY(1px);box-shadow:none}}

/* the sheet: ruled lines every 26 px, the height of a line of text, and a red margin line */
#sheet{{position:relative;background-color:#FBF7EE;
       background-image:linear-gradient(to right,transparent 53px,#F1BDBD 53px,#F1BDBD 55px,transparent 55px),
                        linear-gradient(#DCE6F2 1px,transparent 1px);
       background-size:100% 100%,100% 26px;background-position:0 0,0 14px;
       border-radius:5px 14px 14px 5px;box-shadow:0 2px 3px rgba(0,0,0,.18),0 14px 30px -12px rgba(0,0,0,.35);
       padding:26px 34px 30px 78px}}
.banner{{width:100%;height:auto;display:block;margin:0 0 8px;border-radius:10px;transform:rotate(-.5deg);
        box-shadow:1px 2px 6px rgba(0,0,0,.22)}}

h1{{margin:26px 0 0;line-height:1}}
svg.rule{{display:block;margin:2px 0 14px}}
svg.rule path{{stroke-dasharray:1;stroke-dashoffset:1;animation:draw .9s .25s ease-out forwards}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
h2{{margin:52px 0 8px;line-height:1;display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:6px 18px}}
h2 .title{{display:inline-flex;align-items:center;gap:10px}}
.doodle{{flex:none}}
.note{{display:inline-block;transform:rotate(-3deg);transform-origin:left center}}
p{{margin:0 0 26px}}
mark{{background:linear-gradient(100deg,transparent 1%,#FFE36B 3%,#FFE36B 96%,transparent 99%);padding:0 .25em;margin:0 -.1em;color:inherit}}

ul.facts{{list-style:none;padding-left:0;margin:0 0 26px}}
ul.facts li{{position:relative;padding-left:30px;margin:0 0 13px}}
ul.facts li::before{{content:"";position:absolute;left:0;top:7px;width:19px;height:13px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 18 12'%3E%3Cpath d='M1 6.5 L6 5.6 L11 6.8 L16 6' fill='none' stroke='%23E8590C' stroke-width='2.4' stroke-linecap='round'/%3E%3Cpath d='M12 2.2 L16.4 6 L12.2 10' fill='none' stroke='%23E8590C' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") no-repeat}}

/* pictures look glued in: an uneven hand-drawn frame and a slight tilt */
figure{{margin:6px 0 30px}}
figure img{{display:block;max-width:100%;height:auto;background:#fff;border:2px solid {INK};
           border-radius:22px 6px 18px 5px/6px 18px 5px 22px;box-shadow:2px 3px 0 rgba(0,0,0,.12)}}
figure:nth-of-type(odd) img{{transform:rotate(-.5deg)}}
figure:nth-of-type(even) img{{transform:rotate(.45deg)}}
figcaption{{font-size:13.5px;line-height:20px;color:#666;margin-top:8px}}

.photo{{float:right;position:relative;width:168px;margin:2px -6px 14px 26px;padding:9px 9px 6px;background:#fff;
       box-shadow:1px 2px 6px rgba(0,0,0,.28);transform:rotate(2.2deg);text-align:center}}
.photo img{{display:block;width:100%;height:auto}}
.photo .note{{transform:rotate(-2deg);margin-top:3px}}
.tape{{position:absolute;top:-11px;left:50%;width:74px;height:23px;margin-left:-37px;background:rgba(255,222,120,.72);
      transform:rotate(-4deg);box-shadow:0 1px 1px rgba(0,0,0,.12)}}

.sticky{{width:max-content;max-width:100%;box-sizing:border-box;margin:36px 0 10px 6px;padding:20px 22px 6px;background:#FFF1A0;
        transform:rotate(-1.6deg);box-shadow:2px 6px 10px -4px rgba(0,0,0,.4);border-radius:2px 2px 26px 3px/2px 2px 9px 3px}}
.sticky svg{{display:block;margin-bottom:2px}}
.sticky p{{font-size:14.5px;line-height:22px;max-width:290px;margin:12px 0 12px}}

.more{{font-size:14.5px}}
footer{{margin-top:60px;font-size:13px;color:#8a8372}}
footer p{{margin:0}}
@media (max-width:600px){{
  #sheet{{padding:22px 16px 26px 38px;background-image:linear-gradient(to right,transparent 23px,#F1BDBD 23px,#F1BDBD 25px,transparent 25px),linear-gradient(#DCE6F2 1px,transparent 1px)}}
  .photo{{width:118px;margin-left:14px}}
  nav{{padding-left:6px}} nav a{{padding:6px 9px 3px}}
}}
"""


def lumina_drawing(path):
    """The thesis in one sketch, drawn like my notes."""
    import sys
    sys.argv = [sys.argv[0], str(path.parent)]
    sys.path.insert(0, str(Path.home() / "ERA/handwriting_font"))
    import diagram_kit as k
    f, ax = k.fig(9.0, 4.4, (0, 18), (0, 8.8))
    colours = [k.BLUE, k.ORANGE, k.GREEN, k.RED, "#7B61FF"]
    for i, c in enumerate(colours):                     # five views on the left
        y = 7.6 - i * 1.45
        ax.add_patch(k.Rectangle((0.5, y - 0.42), 1.25, 0.84, fc="white", ec=c, lw=2))
        k.txt(ax, 1.12, y, f"view {i + 1}", c, 10.5)
        k.arrow(ax, (1.85, y), (3.3, 4.7 + (y - 4.7) * 0.35), c, lw=1.4, ms=10)
    k.txt(ax, 1.15, 0.55, "4 calibrated,\n1 not", k.GREY, 10.5)
    k.box(ax, 3.4, 3.4, 2.7, 2.6, "DINOv2\nfrozen", k.INK, 12.5)
    k.arrow(ax, (6.2, 4.7), (7.3, 4.7))
    k.box(ax, 7.4, 3.0, 3.6, 3.4, "", k.INK)
    k.txt(ax, 9.2, 5.8, "views look at\neach other", k.INK, 11.5)
    k.line(ax, (7.8, 4.35), (10.6, 5.0), k.RED, lw=5); k.txt(ax, 9.2, 3.6, "only near the\nepipolar line", k.RED, 10.5)
    k.arrow(ax, (11.1, 4.7), (12.2, 4.7))
    k.txt(ax, 13.6, 7.2, "gates: how much\nto trust each view", k.INK, 11.5)
    for i, (c, hgt) in enumerate(zip(colours, [1.9, 0.5, 1.3, 2.3, 0.8])):
        ax.add_patch(k.Rectangle((12.5 + i * 0.47, 3.5), 0.34, hgt, fc=c, ec=c))
    k.line(ax, (12.35, 3.5), (14.9, 3.5))
    k.arrow(ax, (15.1, 4.7), (16.0, 4.7))
    k.txt(ax, 16.9, 5.0, "defect", k.RED, 13); k.txt(ax, 16.9, 4.3, "or not", k.GREEN, 13)
    k.save(f, 1)
    Image.open(path.parent / "c_0001.jpg").save(path)
    (path.parent / "c_0001.jpg").unlink()


def copy_images():
    img = OUT / "img"
    img.mkdir(parents=True, exist_ok=True)
    plain = {
        "banner.svg": PROJECTS / "github-profile/assets/banner_notes.svg",
        "stereo_cloud.gif": PROJECTS / "stereo-sgm-pick/docs/figures/cloud_storage.gif",
        "edge_detections.gif": PROJECTS / "edge-defect-detector/docs/figures/detections.gif",
        "edge_tradeoff.png": PROJECTS / "edge-defect-detector/docs/figures/tradeoff.png",
        "vlm_f1.png": PROJECTS / "vlm-defect-inspection/docs/figures/f1.png",
        "agent_timeline.png": PROJECTS / "inspection-agent/docs/figures/timeline.png",
        "calib_tilt.png": PROJECTS / "calib-from-scratch/docs/figures/tilt.png",
        "rig_drift.png": PROJECTS / "stereo-rig-depth/docs/figures/drift.png",
        "lf_parallax.gif": PROJECTS / "light-field-from-scratch/docs/figures/parallax.gif",
        "lf_refocus.gif": PROJECTS / "light-field-from-scratch/docs/figures/refocus.gif",
        "note_calibration.jpg": NOTES / "camera_calibration_deep/diagrams/c_0607.jpg",
        "note_epi.jpg": NOTES / "light_field_deep/diagrams/c_0307.jpg",
        "note_epipolar.jpg": NOTES / "structure_from_motion/diagrams/c_1206.jpg",
        "note_icp.jpg": NOTES / "point_clouds/diagrams/c_0911.jpg",
    }
    for name, src in plain.items():
        shutil.copy(src, img / name)
    from PIL import ImageOps
    photo = ImageOps.exif_transpose(Image.open(HERE / "Profile_Picture.jpeg")).convert("RGB")   # turn it upright first
    photo.thumbnail((480, 480)); photo.save(img / "prashant.jpg", quality=88)
    lumina_drawing(img / "lumina.png")


def main():
    OUT.mkdir(exist_ok=True)
    copy_images()
    (OUT / "style.css").write_text(CSS)
    for file, title, body, banner in [("index.html", "Prashant Bhardwaj", ABOUT, True),
                                      ("made.html", "Things I've made · Prashant Bhardwaj", MADE, False),
                                      ("thesis.html", "My thesis · Prashant Bhardwaj", THESIS, False),
                                      ("notes.html", "Notes · Prashant Bhardwaj", NOTES_PAGE, False)]:
        (OUT / file).write_text(page(file, title, body, banner))
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file()) / 1e6
    print(f"built {OUT} ({size:.1f} MB)")


if __name__ == "__main__":
    main()
