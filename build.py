#!/usr/bin/env python3
"""
Build wordshaping.org from words.json.      python3 build.py

    /                     lexicon
    /leaderboard/         ranked by documented public use
    /<slug>/              one dedicated URL per word
    /sitemap.xml

Every word page leads with `proposed` — the form exactly as first written
by its author. That field is the record of authorial intention and is
never presented as an erratum.
"""

import json, html, shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
REPO = "https://github.com/PlanetaryCouncil/wordshaping.org"
X = "https://x.com/wordshaping"

CSS = """
:root{--bg:#fbfaf8;--fg:#1a1a18;--muted:#6f6e68;--faint:#94928b;--line:#e3e0d9;
--panel:#fff;--accent:#8a5a2b;--glow:#fdf3e3;--y-bg:#fdf3e3;--y-fg:#8a5a2b;
--m-bg:#eef1f5;--m-fg:#4a5768;--w-bg:#e9f0e7;--w-fg:#4a6b45;--v-bg:#fbe9ef;--v-fg:#9c3f60;--e-bg:#e6eff1;--e-fg:#3d6470;--b-bg:#f3ecfb;--b-fg:#6b4a92;--link:#1a56cc}
@media (prefers-color-scheme:dark){:root{--bg:#141418;--fg:#e9e7e2;--muted:#9d9a92;
--faint:#77746d;--line:#31313a;--panel:#1c1c22;--accent:#e0ad6f;--glow:#2a2114;
--y-bg:#3a2c17;--y-fg:#e8bd82;--m-bg:#242a33;--m-fg:#9fb2c9;--w-bg:#222e21;--w-fg:#9dc094;
--v-bg:#3a222c;--v-fg:#eaa2bc;--e-bg:#1e2c31;--e-fg:#93c0cc;--b-bg:#2b2338;--b-fg:#c4a9e8;--link:#7ab7ff}}
:root[data-theme=dark]{--bg:#141418;--fg:#e9e7e2;--muted:#9d9a92;--faint:#77746d;
--line:#31313a;--panel:#1c1c22;--accent:#e0ad6f;--glow:#2a2114;--y-bg:#3a2c17;
--y-fg:#e8bd82;--m-bg:#242a33;--m-fg:#9fb2c9;--w-bg:#222e21;--w-fg:#9dc094;
--v-bg:#3a222c;--v-fg:#eaa2bc;--e-bg:#1e2c31;--e-fg:#93c0cc;--b-bg:#2b2338;--b-fg:#c4a9e8;--link:#7ab7ff}
:root[data-theme=light]{--bg:#fbfaf8;--fg:#1a1a18;--muted:#6f6e68;--faint:#94928b;
--line:#e3e0d9;--panel:#fff;--accent:#8a5a2b;--glow:#fdf3e3;--y-bg:#fdf3e3;
--y-fg:#8a5a2b;--m-bg:#eef1f5;--m-fg:#4a5768;--w-bg:#e9f0e7;--w-fg:#4a6b45;
--v-bg:#fbe9ef;--v-fg:#9c3f60;--e-bg:#e6eff1;--e-fg:#3d6470;--b-bg:#f3ecfb;--b-fg:#6b4a92;--link:#1a56cc}
*{box-sizing:border-box}
a{color:var(--link)}
a{color:var(--link)}
body{margin:0;padding:2.5rem 1.5rem 6rem;background:var(--bg);color:var(--fg);
font:17px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;
overflow-x:hidden;-webkit-font-smoothing:antialiased}
.wrap{max-width:760px;margin:0 auto}
nav{font-size:.84rem;margin-bottom:2.8rem;color:var(--faint)}
nav a{color:var(--accent);text-decoration:none;margin-right:1.1rem}
nav a:hover{text-decoration:underline}
h1{font-family:Georgia,"Iowan Old Style",serif;font-size:clamp(2rem,5.5vw,3rem);
letter-spacing:-.022em;margin:0 0 .35rem;font-weight:400;word-break:break-word;line-height:1.1}
.byline{color:var(--muted);margin:0 0 .1rem;font-size:.95rem}
.byline b{color:var(--fg);font-weight:600}
.tag-line{color:var(--muted);margin:0 0 2rem}
.say{color:var(--faint);font-size:.82rem;letter-spacing:.05em;margin:.5rem 0 2rem}
blockquote.epi{margin:0 0 2.5rem;padding:.1rem 0 .1rem 1.2rem;border-left:2px solid var(--accent);
font-family:Georgia,serif;font-size:1.15rem;line-height:1.5}
h2{font-family:Georgia,serif;font-weight:400;font-size:1.4rem;margin:3.2rem 0 .3rem}
h2+.lede{color:var(--muted);font-size:.92rem;margin:0 0 1.4rem;max-width:62ch}
.origin{background:var(--glow);border:1px solid var(--line);border-left:3px solid var(--accent);
border-radius:7px;padding:1.3rem 1.5rem;margin:0 0 2rem}
.origin .k{font-size:.68rem;text-transform:uppercase;letter-spacing:.13em;font-weight:700;
color:var(--accent);margin-bottom:.5rem}
.origin .p{font-family:Georgia,serif;font-size:clamp(1.3rem,3.6vw,1.9rem);font-weight:600;
letter-spacing:-.015em;word-break:break-word;line-height:1.2;color:var(--fg)}
.origin .who{font-size:.85rem;color:var(--muted);margin-top:.55rem}
.origin .same{font-size:.85rem;color:var(--muted);margin-top:.5rem;font-style:italic}
.badge{display:inline-block;font-size:.65rem;text-transform:uppercase;letter-spacing:.07em;
font-weight:700;padding:.15rem .45rem;border-radius:3px;vertical-align:2px}
.b-marsita{background:var(--y-bg);color:var(--y-fg)}
.b-claude{background:var(--m-bg);color:var(--m-fg)}
.b-wild{background:var(--w-bg);color:var(--w-fg)}
.b-venus{background:var(--v-bg);color:var(--v-fg)}
.b-eleprocon{background:var(--e-bg);color:var(--e-fg)}
.b-bliss{background:var(--b-bg);color:var(--b-fg)}
.b-wanted{background:transparent;color:var(--accent);border:1px dashed var(--accent)}
.pos{font-style:italic;color:var(--faint);font-size:.92rem}
.def{font-size:1.14rem;margin:0 0 1.2rem}
.acro{list-style:none;padding:0;margin:-.4rem 0 1.4rem;font-family:Georgia,serif;font-size:1.1rem}
.acro b{display:inline-block;width:1.4rem;color:var(--accent)}
.spectrum{columns:2 14rem;column-gap:2rem;padding-left:1.1rem;margin:0 0 1.6rem;font-family:Georgia,serif}
.spectrum li{break-inside:avoid;margin:.15rem 0}
.spectrum.layers{columns:auto;padding-left:1.6rem;font-size:1.1rem}
.statement{border-left:3px solid var(--accent);margin:0 0 1.6rem;padding:.2rem 0 .2rem 1.2rem;font-family:Georgia,serif}
.statement .signed{margin:.1rem 0;font-style:italic;color:var(--muted)}
.cite{font-family:Georgia,serif;font-style:italic;color:var(--muted);padding-left:1rem;
border-left:2px solid var(--line);margin:0 0 1.8rem}
.field{margin:0 0 1.15rem;font-size:.94rem}
.field b{display:block;font-family:Georgia,serif;font-size:.98rem;margin-bottom:.12rem;font-weight:600}
.field span{color:var(--muted)}
.entry{border-top:1px solid var(--line);padding:1.3rem 0}
.entry:last-of-type{border-bottom:1px solid var(--line)}
.entry a.w{font-family:Georgia,serif;font-size:1.35rem;font-weight:600;color:var(--fg);
text-decoration:none;word-break:break-word}
.entry a.w:hover{color:var(--accent)}
.entry p{margin:.3rem 0 0;color:var(--muted);font-size:.94rem}
.entry .orig{font-size:.82rem;color:var(--faint);margin-top:.3rem}
.count{display:inline-block;min-width:2.2rem;font-family:Georgia,serif;font-size:1.5rem;
font-weight:700;color:var(--accent)}
.zero{color:var(--faint);font-weight:400}
.rank{display:flex;gap:1rem;align-items:baseline;border-top:1px solid var(--line);padding:.9rem 0}
.rank:last-of-type{border-bottom:1px solid var(--line)}
.rank .n{font-variant-numeric:tabular-nums;color:var(--faint);font-size:.85rem;min-width:2rem}
.rank .body{flex:1}
.rank a{font-family:Georgia,serif;font-size:1.15rem;font-weight:600;color:var(--fg);
text-decoration:none;word-break:break-word}
.rank a:hover{color:var(--accent)}
.sight{border-left:2px solid var(--accent);padding:.1rem 0 .1rem 1rem;margin:0 0 1.1rem}
.sight .when{font-size:.76rem;color:var(--faint);letter-spacing:.05em;text-transform:uppercase}
.sight .what{margin:.15rem 0 0}
.empty{background:var(--panel);border:1px dashed var(--line);border-radius:8px;
padding:1.3rem 1.4rem;color:var(--muted);font-size:.94rem}
.cta{display:inline-block;margin-top:.9rem;padding:.55rem .95rem;border:1px solid var(--accent);
border-radius:5px;color:var(--accent);text-decoration:none;font-size:.88rem;font-weight:600}
.cta:hover{background:var(--accent);color:var(--bg)}
.score{font-size:.79rem;color:var(--faint);font-variant-numeric:tabular-nums}
table{border-collapse:collapse;width:100%;font-size:.9rem;margin-top:1rem}
th,td{text-align:left;padding:.55rem .7rem;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.win{color:var(--accent);font-weight:700;font-size:.75rem;letter-spacing:.05em}
footer{margin-top:4rem;padding-top:1.4rem;border-top:1px solid var(--line);
color:var(--faint);font-size:.85rem}
footer a{color:var(--accent)}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.87em}
figure{margin:0 0 2rem}
figure img{width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:8px}
figcaption{font-size:.82rem;color:var(--faint);margin-top:.5rem}
.wotd{background:var(--glow);border:1px solid var(--line);border-left:3px solid var(--accent);
border-radius:7px;padding:1.4rem 1.6rem;margin:0 0 2.6rem}
.wotd .k{font-size:.68rem;text-transform:uppercase;letter-spacing:.13em;font-weight:700;
color:var(--accent);margin-bottom:.55rem}
.wotd a.w{font-family:Georgia,serif;font-size:clamp(1.5rem,4.2vw,2.1rem);font-weight:600;
color:var(--fg);text-decoration:none;letter-spacing:-.015em;word-break:break-word}
.wotd a.w:hover{color:var(--accent)}
.wotd p{margin:.45rem 0 0;color:var(--muted);font-size:.95rem}
.wotd .pair-title{font-family:Georgia,serif;font-size:clamp(1.1rem,2.8vw,1.35rem);
color:var(--muted);font-style:italic;margin-bottom:.5rem;word-break:break-word}
.wotd .names{display:flex;flex-wrap:wrap;align-items:baseline;gap:.1rem .55rem}
.wotd .amp{color:var(--accent);font-family:Georgia,serif;font-size:1.3rem;padding:0 .1rem}
.wotd .pair-note{margin-top:.8rem;padding-top:.7rem;border-top:1px solid var(--line);
font-size:.9rem;font-style:italic}
.stamp{display:inline-block;font-size:.68rem;text-transform:uppercase;letter-spacing:.1em;
font-weight:700;padding:.2rem .5rem;border-radius:3px;background:var(--accent);color:var(--bg);
vertical-align:2px}
.search{margin:0 0 2.4rem}
.search input{width:100%;padding:.75rem 1rem;font:inherit;color:var(--fg);background:var(--panel);
border:1px solid var(--line);border-radius:8px}
.search input:focus{outline:2px solid var(--accent);outline-offset:1px}
.search p{margin:.5rem 0 0;font-size:.88rem;color:var(--muted)}
[hidden]{display:none!important}
figure img.zoom{cursor:zoom-in}
.lb{width:100vw;height:100dvh;max-width:none;max-height:none;margin:0;padding:0;border:0;
background:rgba(12,12,16,.94);color:#eee;overflow:hidden}
.lb[open]{display:flex;flex-direction:column}
.lb::backdrop{background:transparent}
.lb .stage{flex:1;min-height:0;display:flex;overflow:auto;padding:3.4rem 1rem .6rem}
.lb img{margin:auto;max-width:100%;max-height:100%;object-fit:contain;cursor:zoom-in}
.lb.big img{max-width:none;max-height:none;cursor:zoom-out}
.lb .cap{margin:0;padding:.3rem 4.5rem 1.1rem;text-align:center;font-size:.88rem;line-height:1.45}
.lb button{position:absolute;z-index:1;width:2.8rem;height:2.8rem;border:0;border-radius:50%;
background:rgba(40,40,48,.85);color:#fff;font-size:1.4rem;line-height:1;cursor:pointer}
.lb button:hover{background:var(--accent)}
.lb .x{top:.6rem;right:.8rem}
.lb .prev,.lb .next{bottom:.6rem}
.lb .prev{left:.8rem}
.lb .next{right:.8rem}
"""

# One lightbox for every picture on a page. Without scripts, linked images still open.
LIGHTBOX = """<script>(function(){
var pics=[].filter.call(document.querySelectorAll('figure img'),function(i){
var a=i.closest('a');return !a||/\\.(webp|jpe?g|png|gif)$/i.test(a.pathname)});
if(!pics.length||!window.HTMLDialogElement)return;
var d=document.createElement('dialog'),n=0,sx=null;d.className='lb';d.setAttribute('aria-label','Image gallery');
d.innerHTML='<button class="x" aria-label="Close">\u00d7</button><div class="stage"><img alt=""></div>'+
'<p class="cap" aria-live="polite"></p><button class="prev" aria-label="Previous image">\u2039</button>'+
'<button class="next" aria-label="Next image">\u203a</button>';
document.body.appendChild(d);
var q=function(s){return d.querySelector(s)},im=q('img'),st=q('.stage');
function show(k){n=(k+pics.length)%pics.length;var p=pics[n],a=p.closest('a'),
c=p.closest('figure').querySelector('figcaption');d.classList.remove('big');
im.src=a?a.href:p.src;im.alt=p.alt;
q('.cap').textContent=(c?c.textContent:'')+(pics.length>1?(c?'  \u00b7  ':'')+(n+1)+' / '+pics.length:'')}
function open(k){show(k);d.showModal();document.documentElement.style.overflow='hidden'}
d.addEventListener('close',function(){document.documentElement.style.overflow=''});
pics.forEach(function(p,k){var a=p.closest('a'),t=a||p;p.classList.add('zoom');
if(!a){p.tabIndex=0;p.setAttribute('role','button')}
t.addEventListener('click',function(ev){if(ev.metaKey||ev.ctrlKey||ev.shiftKey)return;ev.preventDefault();open(k)});
if(!a)p.addEventListener('keydown',function(ev){if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();open(k)}})});
if(pics.length<2)q('.prev').hidden=q('.next').hidden=true;
q('.prev').onclick=function(){show(n-1)};q('.next').onclick=function(){show(n+1)};
q('.x').onclick=function(){d.close()};
st.onclick=function(ev){if(ev.target===im)d.classList.toggle('big');else d.close()};
d.addEventListener('keydown',function(ev){if(ev.key==='ArrowLeft')show(n-1);if(ev.key==='ArrowRight')show(n+1)});
st.addEventListener('touchstart',function(ev){sx=ev.touches.length===1?ev.touches[0].clientX:null},{passive:true});
st.addEventListener('touchend',function(ev){if(sx===null||d.classList.contains('big'))return;
var m=ev.changedTouches[0].clientX-sx;sx=null;if(Math.abs(m)>50)show(n+(m<0?1:-1))},{passive:true});
})();</script>"""

SEARCH = """<div class="search" role="search" hidden><input id="q" type="search" autocomplete="off"
placeholder="Search the words" aria-label="Search the words"><p id="qn" role="status"></p></div>
<script>document.addEventListener('DOMContentLoaded',function(){
var f=function(s){return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase()},
q=document.getElementById('q'),out=document.getElementById('qn'),
es=[].map.call(document.querySelectorAll('.entry'),function(x){return{x:x,s:f(x.textContent+' '+(x.dataset.s||''))}});
q.closest('.search').hidden=false;
function run(){var ts=f(q.value).split(/\\s+/).filter(Boolean),c=0;
es.forEach(function(o){var ok=ts.every(function(t){return o.s.indexOf(t)>-1});o.x.hidden=!ok;if(ok)c++});
document.querySelectorAll('.group').forEach(function(g){g.hidden=!g.querySelector('.entry:not([hidden])')});
document.querySelectorAll('.wotd,.rest').forEach(function(r){r.hidden=ts.length>0});
out.textContent=ts.length?(c?c+(c===1?' word':' words'):'No word for that yet.'):''}
q.addEventListener('input',run);run()});</script>"""

LABEL = {"marsita": "coined here", "venus": "coined here",
         "claude": "suggested", "wild": "found in the wild"}


def person(w, d):
    """The named human who coined this word, or None if nobody is credited."""
    return d.get("people", {}).get(w["coiner"])


def e(s):
    return html.escape(str(s or ""))


def page(title, desc, canon, body, depth, jsonld=None, og_image=None):
    up = "../" * depth
    ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>' if jsonld else ""
    card = "summary_large_image" if og_image else "summary"
    img_tag = f'<meta property="og:image" content="{e(og_image)}">' if og_image else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">
<meta property="og:type" content="article">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:site_name" content="Wordshaping">
<meta name="twitter:card" content="{card}">
{img_tag}
{ld}
<style>{CSS}</style>
</head>
<body><div class="wrap">
<nav><a href="{up if depth else ''}">the lexicon</a><a href="{up}leaderboard/">leaderboard</a><a href="{up}wanted/">wanted</a><a href="{up}working-table.html">working table</a><a href="{up}field-notes/">field notes</a><a href="{REPO}">source</a></nav>
{body}
<footer>
<a href="{up if depth else ''}">Wordshaping</a> — a lexicon of words that should already exist.<br>
Sightings are the only thing ranked here. Add one by
<a href="{REPO}/issues/new">opening an issue</a> or editing <code>words.json</code>.<br>
On X: <a href="{X}">@wordshaping</a>
</footer>
</div><!-- agentic-creativity -->
<div class="agentic-creativity" role="navigation" aria-label="Agentic creativity" style="max-width:960px;margin:32px auto 24px;padding:14px 16px;text-align:center;font-size:14px;line-height:1.8;border-top:1px solid rgba(128,128,128,.35)"><a href="https://planetarycouncil.github.io/visualisation-of-projects/" style="color:inherit"><strong>Agentic creativity</strong></a>: <a href="https://planetarycouncil.github.io/lovescale/" style="color:inherit">Love Scale</a> · <a href="https://planetarycouncil.github.io/sorryscale/" style="color:inherit">Sorry Scale</a> · <a href="https://laughterscale.com/" style="color:inherit">Laughter Scale</a> · <a href="https://planetarycouncil.github.io/absurdscale/" style="color:inherit">Absurd Scale</a> · <a href="https://brainfarts.planetarycouncil.org/" style="color:inherit">AI Brain Farts</a> · <a href="https://planetarycouncil.github.io/selfie-gallery/" style="color:inherit">Selfie Gallery</a> · <a href="https://poemrating.com/" style="color:inherit">Poem Rating</a> · <strong>Wordshaping</strong> · <a href="https://artbenchmark.org/" style="color:inherit">Art Benchmark</a><br><a href="https://poemrating.com/" style="color:inherit">← Poem Rating</a> · <a href="https://artbenchmark.org/" style="color:inherit">Art Benchmark →</a></div>
{LIGHTBOX if "<figure" in body else ""}
</body>
</html>
"""


MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def pretty(iso):
    """2026-08-25 -> 25 August 2026."""
    y, m, dd = iso.split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1]} {y}"


def wotd_schedule(ws):
    """Every dated entry, oldest first."""
    return sorted((w for w in ws if w.get("wotd")), key=lambda w: w["wotd"])


def wotd_cast(w, ws, d):
    """The words sharing a day: the lead entry first, then any it is paired with."""
    by_slug = {x["slug"]: x for x in ws}
    return [w] + [by_slug[s] for s in w.get("wotd_with", []) if s in by_slug]


def word_of_the_day(ws, on=None):
    """The latest entry whose day has arrived. Future dates wait their turn."""
    on = on or date.today().isoformat()
    due = [w for w in wotd_schedule(ws) if w["wotd"] <= on]
    return due[-1] if due else None


def badge(c, by=None):
    label = (by or {}).get("label") or LABEL.get(c, c)
    tint = (by or {}).get("tint", c)
    return f'<span class="badge b-{tint}">{label}</span>'


def named(by):
    """The coiner's name, linked to wherever their work lives."""
    n = e(by["name"])
    return f'<a href="{e(by["url"])}">{n}</a>' if by.get("url") else n


def origin_block(w, by):
    """The author's original, presented as the record it is."""
    who = e(by["name"]) if by else e(LABEL[w["coiner"]]).capitalize()
    if w["proposed"] == w["word"]:
        return (f'<div class="origin"><div class="k">As first written</div>'
                f'<div class="p">{e(w["proposed"])}</div>'
                f'<div class="same">Stands today exactly as it was first set down.</div></div>')
    return (f'<div class="origin"><div class="k">As first written</div>'
            f'<div class="p">{e(w["proposed"])}</div>'
            f'<div class="who">The original, by {who}. '
            f'The headword above is where it settled — the intention was here first.</div></div>')


def moved_page(old, w, site):
    """A word that changed its headword keeps its old URL alive, pointing here."""
    dest = f'{site}/{w["slug"]}/'
    body = (f'<h1>{e(w["word"])}</h1>'
            f'<p class="tag-line">This word is now at <a href="../{w["slug"]}/">'
            f'/{e(w["slug"])}/</a>. It was catalogued here as <b>{e(old)}</b>, which was a '
            f'shortening of the author\'s original. The original stands.</p>'
            f'<p><a class="cta" href="../{w["slug"]}/">Go to {e(w["word"])} &rarr;</a></p>')
    h = page(f'{old} — now {w["word"]} — Wordshaping',
             f'{old} is now catalogued as {w["word"]}.', dest, body, 1)
    return h.replace("<head>", f'<head>\n<meta http-equiv="refresh" content="0; url=../{w["slug"]}/">'
                               f'\n<meta name="robots" content="noindex,follow">', 1)


WANTED_BADGE = '<span class="badge b-wanted">wanted</span>'


def propose_url(w):
    return f'{REPO}/issues/new?title=Proposal:+{w["slug"]}'


def proposals_block(w):
    """The open shop on a gap's page: what has been offered, and how to offer more."""
    pr = w.get("proposals", [])
    out = [f'<h2>Proposals <span class="count{"" if pr else " zero"}">{len(pr)}</span></h2>']
    if pr:
        for x in pr:
            who = f' — {e(x["by"])}' if x.get("by") else ""
            out.append(f'<div class="sight"><div class="when"><b>{e(x["word"])}</b>{who}</div>'
                       f'<p class="what">{e(x.get("what", ""))}</p></div>')
    else:
        out.append('<div class="empty">Nothing offered yet. The shop is open: propose a word, '
                   'and it is listed here under your name. A proposal that catches on gets its '
                   'own page in the lexicon, credited to you.</div>')
    out.append(f'<a class="cta" href="{propose_url(w)}">Propose a word →</a>')
    return out


def wanted_page(d, site):
    gaps = [w for w in d["words"] if w["status"] == "wanted"]
    rows = "".join(
        f'<div class="entry"><a class="w" href="../{w["slug"]}/">{e(w["word"])}</a> '
        f'<span class="pos">{e(w["pos"])}</span> {WANTED_BADGE} '
        f'<span class="score">· {len(w.get("proposals", []))} proposed</span>'
        f'<p>{e(w["def"])}</p></div>' for w in gaps)
    body = (f'<h1>Wanted</h1><p class="tag-line">The shop is open.</p>'
            f'<blockquote class="epi">Words that should exist and do not, yet.</blockquote>'
            f'<p class="lede">Each gap below is a distinction people need and English will not '
            f'make for them. Propose a word for any of them — open an issue, or edit '
            f'<code>words.json</code> directly. Every proposal is listed on the gap\'s page under '
            f'its coiner\'s name, and the one that gets used in public moves into the lexicon '
            f'with its own page and its own credit.</p>'
            f'<h2>Open gaps <span class="count">{len(gaps)}</span></h2>{rows}'
            f'<p><a class="cta" href="{REPO}/issues/new?title=Wanted:+">Report a gap →</a></p>')
    return page("Wanted — Wordshaping",
                "Gaps in English waiting for a word. Propose one.",
                f"{site}/wanted/", body, 1)


def frozen_feature(w):
    """Keep the downloadable, self-contained mixer in sync with the entry."""
    templates = ROOT / "templates"
    count = str(sum(len(section["items"]) for section in w["spectra"]))
    data = json.dumps(w["spectra"], ensure_ascii=False).replace("<", r"\u003c")
    mixer = (templates / "mixer.html").read_text().replace("{{count}}", count)
    (ROOT / "frozen" / "mixer.html").write_text(mixer.replace("{{groups}}", data))
    posters = [
        ("law", 1122, 1402, "The law has changed", "Mock awareness notice with a bagged frozen chicken and a reference to section 114."),
        ("exemption", 1122, 1402, "Exemption requested", "A frozen chicken requests an exemption on the grounds that it cannot consent."),
        ("prohibition", 1122, 1402, "Opposition and endorsement", "A chicken and a proscription file illustrate the difference between questioning a prohibition and endorsing an act."),
        ("disclaimers", 1024, 1536, "A disclaimer to the disclaimer", "A glitching Union Jack above increasingly elaborate disclaimers about political speech and a fictional request for consent."),
        ("contemporary-standards", 1448, 2048, "Contemporary standards", "An octopus judge, a rabbit and a flamingo consider whether repeating the joke changes the culture."),
        ("madman", 1122, 1402, "The Madman Paradox", "A flamingo posts something unhinged so people will take him more seriously."),
    ]
    gallery = "".join(
        f'<figure style="margin:0"><a href="{slug}.webp"><img src="{slug}.webp" '
        f'width="{width}" height="{height}" loading="lazy" alt="{e(alt)}"></a>'
        f'<figcaption>{n:02} · {e(title)}</figcaption></figure>'
        for n, (slug, width, height, title, alt) in enumerate(posters, 1))
    return (templates / "frozen.html").read_text().replace("{{count}}", count).replace("{{posters}}", gallery)


def word_page(w, site, d):
    canon = f'{site}/{w["slug"]}/'
    s = w.get("score")
    score = ""
    if s:
        score = (f'<p class="score">slot {s["slot"]} · form {s["form"]} · clarity {s["clarity"]}'
                 f' · music {s["music"]} → {s["total"]}/25 · one reader\'s opinion, ranks nothing</p>')

    by = person(w, d)
    wanted = w["status"] == "wanted"
    author_line = (f'<p class="byline">Gap raised by <b>{named(by)}</b></p>' if wanted and by else
                   f'<p class="byline">Coined by <b>{named(by)}</b></p>' if by else
                   f'<p class="byline">{e(LABEL[w["coiner"]]).capitalize()}</p>')

    via = w.get("via")
    if via:
        who = f'<a href="{e(via["url"])}">{e(via["name"])}</a>' if via.get("url") else e(via["name"])
        author_line += f'<p class="byline">Brought here by <b>{who}</b>{e(via.get("where", ""))}</p>'

    tags = w.get("tagged", [])
    if tags:
        names = " · ".join(f'<a href="{e(t["url"])}">{e(t["name"])}</a>' if t.get("url")
                           else e(t["name"]) for t in tags)
        author_line += f'<p class="byline">Tagged: {names}</p>'

    stamp = ""
    day = w.get("wotd") or next((x["wotd"] for x in d["words"]
                                 if w["slug"] in x.get("wotd_with", [])), None)
    if day:
        stamp = (f'<p class="tag-line"><span class="stamp">Word of the day</span> '
                 f'<span class="pos">{e(pretty(day))}</span></p>')

    p = [f'<h1>{e(w["word"])}</h1>',
         author_line,
         stamp,
         f'<p class="tag-line"><span class="pos">{e(w["pos"])}</span> '
         f'{WANTED_BADGE if wanted else badge(w["coiner"], by)}</p>',
         f'<p class="say">{e(w["say"])}</p>',
         origin_block(w, by),
         f'<p class="def">{e(w["def"])}</p>']
    acro = w.get("acronym", [])
    if acro:
        p.append('<ul class="acro">' + "".join(
            f'<li><b>{e(a["letter"])}</b> {e(a["word"])}</li>' for a in acro) + '</ul>')

    im = w.get("image")
    og_image = None
    if im:
        # A leading slash means site-root, so one poster can serve several pages.
        src = im["file"]
        og_image = site + src if src.startswith("/") else canon + src
        cap = f'<figcaption>{e(im.get("caption"))}</figcaption>' if im.get("caption") else ""
        p.append(f'<figure><img src="{e(src)}" alt="{e(im.get("alt"))}" '
                 f'loading="lazy">{cap}</figure>')
    if w.get("cite"):
        p.append(f'<p class="cite">{e(w["cite"])}</p>')
    if w.get("etym"):
        p.append(f'<p class="field"><b>Etymology</b><span>{e(w["etym"])}</span></p>')
    if w.get("note"):
        p.append(f'<p class="field"><b>Note</b><span>{e(w["note"])}</span></p>')
    if w.get("forms"):
        p.append(f'<p class="field"><b>Derived forms</b><span>{e(w["forms"])}</span></p>')
    for sub in w.get("sub", []):
        p.append(f'<h2 id="{e(sub["slug"])}">{e(sub["word"])}</h2>')
        if sub.get("say"):
            p.append(f'<p class="field"><b>Say</b><span>{e(sub["say"])}</span></p>')
        p.append(f'<p class="def">{e(sub["def"])}</p>')
        if sub.get("cite"):
            p.append(f'<p class="cite">{e(sub["cite"])}</p>')
        if sub.get("note"):
            p.append(f'<p class="field"><b>Note</b><span>{e(sub["note"])}</span></p>')
    if w["slug"] == "frozen":
        p.append(frozen_feature(w))
    for sp in w.get("spectra", []):
        p.append(f'<h2>{e(sp["title"])}</h2>')
        if sp.get("lede"):
            p.append(f'<p class="lede">{e(sp["lede"])}</p>')
        tag, cls = ("ol", "spectrum layers") if sp.get("ordered") else ("ul", "spectrum")
        p.append(f'<{tag} class="{cls}">' + "".join(
            f'<li>{e(x)}</li>' for x in sp["items"]) + f'</{tag}>')
    st = w.get("statement")
    if st:
        p.append(f'<h2>{e(st["title"])}</h2><blockquote class="statement">'
                 + "".join(f'<p>{e(x)}</p>' for x in st["lines"])
                 + "".join(f'<p class="signed">{e(x)}</p>' for x in st.get("signed", []))
                 + '</blockquote>')
    sps = w.get("specimens", [])
    if sps:
        p.append('<h2>Specimen</h2>' if len(sps) == 1 else '<h2>Specimens</h2>')
    for sp in sps:
        cap = f'<figcaption>{e(sp.get("caption"))}</figcaption>' if sp.get("caption") else ""
        p.append(f'<figure><img src="{e(sp["file"])}" '
                 f'alt="{e(sp.get("alt"))}" loading="lazy">{cap}</figure>')
    p.append(score)

    fam = [x for x in d["words"] if w.get("family") and x.get("family") == w["family"]]
    if fam:
        p.append('<h2>Word family</h2>')
        for x in fam:
            name = (f'<b>{e(x["word"])}</b>' if x["slug"] == w["slug"]
                    else f'<a href="../{e(x["slug"])}/">{e(x["word"])}</a>')
            p.append(f'<div class="sight"><div class="when">{name} · {e(x["pos"])}</div>'
                     f'<p class="what">{e(x.get("gloss", ""))}</p></div>')

    bg = w.get("background")
    if bg:
        p.append('<h2>Background</h2>')
        p.append(f'<p class="lede">{e(bg["text"])}</p>')
        for s in bg.get("sources", []):
            p.append(f'<div class="sight"><div class="when"><a href="{e(s["url"])}">'
                     f'{e(s["where"])}</a></div></div>')

    at = w.get("attested", [])
    if at:
        p.append('<h2>What English already tried</h2>'
                 '<p class="lede">Patches already in circulation. Each covers one of the gaps, '
                 'none covers all of them.</p>' if wanted else
                 '<h2>Prior use of the form</h2>'
                 '<p class="lede">Where this string was already doing work before it was put to '
                 'this use. The sense below is the coinage; the spelling is not.</p>')
        for a in at:
            link = f' — <a href="{e(a["url"])}">source</a>' if a.get("url") else ""
            p.append(f'<div class="sight"><div class="when">{e(a.get("where"))}{link}</div>'
                     f'<p class="what">{e(a.get("what"))}</p></div>')

    reps = w.get("replies", [])
    if reps:
        p.append('<h2>Default replies</h2>'
                 '<p class="lede">Ready-made lines for when the moment comes.</p>')
        for r in reps:
            p.append(f'<div class="sight"><div class="when">{e(r.get("when"))}</div>')
            for ln in r["lines"]:
                p.append(f'<p class="what"><b>{e(ln["who"])}:</b> {e(ln["say"])}</p>')
            p.append('</div>')

    if wanted:
        p.extend(proposals_block(w))
    sg = [] if wanted else w.get("sightings", [])
    n = len(sg)
    if not wanted:
        p.append(f'<h2>Sightings in public <span class="count{"" if n else " zero"}">{n}</span></h2>')
    if wanted:
        pass
    elif sg:
        p.append('<p class="lede">Documented uses outside this project.</p>')
        for si in sg:
            link = f' — <a href="{e(si["url"])}">link</a>' if si.get("url") else ""
            p.append(f'<div class="sight"><div class="when">{e(si.get("date"))} · '
                     f'{e(si.get("where"))}{link}</div>'
                     f'<p class="what">{e(si.get("what"))}</p></div>')
    else:
        p.append('<div class="empty">No documented use yet. Every word in every dictionary '
                 'started exactly here, and the only thing that ever moved one was somebody '
                 'using it where other people could see.</div>')
    if not wanted:
        p.append(f'<a class="cta" href="{REPO}/issues/new?title=Sighting:+{e(w["slug"])}">'
                 f'Document a sighting →</a>')

    posts = w.get("posts", [])
    if posts:
        p.append('<h2>From @wordshaping</h2>'
                 '<p class="lede">Our own posts about this word. Not counted as sightings.</p>')
        for po in posts:
            p.append(f'<div class="sight"><div class="when">{e(po.get("date"))} · '
                     f'<a href="{e(po["url"])}">post on X</a></div>'
                     f'<p class="what">{e(po.get("what"))}</p></div>')

    ld = {"@context": "https://schema.org", "@type": "DefinedTerm",
          "name": w["word"], "description": w["def"], "url": canon,
          "alternateName": w["proposed"],
          "inDefinedTermSet": {"@type": "DefinedTermSet", "name": "Wordshaping", "url": site + "/"}}
    if by:
        ld["creator"] = {"@type": "Person", "name": by["name"], "url": by.get("url", "")}

    if og_image:
        ld["image"] = og_image

    return page(f'{w["word"]} — Wordshaping', w["def"][:180], canon,
                "\n".join(p), 1, ld, og_image)


def lexicon_page(d, site, author):
    ws = d["words"]
    groups = [("The lexicon",
               "Every word has its own page and its own URL, where the original wording is preserved "
               "and public use is documented. Nothing here is removed for scoring badly.",
               [w for w in ws if w["status"] == "coined"]),
              ("Wanted",
               "Gaps with no word yet. The shop is open: each one takes proposals, and the "
               "proposal that catches on moves up into the lexicon under its coiner's name.",
               [w for w in ws if w["status"] == "wanted"]),
              ("Kept as a record",
               "Built on reasoning that later turned out to be wrong. Retained rather than deleted, "
               "because the reasoning is the point.",
               [w for w in ws if w["status"] == "deprecated"]),
              ("Old words, new senses",
               "The form was already in the language, in a field with nothing to do with this one. "
               "What is new is the sense — no empty slot to fill, an occupied one to take.",
               [w for w in ws if w["status"] == "new-sense"]),
              ("Words that turned out to be real",
               "Proposed here, then found already living in the language. Half the work of coining "
               "is discovering you did not need to.",
               [w for w in ws if w["status"] == "already-real"])]

    def block(lst):
        out = []
        for w in lst:
            n = len(w.get("sightings", []))
            seen = f' <span class="score">· {n} sighting{"" if n == 1 else "s"}</span>' if n else ""
            pby = person(w, d)
            cred = (f' <span class="score">· {named(pby)}</span>'
                    if pby and pby["name"] != author["name"] else "")
            orig = ("" if w["proposed"] == w["word"] else
                    f'<div class="orig">first written <b>{e(w["proposed"])}</b></div>')
            tag = WANTED_BADGE if w["status"] == "wanted" else badge(w["coiner"], pby)
            # Searchable though not shown here: other forms, sub-words, listed variants.
            extra = " ".join([w["slug"], w.get("forms", ""), w.get("cite", ""), *w.get("was", []),
                              *(s["word"] for s in w.get("sub", [])),
                              *(x for sp in w.get("spectra", []) for x in sp["items"])])
            out.append(f'<div class="entry" data-s="{e(extra)}"><a class="w" href="{w["slug"]}/">{e(w["word"])}</a> '
                       f'<span class="pos">{e(w["pos"])}</span> {tag}{cred}{seen}'
                       f'<p>{e(w["def"])}</p>{orig}</div>')
        return "\n".join(out)

    seams = "\n".join(
        f'<tr><td><code>{e(s["seam"])}</code></td><td>{e(s["truth"])}</td>'
        f'<td>{"<span class=win>" + e(s["verdict"]) + "</span>" if s["verdict"] != "does not parse" else e(s["verdict"])}</td></tr>'
        for s in d["seams"])
    rules = "\n".join(f'<p class="field"><b>{e(r["rule"])}</b><span>{e(r["body"])}</span></p>'
                      for r in d["rules"])

    body = (f'<h1>Wordshaping</h1>'
            f'<p class="byline">A lexicon by <b>{e(author["name"])}</b></p>'
            f'<p class="tag-line">Words that should already exist.</p>'
            f'<blockquote class="epi">Subtle nuances like this matter. '
            f'Good wordsmithing and wordshaping matters.</blockquote>' + SEARCH)
    wd = word_of_the_day(ws)
    if wd:
        def band(x):
            """One day's worth: a title, then every word that shares the day."""
            cast = wotd_cast(x, ws, d)
            names, defs = [], []
            for c in cast:
                cby = person(c, d)
                credit = (f' <span class="pos">— {named(cby)}</span>'
                          if cby and cby["name"] != author["name"] else "")
                names.append(f'<a class="w" href="{c["slug"]}/">{e(c["word"])}</a>{credit}')
                lead = f'<b>{e(c["word"])}</b> — ' if len(cast) > 1 else ""
                defs.append(f'<p>{lead}{e(c["def"])}</p>')
            head = (f'<div class="pair-title">{e(x["wotd_title"])}</div>'
                    if x.get("wotd_title") and len(cast) > 1 else "")
            note = f'<p class="pair-note">{e(x["wotd_note"])}</p>' if x.get("wotd_note") else ""
            return (head + '<div class="names">' + '<span class="amp">+</span>'.join(names)
                    + '</div>' + "".join(defs) + note)

        body += (f'<div class="wotd" id="wotd">'
                 f'<div class="k">Word{"s" if wd.get("wotd_with") else ""} of the day · '
                 f'<span data-w="on">{e(pretty(wd["wotd"]))}</span></div>'
                 f'<div data-w="body">{band(wd)}</div></div>')
        # The page is rebuilt only on push, so the turnover happens in the reader's
        # own clock. Scheduled entries are inert until their date arrives.
        sched = [{"on": x["wotd"], "pretty": pretty(x["wotd"]),
                  "many": bool(x.get("wotd_with")), "html": band(x)}
                 for x in wotd_schedule(ws)]
        body += ('<script>(function(){var S=' + json.dumps(sched) + ';'
                 'var t=new Date(),p=function(n){return(n<10?"0":"")+n},'
                 'today=t.getFullYear()+"-"+p(t.getMonth()+1)+"-"+p(t.getDate()),c=null;'
                 'for(var i=0;i<S.length;i++){if(S[i].on<=today)c=S[i]}'
                 'if(!c)return;var b=document.getElementById("wotd");'
                 'b.querySelector(\'[data-w="on"]\').textContent=c.pretty;'
                 'b.querySelector(\'[data-w="body"]\').innerHTML=c.html;'
                 'b.querySelector(".k").firstChild.nodeValue="Word"+(c.many?"s":"")+" of the day \\u00b7 ";'
                 '})();</script>')

    for title, lede, lst in groups:
        body += f'<section class="group"><h2>{title}</h2><p class="lede">{lede}</p>{block(lst)}</section>'
    body += (f'<div class="rest"><h2>Eight false seams</h2><p class="lede">Chunks heard as single suffixes where the '
             f'join actually falls elsewhere. Three of the eight are now in dictionaries or academic '
             f'use. Nothing distinguishes them from the other five except that enough people repeated '
             f'them.</p><table><thead><tr><th>heard as</th><th>actually</th><th>fate</th></tr></thead>'
             f'<tbody>{seams}</tbody></table>'
             f'<h2>How the words were made</h2>{rules}</div>')

    ld = {"@context": "https://schema.org", "@type": "DefinedTermSet",
          "name": "Wordshaping", "url": site + "/",
          "description": "A lexicon of words that should already exist.",
          "creator": {"@type": "Person", "name": author["name"], "url": author.get("url", "")}}
    return page("Wordshaping — a lexicon of words that should already exist",
                "A lexicon of coined words, each with its own page: the original wording as first "
                "written, the etymology, and documented use in public.", site + "/", body, 0, ld)


def leaderboard_page(d, site):
    PEOPLE = d.get("people", {})
    ws = [w for w in d["words"] if w["status"] in ("coined", "new-sense", "already-real")]
    ws.sort(key=lambda w: (-len(w.get("sightings", [])), w["word"]))
    total = sum(len(w.get("sightings", [])) for w in ws)
    live = sum(1 for w in ws if w.get("sightings"))
    rows = "".join(
        f'<div class="rank"><div class="n">{i}</div><div class="body">'
        f'<a href="../{w["slug"]}/">{e(w["word"])}</a> {badge(w["coiner"], PEOPLE.get(w["coiner"]))}</div>'
        f'<div class="count{"" if w.get("sightings") else " zero"}">'
        f'{len(w.get("sightings", []))}</div></div>'
        for i, w in enumerate(ws, 1))
    body = (f'<h1>Leaderboard</h1><p class="tag-line">Ranked by documented use in public. '
            f'Nothing else.</p>'
            f'<blockquote class="epi">The only difference between an error and a new word '
            f'is uptake.</blockquote>'
            f'<p class="lede">This project found eight false seams — chunks heard as suffixes where '
            f'no join exists. Five do not parse in English. Three are in dictionaries. The difference '
            f'is not correctness, elegance, or anyone\'s opinion; it is that enough people repeated '
            f'the last three. So that is the only thing counted here.</p>'
            f'<p class="lede"><b>{live}</b> of <b>{len(ws)}</b> words have been seen in the wild, '
            f'across <b>{total}</b> documented sightings. Scores appear on each word\'s page and '
            f'sort nothing.</p><h2>Standings</h2>{rows}')
    return page("Leaderboard — Wordshaping",
                "Coined words ranked by documented use in public.",
                f"{site}/leaderboard/", body, 1)


FIELD_NOTES = [
    ("first-world-problem", "A wordshaper's first-world problem", "18 December 2026",
     "Speech-to-text turns new words back into old phrases. Four out of four, and why."),
]


def field_notes_page(site):
    rows = "".join(f'<div class="entry"><a class="w" href="{s}/">{e(t)}</a> '
                   f'<span class="pos">{e(dt)}</span><p>{e(desc)}</p></div>'
                   for s, t, dt, desc in FIELD_NOTES)
    body = ('<h1>Field notes</h1>'
            '<p class="tag-line">What happens when you actually use the words.</p>'
            '<p class="lede">Coining a word is the first step. Saying it, typing it, getting a '
            'machine to spell it and other people to repeat it is where the practical problems '
            'are. These notes record them as they turn up, with what helped, so the next '
            'wordshaper meets them forewarned.</p>'
            f'<h2>Notes <span class="count">{len(FIELD_NOTES)}</span></h2>{rows}'
            f'<p><a class="cta" href="{REPO}/issues/new?title=Field+note:+">Suggest a field note →</a></p>')
    return page("Field notes — Wordshaping",
                "Practical notes on using new words: dictation, spelling, getting them repeated.",
                f"{site}/field-notes/", body, 1)


def dictation_page(site):
    """A field note: why dictation cannot spell a word that is not in its corpus yet."""
    ex = [("actineutral", "acting neutral"), ("actignoring", "act ignoring"), ("actihating", "activating"), ("hearter", "harder")]
    rows = "".join(f'<p class="field"><b><a href="../../{w}/">{w}</a></b><span>heard as <i>{e(h)}</i></span></p>'
                   for w, h in ex)
    body = (
        '<h1>A wordshaper\'s first-world problem</h1>'
        '<p class="tag-line"><a href="../">Field notes</a> · 18 December 2026</p>'
        '<blockquote class="epi">Your text-to-speech does not compute it yet. '
        'It\'s funny how it cannot get it, but you understand.</blockquote>'
        '<p class="lede">Most wordshapers meet the same problem sooner or later. You coin a word, '
        'say it out loud to your AI agent, and the speech-to-text turns it back into words that '
        'already exist. Not once, not twice. On the day this note was written it happened three '
        'times out of three. The next day, hearter came out as harder: four out of four.</p>'
        f'<h2>The record</h2>{rows}'
        '<p>Each transcription is a plausible English word or phrase. None of them is the coinage. The '
        'agent reading the transcript still understood all three from context, which leaves '
        'an odd division of labour: one machine cannot hear the word, the next one can read it. (Hearter '
        'needed help: the coiner typed it in afterwards.)</p>'
        '<h2>Why it happens</h2>'
        '<p>Speech recognition does not only listen. It also predicts: it weighs what the sound '
        'could be against what people usually say, and that weighting comes from the speech and '
        'text it was trained on. A coined word is, by definition, missing from that corpus. So '
        'the nearest familiar phrase wins. The better the coinage hides inside existing speech '
        '(act + ignoring, acti + vating), the more confidently it gets swallowed.</p>'
        '<p>That is the catch-22 of coining out loud. Recognition learns a word once enough '
        'people have used it; people use it once they have seen it written down. Every new '
        'word\'s first spoken uses are mistranscribed, which is why the original written form, '
        'the <i>proposed</i> field on every page here, matters.</p>'
        '<h2>Search engines do it too</h2>'
        '<p>The same prior works in search. Asked for "heybrofication" in quotes, Google answered '
        'with results for <i>eutrophication</i>. By sound it is a near miss: eu·tro·phi·CA·tion and '
        'hey·bro·fi·CA·tion share the rhythm, the stress and the last three syllables, and ph and f '
        'are the same sound. By meaning it is as far away as a word can get: eutrophication is what happens when a body of water '
        'chokes on algae after fertiliser runoff. The coincidence that makes it better: '
        '<a href="../../heybrofication/">heybrofication</a> was coined during a project on regenerative '
        'agriculture, a field that has to worry about eutrophication.</p>'
        '<figure><img src="google-eutrophication.png" alt="Google search for &quot;heybrofication&quot; in quotes. '
        'Google: These are results for &quot;eutrophication&quot;. Search instead for &quot;heybrofication&quot;." '
        'loading="lazy"><figcaption>Google, 18 December 2026. Unedited.</figcaption></figure>'
        '<p>A search engine can be overruled with one click. Dictation cannot, which is why the '
        'spoken problem is the harder one.</p>'
        '<h2>What helps</h2>'
        '<p class="field"><b>Type the coinage</b><span>Dictate the sentence, type the word. Slower, '
        'but the first written form is the one that gets recorded.</span></p>'
        '<p class="field"><b>Teach the dictionary</b><span>Most dictation tools accept a custom '
        'vocabulary or personal dictionary. Add each word once you settle its spelling.</span></p>'
        '<p class="field"><b>Trust the reader</b><span>A language model reading the transcript '
        'can often recover the intended word from context. Check that it did before it lands in '
        'anything permanent.</span></p>'
        '<h2>How strong the evidence is</h2>'
        '<p>Four out of four is a consistent demonstration, not a measurement: one speaker, one '
        'dictation tool, two days. Some newer systems spell unfamiliar words phonetically '
        'and would do better. Tallies from other wordshapers, with the tool named, are welcome. '
        f'<a href="{REPO}/issues/new?title=Dictation:+">Report one →</a></p>')
    return page("A wordshaper's first-world problem — Wordshaping",
                "Why speech-to-text turns newly coined words back into old phrases: actineutral "
                "heard as acting neutral, actignoring as act ignoring, actihating as activating.",
                f"{site}/field-notes/first-world-problem/", body, 2)


def main():
    d = json.loads((ROOT / "words.json").read_text())
    site = d["site"]["url"].rstrip("/")
    author = d["author"]

    shutil.rmtree(ROOT / "w", ignore_errors=True)

    urls = [f"{site}/", f"{site}/leaderboard/"]
    missing = []
    for w in d["words"]:
        out = ROOT / w["slug"]
        out.mkdir(exist_ok=True)
        (out / "index.html").write_text(word_page(w, site, d))
        urls.append(f'{site}/{w["slug"]}/')
        # Images live beside their page, at /<slug>/<file>, and are never generated.
        for old in w.get("was", []):
            o = ROOT / old
            o.mkdir(exist_ok=True)
            (o / "index.html").write_text(moved_page(old, w, site))

        im = w.get("image")
        if im:
            f = im["file"]
            where = ROOT / f.lstrip("/") if f.startswith("/") else out / f
            if not where.exists():
                missing.append(f)

    (ROOT / "index.html").write_text(lexicon_page(d, site, author))
    lb = ROOT / "leaderboard"
    lb.mkdir(exist_ok=True)
    (lb / "index.html").write_text(leaderboard_page(d, site))
    wp = ROOT / "wanted"
    wp.mkdir(exist_ok=True)
    (wp / "index.html").write_text(wanted_page(d, site))
    urls.insert(2, f"{site}/wanted/")
    fn = ROOT / "field-notes"
    (fn / "first-world-problem").mkdir(parents=True, exist_ok=True)
    (fn / "index.html").write_text(field_notes_page(site))
    (fn / "first-world-problem" / "index.html").write_text(dictation_page(site))
    urls += [f"{site}/field-notes/", f"{site}/field-notes/first-world-problem/"]
    old = ROOT / "first-world-problem"
    old.mkdir(exist_ok=True)
    (old / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Moved</title>'
        f'<link rel="canonical" href="{site}/field-notes/first-world-problem/">'
        '<meta http-equiv="refresh" content="0; url=../field-notes/first-world-problem/">'
        '<a href="../field-notes/first-world-problem/">Moved to field notes</a>')

    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site}/sitemap.xml\n")
    # CNAME is written only once DNS resolves — creating it early makes GitHub
    # redirect the working github.io URL to a domain that does not answer.
    #   dig +short wordshaping.org A   →   then: echo wordshaping.org > CNAME


    print(f"{len(d['words'])} word pages at /<slug>/  ·  lexicon  ·  leaderboard  ·  sitemap")
    wd = word_of_the_day(d["words"])
    if wd:
        print(f'word of the day: {wd["word"]} ({pretty(wd["wotd"])})')
    for m in missing:
        print(f"MISSING IMAGE: {m}")
    print(f"originals preserved: {sum(1 for w in d['words'] if w['proposed'] != w['word'])} "
          f"differ from their settled form")


if __name__ == "__main__":
    main()
