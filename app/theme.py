"""Look of the interface: an investigation desk at night ("dossier d'enquête"), made on 09/12 before the demo.

Idea: phishing is a fraud, and a RAG answer must show its evidence. The screen is a dark desk under a
lamp; the page is a sheet of squared paper on it (strong contrast between background and content); the
sidebar is a manila case folder; each question is a sticky note; each answer is a typed report; the
sources are pieces of evidence; citations [n] are highlighter marks; a refused question gets a red stamp
"HORS DOSSIER".

Animations (CSS only): the example cases are dealt on the desk, the hook of the logo swings, a red scan
line runs while the system searches and three steps light up with the measured times (search < 1 s,
reading of the prompt ~12 s, writing ~4 s: data/audit/vitesse.json), the new report drops on the desk,
its citations are highlighted one after the other, and the stamp hits the report. Only the LAST answer
is animated: the history does not move again when the page reruns. prefers-reduced-motion stops them.

Everything is local: system fonts (Georgia, Cambria, Consolas, Segoe UI) and an SVG logo written here,
so the page downloads nothing (same rule as the local favicon, Étape 7). Colours and fonts of Streamlit's
own widgets are in .streamlit/config.toml ([theme]); this file adds what the theme cannot do.
Pure functions returning HTML/CSS strings: tested in tests/test_frontend.py.
"""
from __future__ import annotations

import base64
from html import escape

DESK = "#0E1524"       # dark desk
PAPER = "#F8F4EA"      # sheet of squared paper
INK = "#141A26"
RED = "#D62F2F"        # red thread / stamp
MARKER = "#FFE14D"     # highlighter
NOTE = "#FFEB7A"       # sticky note
MANILA = "#E4C68C"     # case folder (sidebar, see config.toml)
MUTED = "#5B6170"
SERIF = "Georgia, 'Times New Roman', serif"
DIGITS = "Cambria, Georgia, serif"    # Georgia has old-style digits (5 below the line)
MONO = "Consolas, 'Courier New', monospace"

# A fish hook inside a magnifying glass: "we look closely at the bait". The hook swings (CSS inside the
# SVG: it runs even when the SVG is shown through an <img>).
LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="{size}" height="{size}">'
    '<style>.h{{transform-origin:21.5px 9px;animation:s 3.2s ease-in-out infinite}}'
    '@keyframes s{{0%,100%{{transform:rotate(-9deg)}}50%{{transform:rotate(9deg)}}}}'
    '@media (prefers-reduced-motion:reduce){{.h{{animation:none}}}}</style>'
    '<circle cx="20" cy="20" r="14.5" fill="#fff" stroke="{ink}" stroke-width="3.5"/>'
    '<line x1="30.5" y1="30.5" x2="43" y2="43" stroke="{ink}" stroke-width="5.5" stroke-linecap="round"/>'
    '<g class="h"><circle cx="21.5" cy="9.2" r="2" fill="none" stroke="{red}" stroke-width="1.8"/>'
    '<path d="M21.5 11.2 V24 A5.6 5.6 0 0 1 10.3 24 V20.5 L13.6 23.6" fill="none" stroke="{red}" '
    'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>'
    '</svg>'
)


def logo(size: int = 56, ink: str = INK) -> str:
    """The logo as an <img> with a data URI: st.html removes inline <svg> tags (seen in the browser)."""
    svg = LOGO_SVG.format(size=size, ink=ink, red=RED)
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="pr-logo" src="data:image/svg+xml;base64,{data}" width="{size}" height="{size}" alt="">'


CSS = f"""
<style>
/* ================= the desk and the sheet of paper ================= */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
  background-color: {DESK};
  background-image: radial-gradient(ellipse 70% 55% at 50% -5%, rgba(255,236,190,.22), transparent 70%),
                    radial-gradient(ellipse 120% 90% at 50% 120%, rgba(0,0,0,.55), transparent 60%);
  background-attachment: fixed;
}}
[data-testid="stHeader"] {{ background: {DESK}; box-shadow: 0 6px 18px rgba(0,0,0,.45); }}
[data-testid="stTopNavLink"] p {{ color: rgba(248,244,234,.7); font-family: {MONO}; letter-spacing: .12em;
  text-transform: uppercase; font-size: .8rem; }}
[data-testid="stTopNavLink"][aria-current="page"] {{ background: {RED}; }}
[data-testid="stTopNavLink"][aria-current="page"] p {{ color: #fff; font-weight: 700; }}
[data-testid="stTopNavLink"]:hover p {{ color: #fff; }}

[data-testid="stMainBlockContainer"] {{
  max-width: 60rem; margin-top: 4.6rem; margin-bottom: 1rem; padding: 2.2rem 2.8rem 7rem;
  background-color: {PAPER};
  background-image: linear-gradient(rgba(20,26,38,.05) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(20,26,38,.05) 1px, transparent 1px);
  background-size: 24px 24px; border-radius: 6px;
  box-shadow: 0 2px 0 rgba(255,255,255,.4) inset, 0 30px 70px rgba(0,0,0,.6), 0 4px 14px rgba(0,0,0,.4);
  animation: pr-rise .7s cubic-bezier(.2,.8,.2,1) both;
}}
/* The chat box sits on a band of desk (like the menu at the top): the sheet slides UNDER it, instead of
   the sources showing through around the box. The top of the band fades, so the edge is soft. */
[data-testid="stBottom"] {{ background: linear-gradient(to bottom, rgba(14,21,36,0) 0, {DESK} 1.4rem, #0A0F1B 100%); }}
[data-testid="stBottom"] > div {{ background: transparent; }}
[data-testid="stBottomBlockContainer"] {{ max-width: 60rem; }}
.pr-logo {{ flex: none; }}

/* ================= masthead ================= */
.pr-mast {{ display: flex; gap: 1.1rem; align-items: center; margin: 0 0 1.4rem; }}
.pr-mast h1 {{ font-family: {SERIF}; font-size: 3rem; line-height: 1; margin: .1rem 0 .35rem; padding: 0;
  color: {INK}; letter-spacing: -.01em; }}
.pr-mast h1 em {{ font-style: normal; color: {RED}; }}
.pr-mast p {{ margin: 0; color: {MUTED}; font-size: 1rem; max-width: 44rem; }}
.pr-kicker {{ font-family: {MONO}; font-size: .78rem; letter-spacing: .16em; text-transform: uppercase;
  color: {RED}; font-weight: 700; }}
.pr-chips {{ display: flex; flex-wrap: wrap; gap: .45rem; margin-top: .75rem; }}
.pr-chip {{ font-family: {MONO}; font-size: .76rem; padding: .2rem .55rem; background: {INK}; color: {PAPER};
  border-radius: 3px; animation: pr-rise .5s both; }}
.pr-chip:nth-child(2) {{ animation-delay: .08s; }} .pr-chip:nth-child(3) {{ animation-delay: .16s; }}
.pr-chip:nth-child(4) {{ animation-delay: .24s; }}
.pr-chip b {{ color: {MARKER}; }}

/* ================= labels typed on the file ================= */
.pr-label {{ font-family: {MONO}; font-size: .74rem; letter-spacing: .14em; text-transform: uppercase;
  color: {MUTED}; margin: 0 0 .2rem; display: flex; gap: .6rem; align-items: center; flex-wrap: wrap; }}
.pr-label .pr-num {{ color: {RED}; font-weight: 700; }}
.pr-badge {{ font-family: {MONO}; font-size: .7rem; letter-spacing: .12em; padding: .08rem .45rem;
  border: 2px solid currentColor; border-radius: 3px; font-weight: 700; color: {RED}; }}
.pr-badge.ok {{ color: #1E7A46; }}
.pr-badge.warn {{ color: #A35F00; }}
.pr-section {{ font-family: {MONO}; font-size: .76rem; letter-spacing: .14em; text-transform: uppercase;
  color: {INK}; border-top: 2px dashed rgba(20,26,38,.35); padding-top: .7rem; margin: .9rem 0 .4rem; }}
.pr-section mark {{ background: {MARKER}; color: {INK}; padding: 0 .25rem; font-weight: 700; }}

/* ================= the question = a sticky note ================= */
[data-testid="stChatMessage"] {{ background: transparent; }}
[data-testid="stChatMessage"]:has(.pr-question) {{
  background: {NOTE}; width: fit-content; max-width: 88%; padding: 1rem 1.3rem .9rem; margin: 1.2rem 0 .6rem;
  transform: rotate(-.8deg); box-shadow: 0 10px 18px rgba(20,26,38,.22), 0 2px 3px rgba(20,26,38,.2);
  border-radius: 2px 2px 14px 2px; position: relative; overflow: visible;
}}
[data-testid="stChatMessage"]:has(.pr-question)::before {{ content: ""; position: absolute; top: -11px; left: 42%;
  width: 92px; height: 22px; background: rgba(255,255,255,.55); transform: rotate(-4deg);
  box-shadow: 0 1px 2px rgba(0,0,0,.12); }}
[data-testid="stChatMessage"]:has(.pr-question.anim) {{ animation: pr-stick .45s cubic-bezier(.2,.9,.3,1.3) both; }}
.pr-question {{ font-family: {SERIF}; font-size: 1.3rem; line-height: 1.35; color: {INK}; margin: 0; }}

/* ================= the answer = a typed report ================= */
[data-testid="stChatMessage"]:has(.pr-report) {{
  background: #fff; border: 2px solid {INK}; border-radius: 4px; box-shadow: 7px 7px 0 {INK};
  padding: 1rem 1.2rem; margin: .5rem 0 1.8rem;
}}
[data-testid="stChatMessage"]:has(.pr-report) p {{ font-size: 1.04rem; line-height: 1.65; }}
[data-testid="stChatMessage"]:has(.pr-report.anim) {{ animation: pr-drop .6s cubic-bezier(.2,.8,.25,1) both; }}
[data-testid="stChatMessage"]:has(.pr-stamp.anim) {{
  animation: pr-drop .6s cubic-bezier(.2,.8,.25,1) both, pr-shake .28s linear .95s; }}
/* highlighter: the marks are drawn from left to right, one after the other */
[data-testid="stChatMessage"]:has(.pr-report.anim) .stMarkdownColoredBackground {{
  background-color: transparent !important;
  background-image: linear-gradient(100deg, rgba(255,225,77,.55), {MARKER} 8%, {MARKER} 92%, rgba(255,225,77,.6));
  background-repeat: no-repeat; background-size: 0% 100%; animation: pr-sweep .35s ease-out forwards;
  animation-delay: .7s;
}}
.stMarkdownColoredBackground:nth-of-type(2) {{ animation-delay: .85s !important; }}
.stMarkdownColoredBackground:nth-of-type(3) {{ animation-delay: 1s !important; }}
.stMarkdownColoredBackground:nth-of-type(4) {{ animation-delay: 1.15s !important; }}
.stMarkdownColoredBackground:nth-of-type(n+5) {{ animation-delay: 1.3s !important; }}

/* ================= red stamp for a refused question ================= */
.pr-stamp {{ display: inline-block; font-family: {MONO}; font-weight: 700; font-size: 1.5rem;
  letter-spacing: .24em; color: {RED}; border: 4px solid {RED}; outline: 2px solid {RED};
  outline-offset: 4px; padding: .35rem 1.1rem; transform: rotate(-4deg); margin: .8rem 0 .9rem .5rem;
  border-radius: 4px; background: rgba(214,47,47,.05); mix-blend-mode: multiply; }}
.pr-stamp.anim {{ animation: pr-slam .45s cubic-bezier(.3,1.6,.5,1) .55s both; }}
.pr-stamp-text {{ color: {MUTED}; margin: 0 0 .4rem; }}

/* ================= sources = pieces of evidence ================= */
[data-testid="stExpander"] details {{ border: 1.5px dashed rgba(20,26,38,.45); border-radius: 3px;
  background: {PAPER}; transition: transform .15s ease, box-shadow .15s ease; }}
[data-testid="stExpander"] details:hover {{ transform: translateX(4px); box-shadow: -4px 0 0 {RED}; }}
[data-testid="stExpander"] summary p {{ font-family: {MONO}; font-size: .86rem; }}
[data-testid="stExpander"] details[open] {{ background: #fff; border-style: solid; }}
[data-testid="stChatMessage"]:has(.pr-report.anim) [data-testid="stExpander"] {{
  animation: pr-rise .4s ease-out both; animation-delay: 1.2s; }}

/* ================= waiting: scan line + three steps ================= */
.pr-scanline {{ position: fixed; left: 0; right: 0; height: 3px; top: -5%; z-index: 999; pointer-events: none;
  background: linear-gradient(90deg, transparent, {RED} 20%, #ff8a7a 50%, {RED} 80%, transparent);
  box-shadow: 0 0 18px 4px rgba(214,47,47,.55); animation: pr-scan 2.6s linear infinite; }}
.pr-wait {{ display: flex; gap: 1.4rem; align-items: center; background: {INK}; color: {PAPER};
  border-radius: 4px; padding: 1rem 1.3rem; box-shadow: 6px 6px 0 {RED}; margin: .4rem 0 1rem; }}
.pr-doc {{ position: relative; width: 74px; height: 92px; background: {PAPER}; border-radius: 3px; flex: none;
  padding: 12px 10px; overflow: hidden; }}
.pr-doc i {{ display: block; height: 5px; margin-bottom: 8px; background: rgba(20,26,38,.28); border-radius: 2px; }}
.pr-doc i:nth-child(2n) {{ width: 70%; }}
.pr-lens {{ position: absolute; width: 30px; height: 30px; border: 4px solid {RED}; border-radius: 50%;
  background: rgba(255,225,77,.35); animation: pr-lens 2.4s ease-in-out infinite; }}
.pr-steps {{ list-style: none; margin: 0; padding: 0; font-family: {MONO}; font-size: .85rem; }}
.pr-steps li {{ opacity: .35; padding: .18rem 0; animation: pr-on .3s forwards; animation-delay: var(--d); }}
.pr-steps li::before {{ content: "○ "; color: {MARKER}; }}
.pr-steps li span {{ color: rgba(248,244,234,.55); }}
.pr-wait-title {{ font-family: {SERIF}; font-size: 1.15rem; margin-bottom: .3rem; }}

/* ================= example cases dealt on the desk ================= */
.st-key-exemples [data-testid="stColumn"] {{ animation: pr-deal .6s cubic-bezier(.2,.9,.3,1.2) both; }}
.st-key-exemples [data-testid="stColumn"]:nth-child(1) {{ --r: -1.6deg; animation-delay: .25s; }}
.st-key-exemples [data-testid="stColumn"]:nth-child(2) {{ --r: 1.1deg; animation-delay: .4s; }}
.st-key-exemples [data-testid="stColumn"]:nth-child(3) {{ --r: -.7deg; animation-delay: .55s; }}
.st-key-exemples button {{
  position: relative; overflow: visible; background: #fff; border: 2px solid {INK}; border-radius: 4px;
  box-shadow: 6px 6px 0 {INK}; min-height: 9rem; align-items: flex-start; justify-content: flex-start;
  text-align: left; padding: 1rem .95rem .8rem; transition: transform .15s ease, box-shadow .15s ease;
}}
.st-key-exemples button::before {{ content: ""; position: absolute; top: -12px; left: 50%; width: 84px; height: 22px;
  transform: translateX(-50%) rotate(-3deg); background: rgba(255,225,77,.85); box-shadow: 0 1px 2px rgba(0,0,0,.15); }}
.st-key-exemples button:hover {{ transform: translate(-3px, -4px) rotate(0deg); box-shadow: 10px 10px 0 {RED};
  border-color: {RED}; color: {INK}; }}
.st-key-exemples button p {{ font-family: {SERIF}; font-size: 1.02rem; line-height: 1.38; text-align: left; }}
.st-key-exemples button div, .st-key-exemples button p, .st-key-exemples .stMarkdownEllipsis {{
  white-space: normal !important; overflow: visible !important; text-overflow: clip !important;
  -webkit-line-clamp: unset !important; }}
.pr-case-tag {{ font-family: {MONO}; font-size: .72rem; letter-spacing: .14em; text-transform: uppercase;
  color: {RED}; font-weight: 700; margin-bottom: .45rem; }}
.pr-case-tag.trap {{ color: {INK}; }}
.pr-case-tag.trap::after {{ content: " ⚑"; color: {RED}; }}

/* ================= input box (on the desk, under the sheet) ================= */
[data-testid="stChatInput"] > div {{ border: 2px solid {RED} !important; border-radius: 4px; background: #fff;
  box-shadow: 0 0 0 4px rgba(214,47,47,.18), 0 14px 30px rgba(0,0,0,.45); }}
[data-testid="stChatInput"] textarea {{ font-family: {SERIF}; font-size: 1.05rem; }}

/* ================= Exploration ================= */
[data-testid="stMetric"] {{ background: #fff; border: 2px solid {INK}; border-radius: 4px;
  box-shadow: 5px 5px 0 {INK}; padding: .7rem .9rem; animation: pr-deal .5s cubic-bezier(.2,.9,.3,1.2) both; }}
[data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] {{ animation-delay: .08s; }}
[data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {{ animation-delay: .16s; }}
[data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"] {{ animation-delay: .24s; }}
[data-testid="stMetricLabel"] p {{ font-family: {MONO}; font-size: .74rem; letter-spacing: .1em;
  text-transform: uppercase; }}
[data-testid="stMetricValue"] {{ font-family: {DIGITS}; }}
/* charts in a frame. An outline, not a border: Vega sizes the chart from the element's width, so a
   border or a padding cut its right edge (seen on the screenshots). */
[data-testid="stVegaLiteChart"] {{ outline: 2px solid {INK}; outline-offset: 8px; border-radius: 2px;
  margin: 12px 0 18px; animation: pr-rise .5s ease-out both; }}

/* ================= sidebar = manila case folder ================= */
[data-testid="stSidebar"] {{ box-shadow: 6px 0 24px rgba(0,0,0,.45); }}
.pr-cover {{ position: relative; padding: .2rem 0 1rem; border-bottom: 2px solid rgba(20,26,38,.25);
  margin-bottom: .4rem; display: flex; gap: .7rem; align-items: center; }}
.pr-cover-title {{ font-family: {SERIF}; font-size: 1.5rem; color: {INK}; line-height: 1; }}
.pr-cover-sub {{ font-family: {MONO}; font-size: .68rem; letter-spacing: .16em; text-transform: uppercase;
  color: {INK}; margin-top: .3rem; opacity: .75; }}
.pr-confidentiel {{ display: inline-block; margin: .3rem 0 .2rem; font-family: {MONO}; font-weight: 700;
  font-size: .82rem; letter-spacing: .3em; color: {RED}; border: 2.5px solid {RED}; padding: .15rem .6rem;
  transform: rotate(-5deg); opacity: .85; }}
.pr-side-label {{ font-family: {MONO}; font-size: .7rem; letter-spacing: .18em; text-transform: uppercase;
  color: rgba(20,26,38,.7); margin: 1rem 0 .3rem; font-weight: 700; }}
.pr-ledger {{ font-family: {MONO}; font-size: .78rem; color: {INK}; line-height: 1.8;
  background: rgba(255,255,255,.35); padding: .4rem .6rem; border-radius: 3px; }}
.pr-ledger span {{ color: rgba(20,26,38,.6); }}

/* ================= keyframes ================= */
@keyframes pr-rise {{ from {{ opacity: 0; transform: translateY(22px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes pr-deal {{ 0% {{ opacity: 0; transform: translateY(70px) rotate(calc(var(--r, 0deg) * -6)); }}
  100% {{ opacity: 1; transform: rotate(var(--r, 0deg)); }} }}
@keyframes pr-drop {{ 0% {{ opacity: 0; transform: translateY(-36px) rotate(-1.5deg) scale(1.02); }}
  65% {{ opacity: 1; transform: translateY(5px) rotate(.3deg); }} 100% {{ transform: none; }} }}
@keyframes pr-stick {{ 0% {{ opacity: 0; transform: scale(1.25) rotate(-6deg); }}
  100% {{ opacity: 1; transform: rotate(-.8deg); }} }}
@keyframes pr-slam {{ 0% {{ opacity: 0; transform: scale(3.2) rotate(-16deg); }}
  70% {{ opacity: 1; transform: scale(.9) rotate(-3deg); }} 100% {{ opacity: 1; transform: scale(1) rotate(-4deg); }} }}
@keyframes pr-shake {{ 0%, 100% {{ transform: none; }} 20% {{ transform: translate(3px, 2px); }}
  40% {{ transform: translate(-3px, -1px); }} 60% {{ transform: translate(2px, -2px); }} 80% {{ transform: translate(-1px, 1px); }} }}
@keyframes pr-sweep {{ to {{ background-size: 100% 100%; }} }}
@keyframes pr-scan {{ from {{ top: -5%; }} to {{ top: 105%; }} }}
@keyframes pr-lens {{ 0% {{ left: 4px; top: 6px; }} 25% {{ left: 40px; top: 14px; }} 50% {{ left: 8px; top: 34px; }}
  75% {{ left: 38px; top: 52px; }} 100% {{ left: 4px; top: 6px; }} }}
@keyframes pr-on {{ to {{ opacity: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ *, *::before {{ animation: none !important; transition: none !important; }} }}
/* The scroll helper (follow()) is a script, not content: its element takes no space in the page. */
[data-testid="stElementContainer"]:has(.pr-follow) {{ display: none; }}
</style>
"""

# Why a script: Streamlit keeps the chat pinned to the BOTTOM of the page. A long report then shows only
# its list of sources, and the answer itself is above the screen (measured: top of the report at -68 px).
# This script scrolls smoothly so the end of the question and the start of the report are on screen.
# How it cooperates with Streamlit's pinning (stAppScrollToBottomContainer, checked every 17 ms):
# - it waits until the page stops moving (Streamlit's own scroll is finished), then scrolls once;
# - it stops 2 px above the bottom: Streamlit sees a reader who left the bottom and stops pulling the page
#   down, so the answer that arrives later does not make the page jump down and up again;
# - it measures the parent of the chat message, not the message itself, because the report "drops" in
#   with a CSS transform (pr-drop) that would distort the position.
# Pure local JavaScript, no download; prefers-reduced-motion gives an instant jump instead of a glide.
_FOLLOW_JS = """(function () {
  var KIND = "__KIND__";
  var box = document.querySelector('[data-testid="stAppScrollToBottomContainer"]');
  if (!box) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var sheet = document.querySelector('[data-testid="stMainBlockContainer"]');
  var last = "", still = 0, tries = 0;
  function rect(el) { return (el.parentElement || el).getBoundingClientRect(); }
  /* Between the end of the waiting panel and the first line of the report, the page is shorter for an
     instant and the browser jumps up. While waiting, the sheet keeps its height (min-height); the answer
     script releases it once the report is on screen. Safety: released anyway 3 s after the wait ends. */
  function pin() {
    if (!sheet) return;
    sheet.style.minHeight = "";
    sheet.style.minHeight = sheet.getBoundingClientRect().height + "px";
    var gone = 0, timer = setInterval(function () {
      gone = document.querySelector(".pr-wait") ? 0 : gone + 1;
      if (gone >= 6) { clearInterval(timer); sheet.style.minHeight = ""; }
    }, 500);
  }
  function unpin() { if (sheet) { setTimeout(function () { sheet.style.minHeight = ""; }, 900); } }
  function go() {
    var msgs = box.querySelectorAll('[data-testid="stChatMessage"]');
    if (msgs.length < 2) return;
    var reply = rect(msgs[msgs.length - 1]), question = rect(msgs[msgs.length - 2]);
    var head = document.querySelector('[data-testid="stHeader"]');
    var bar = document.querySelector('[data-testid="stBottom"]');
    var top = (head ? head.getBoundingClientRect().bottom : 0) + 16;
    var band = (bar ? bar.getBoundingClientRect().top : window.innerHeight) - top;
    /* Keep the whole question on screen if it is short, else only its end, then the report. */
    var keep = Math.min(reply.top - question.top, band * (KIND === "answer" ? 0.3 : 0.45));
    var target = box.scrollTop + (reply.top - keep - top);
    var max = box.scrollHeight - box.clientHeight - 2;
    target = Math.max(0, Math.min(target, max));
    if (Math.abs(target - box.scrollTop) >= 1) { box.scrollTo({top: target, behavior: reduce ? "auto" : "smooth"}); }
    if (KIND === "question") { pin(); } else { unpin(); }
  }
  function settle() {
    var sig = box.scrollHeight + ":" + Math.round(box.scrollTop);
    if (sig === last) { still += 1; } else { still = 0; last = sig; }
    if (still >= 3 || ++tries > 50) { go(); } else { setTimeout(settle, 60); }
  }
  setTimeout(settle, 60);
})();"""


def follow(kind: str, n: int) -> str:
    """Script that brings the newest exchange on screen: kind "question" (while waiting) or "answer".

    n (the turn number) makes each script different, so Streamlit runs it once per new turn, never again
    when the page reruns (reruns draw the history without this script).
    """
    if kind not in ("question", "answer"):
        raise ValueError(f"kind inconnu : {kind}")
    return (f'<span class="pr-follow" data-kind="{kind}" data-turn="{int(n)}"></span>'
            f"<script>{_FOLLOW_JS.replace('__KIND__', kind)}</script>")


def masthead(kicker: str, title_html: str, text: str, chips: list[tuple[str, str]] | None = None) -> str:
    """Top of a page: logo, kicker, big serif title, one sentence, and optional fact chips (value, label)."""
    chips_html = ""
    if chips:
        chips_html = '<div class="pr-chips">' + "".join(
            f'<span class="pr-chip"><b>{escape(v)}</b> {escape(lbl)}</span>' for v, lbl in chips) + "</div>"
    return (f'<div class="pr-mast">{logo(68)}<div><div class="pr-kicker">{escape(kicker)}</div>'
            f'<h1>{title_html}</h1><p>{escape(text)}</p>{chips_html}</div></div>')


def question_label(n: int) -> str:
    return f'<div class="pr-label">Question <span class="pr-num">n° {n:02d}</span></div>'


def question_html(text: str, animate: bool = False) -> str:
    return f'<p class="pr-question{" anim" if animate else ""}">{escape(text)}</p>'


def report_label(n: int, r: dict | None, animate: bool = False) -> str:
    """Header of an answer: report number + one status badge (sourced / to check / no answer)."""
    badge = ""
    if r is not None:
        if r["refus"]:
            badge = '<span class="pr-badge">sans réponse</span>'
        elif r["sans_citation"] or r["citations_invalides"]:
            badge = '<span class="pr-badge warn">à vérifier</span>'
        else:
            badge = '<span class="pr-badge ok">sourcé</span>'
    anim = " anim" if animate else ""
    return f'<div class="pr-label pr-report{anim}">Rapport <span class="pr-num">n° {n:02d}</span>{badge}</div>'


def stamp(n_passages: int, animate: bool = False) -> str:
    return (f'<div class="pr-stamp{" anim" if animate else ""}">HORS DOSSIER</div>'
            f'<p class="pr-stamp-text">La réponse n\'est dans aucun des {n_passages} passages lus. '
            "L'assistant le dit au lieu d'inventer.</p>")


def waiting(k: int, n_passages: int | None, model: str, reformulation: bool) -> str:
    """Shown while POST /ask runs: a scan line and the steps, lit at the measured times (CPU, gemma4:e4b).

    The times are not a progress bar of the real request (the API answers only at the end): they follow
    the measures of data/audit/vitesse.json (search < 1 s, prompt read ~12 s, then writing).
    """
    base = f"{n_passages:,}".replace(",", " ") if n_passages else "tous les"
    steps = [(f"Recherche dans {base} passages", "e5-base, < 1 s"),
             (f"Lecture des {k} pièces par le LLM", f"{model}, ~12 s"),
             ("Rédaction du rapport avec ses sources [n]", "~5 s")]
    delays = [0.0, 0.9, 12.5]
    if reformulation:
        steps.insert(0, ("Reformulation de la question", "~8 s"))
        delays = [0.0, 8.0, 8.9, 20.5]
    items = "".join(f'<li style="--d:{d}s">{escape(s)} <span>· {escape(t)}</span></li>'
                    for (s, t), d in zip(steps, delays))
    return ('<div class="pr-scanline"></div><div class="pr-wait">'
            '<div class="pr-doc"><i></i><i></i><i></i><i></i><i></i><i></i><span class="pr-lens"></span></div>'
            f'<div><div class="pr-wait-title">Enquête en cours…</div><ol class="pr-steps">{items}</ol></div></div>')


def evidence_header(n: int, cited: list[int]) -> str:
    marks = " ".join(f"<mark>[{c}]</mark>" for c in cited) or "aucune"
    return f'<div class="pr-section">Pièces du dossier · {n} passages lus · citées : {marks}</div>'


def cover() -> str:
    return (f'<div class="pr-cover">{logo(44)}<div><div class="pr-cover-title">PhishRAG</div>'
            '<div class="pr-cover-sub">Dossier n° 2026-HM</div></div></div>'
            '<div class="pr-confidentiel">CONFIDENTIEL</div>')


def side_label(text: str) -> str:
    return f'<div class="pr-side-label">{escape(text)}</div>'


def ledger(rows: list[tuple[str, str]]) -> str:
    return '<div class="pr-ledger">' + "<br>".join(
        f"<span>{escape(k)}</span> {escape(v)}" for k, v in rows) + "</div>"


def case_tag(n: int, label: str, trap: bool = False) -> str:
    return f'<div class="pr-case-tag{" trap" if trap else ""}">Dossier {n:02d} · {escape(label)}</div>'
