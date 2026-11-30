#!/usr/bin/env python3
"""Build the five world hub pages (worlds/<slug>.html) from pick-a-game.html.

Usage: python3 tools/build_worlds.py   (run from the repo root)

The library page is the template: same nav, hero, cards, footer and scripts.
Each hub keeps only its own games, drops the filter form, and adds its own
copy, breadcrumb and structured data. Re-run after changing pick-a-game.html.
Edit hub copy in WORLDS below, not in the generated files.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://flowkidz.com"

WORLDS = [
    {
        "slug": "design", "world": "Design",
        "h1": ("design games", "for kids"),
        "title": "Free Design Games for Kids | Flowkidz",
        "meta": "Free design games for kids: mix colors in Color Chaos and pair fonts in Font Friends. 3 to 4 minutes each, ages 6 to 12. No ads, no signup.",
        "sub": "Learn how designers pick colors and fonts, one short game at a time.",
        "intro": [
            "Design is about choices: which colors go together, which font fits a headline, what makes something easy to read. Kids make these choices every time they draw a poster or build a slide, usually by guessing.",
            "The two games in the Design world turn those guesses into simple rules kids can see working. Each one takes 3 to 4 minutes and plays in the browser.",
        ],
        "skills": [
            "Warm and cool colors, and how mixing changes a color",
            "Contrast: why some colors are easy to read together and some are not",
            "Font pairing: a bold headline font and a calm, readable body font",
        ],
        "prompts": [
            "Find a poster or cereal box at home. Which colors did the designer pick, and why?",
            "Which font would you use for a birthday invitation, and which for a science report?",
        ],
        "faq": [
            ("Do kids need drawing skills?", "No. The games are about choosing, not drawing. Kids tap and drag, and the game shows what changes."),
            ("Which game should younger kids start with?", "Color Chaos is made for ages 6 to 8. Font Friends suits ages 9 to 12, since it needs some reading."),
        ],
    },
    {
        "slug": "websites", "world": "Websites",
        "h1": ("website games", "for kids"),
        "title": "Website Design Games for Kids | Flowkidz",
        "meta": "Free web design games for kids: fix a broken homepage and build buttons people can tap. 3 to 4 minutes each, ages 6 to 12. No ads, no signup.",
        "sub": "See how websites are put together, and what makes them easy to use.",
        "intro": [
            "Kids use websites every day, but rarely think about why some are easy and some are confusing. Someone decided what goes at the top of the page, how big the buttons are and what they say.",
            "The Websites world lets kids make those decisions themselves. Each game takes 3 to 4 minutes, with no coding needed.",
        ],
        "skills": [
            "Page layout: what goes at the top, and what matters most",
            "Visual hierarchy: how people's eyes move through a page",
            "Good buttons: clear words, strong contrast and a size that's easy to tap",
        ],
        "prompts": [
            "Open a website you use often. What's the first thing you notice? Was that on purpose?",
            "Find a button that's hard to read or tap. How would you fix it?",
        ],
        "faq": [
            ("Do kids need to know how to code?", "No. These games are about how a page is laid out and used, not about writing code. For coding, try the Code world."),
            ("Which game should younger kids start with?", "Button Builder is made for ages 6 to 8. Fix the Website suits ages 9 to 12."),
        ],
    },
    {
        "slug": "ai", "world": "AI",
        "h1": ("ai games", "for kids"),
        "title": "Free AI Games for Kids | Flowkidz",
        "meta": "Free AI games for kids: teach a robot with clear instructions and see how AI learns from examples. 3 to 4 minutes each, ages 6 to 12. No ads, no signup.",
        "sub": "Find out how AI learns, and why clear instructions matter.",
        "intro": [
            "AI is already part of kids' lives, in voice assistants, recommendations and chatbots. The useful question isn't whether it's magic, but how it works and where it goes wrong.",
            "The two games in the AI world show both sides: AI learns from examples, so bad examples give bad answers, and it follows your words exactly, so clear instructions get better results.",
            "There's no real chatbot in these games. Nothing kids type or choose is sent anywhere.",
        ],
        "skills": [
            "AI learns from labeled examples, and wrong labels lead to wrong answers",
            "Prompting: an AI does exactly what you say, not what you meant",
            "Checking AI results instead of trusting them straight away",
        ],
        "prompts": [
            "If you taught a robot what a cat is using only photos of orange cats, what mistake might it make?",
            "Describe a sandwich so exactly that a robot could make it. What did you forget?",
        ],
        "faq": [
            ("Do kids talk to a real AI?", "No. Both games use made-up, built-in examples. Nothing kids type is sent to an AI service or stored."),
            ("Which game should younger kids start with?", "Sort the Bots is made for ages 6 to 8. Teach the Robot suits ages 9 to 12."),
        ],
    },
    {
        "slug": "code", "world": "Code",
        "h1": ("coding games", "for kids"),
        "title": "Free Coding Games for Kids | Flowkidz",
        "meta": "Free coding games for kids: hunt bugs in code and turn repeated steps into loops. 3 to 5 minutes each, ages 9 to 12. No ads, no signup.",
        "sub": "Two big coding ideas, debugging and loops, in a few minutes each.",
        "intro": [
            "Coding isn't only about typing. Two ideas sit underneath almost every program: finding out why something breaks, and not repeating yourself.",
            "The Code world teaches exactly those two ideas. No coding experience is needed, and each game takes 3 to 5 minutes.",
        ],
        "skills": [
            "Debugging: test the code, find the line that breaks and fix it",
            "Loops: repeat a step with one instruction instead of writing it again and again",
            "Thinking step by step, like a computer does",
        ],
        "prompts": [
            "Write the steps for brushing your teeth. Which steps repeat? How would you write them as a loop?",
            "When something you made doesn't work, how do you find out what went wrong?",
        ],
        "faq": [
            ("Do kids need coding experience?", "No. Both games start from zero and explain each idea as kids play."),
            ("What age are the coding games for?", "Both are made for ages 9 to 12. Younger kids can play with an adult reading along."),
        ],
    },
    {
        "slug": "internet", "world": "Internet",
        "h1": ("internet safety", "games"),
        "title": "Internet Safety Games for Kids | Flowkidz",
        "meta": "Free internet safety games for kids: build strong passwords and spot fake news. 2 to 4 minutes each, ages 9 to 12. No ads, no signup.",
        "sub": "Practice staying safe online: strong passwords and spotting fakes.",
        "intro": [
            "Staying safe online is a skill, and like any skill it gets better with practice. Talking about it helps, but trying it out sticks.",
            "The Internet world gives kids a safe place to practice two of the most useful habits: making strong passwords and checking a story before believing or sharing it.",
        ],
        "skills": [
            "Long passphrases beat short passwords",
            "Never reuse or share a password",
            "Checking headlines, photos and quotes before believing or sharing them",
        ],
        "prompts": [
            "What makes a password hard to guess? Make one up together, then don't use it anywhere real.",
            "You see a surprising headline. What three things could you check before sharing it?",
        ],
        "faq": [
            ("Do kids type real passwords?", "No, and they shouldn't. Password Power uses made-up examples, and nothing typed leaves the device."),
            ("What age are the internet safety games for?", "Both are made for ages 9 to 12. Spot the Fake involves reading short news stories."),
        ],
    },
]

SOON = {  # coming-soon games per world (pick-a-game "more" section)
    "Design": 2, "Websites": 2, "AI": 1, "Code": 1, "Internet": 2,
}


def die(msg):
    sys.exit(f"build_worlds: {msg}")


def sub1(pattern, repl, s, flags=0):
    out, n = re.subn(pattern, repl, s, count=1, flags=flags)
    if n != 1:
        die(f"pattern not found: {pattern[:70]}")
    return out


def field(item, name):
    m = re.search(r'fs-list-field="%s"[^>]*>([^<]*)<' % name, item)
    return html.unescape(m.group(1)) if m else ""


def esc(t):
    return html.escape(t, quote=True)


def build(w, tpl):
    s = tpl
    url = f"{SITE}/worlds/{w['slug']}"
    world = w["world"]

    # --- games: keep only this world's cards
    start = s.index('<div class="games_list w-dyn-items"')
    start = s.index(">", start) + 1
    items = re.findall(r'<div class="games_item w-dyn-item".*?href="/games/[^"]+"></a></div></div>', s[start:], re.S)
    if len(items) != 10:
        die(f"expected 10 game cards, found {len(items)}")
    end = s.index(items[-1], start) + len(items[-1])
    mine = [i for i in items if field(i, "world") == world]
    if not mine:
        die(f"no games for {world}")
    s = s[:start] + "".join(mine) + s[end:]
    games = [{
        "name": field(i, "name"), "learn": field(i, "learn"), "age": field(i, "age"),
        "min": int(field(i, "duration")), "href": re.search(r'href="(/games/[^"]+)"', i).group(1),
    } for i in mine]
    ages = sorted({int(x) for g in games for x in g["age"].split("-")})
    mins = sorted(g["min"] for g in games)
    age_txt = f"{ages[0]}–{ages[-1]}"
    min_txt = f"{mins[0]}–{mins[-1]}" if mins[0] != mins[-1] else str(mins[0])

    # --- drop the filter form (hubs are already one world)
    a = s.index('<div class="featured_filters-wrap w-form">')
    b = s.index('<div class="games_wrap">', a)
    s = s[:a] + s[b:]

    # --- head
    t, d = esc(w["title"]), esc(w["meta"])
    s = sub1(r"<title>[^<]*</title>", f"<title>{t}</title>", s)
    s = sub1(r'<meta content="[^"]*" name="description"/>', f'<meta content="{d}" name="description"/>', s)
    for p in ('property="og:title"', 'name="twitter:title"'):
        s = sub1(r'<meta content="[^"]*" %s/>' % p, f'<meta content="{t}" {p}/>', s)
    for p in ('property="og:description"', 'name="twitter:description"'):
        s = sub1(r'<meta content="[^"]*" %s/>' % p, f'<meta content="{d}" {p}/>', s)
    s = sub1(r'<meta content="https://flowkidz.com/pick-a-game" property="og:url"/>', f'<meta content="{url}" property="og:url"/>', s)
    s = sub1(r'<link href="https://flowkidz.com/pick-a-game" rel="canonical"/>', f'<link href="{url}" rel="canonical"/>', s)

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": f"{url}#webpage", "url": url, "name": w["title"].split(" | ")[0],
         "description": w["meta"], "inLanguage": "en", "isPartOf": {"@id": f"{SITE}/#website"},
         "breadcrumb": {"@id": f"{url}#breadcrumb"}, "mainEntity": {"@id": f"{url}#games"}},
        {"@type": "BreadcrumbList", "@id": f"{url}#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Pick a game", "item": f"{SITE}/pick-a-game"},
            {"@type": "ListItem", "position": 3, "name": f"{world} games", "item": url}]},
        {"@type": "ItemList", "@id": f"{url}#games", "numberOfItems": len(games), "itemListElement": [
            {"@type": "ListItem", "position": n + 1, "name": g["name"], "url": SITE + g["href"]}
            for n, g in enumerate(games)]},
    ]}
    a = s.index('<script type="application/ld+json">')
    b = s.index("</script>", a)
    if "pick-a-game#webpage" not in s[a:b]:
        die("first JSON-LD block is not the library CollectionPage")
    s = s[:a] + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + s[b:]

    # --- hero
    l1, l2 = (esc(x) for x in w["h1"])
    s = sub1(r'<h1 class="hero_heading" id=""><span>pick a</span><span class="hero_heading-make">game</span>',
             f'<h1 class="hero_heading" id=""><span>{l1}</span><span class="hero_heading-make">{l2}</span>', s)
    s = sub1(r'<div class="hero_subtext">[^<]*</div>', f'<div class="hero_subtext">{esc(w["sub"])}</div>', s)
    s = sub1(r"<div>10 games</div>", f"<div>{len(games)} games</div>", s)
    s = sub1(r"<div>5 worlds</div>", f"<div>Ages {age_txt}</div>", s)
    s = sub1(r"<div>2-5 min each</div>", f"<div>{min_txt} min each</div>", s)

    # --- breadcrumb above the cards
    crumb = (f'<nav aria-label="Breadcrumb" class="hub_crumbs"><a href="/">Home</a><span aria-hidden="true">/</span>'
             f'<a href="/pick-a-game">Pick a game</a><span aria-hidden="true">/</span>'
             f'<span aria-current="page">{esc(world)} games</span></nav>')
    s = sub1(r'(<div class="featured_content">)', r"\1" + crumb, s)

    # --- coming-soon counts
    n_soon = SOON[world]
    s = sub1(r'<div class="heading-style-h2 is-small">8 more games soon</div>',
             f'<div class="heading-style-h2 is-small">{n_soon} more {esc(world)} game{"s" if n_soon > 1 else ""} soon</div>', s)
    more_a = s.index('<div class="more_grid w-dyn-items"')
    more_a = s.index(">", more_a) + 1
    cards = re.findall(r'<div class="more_card w-dyn-item" role="listitem">.*?</div></div></div></div>', s[more_a:], re.S)
    if len(cards) != 8:
        die(f"expected 8 coming-soon cards, found {len(cards)}")
    more_b = s.index(cards[-1], more_a) + len(cards[-1])
    keep = [c for c in cards if f'<div class="more_text">{world}</div>' in c]
    if len(keep) != n_soon:
        die(f"{world}: expected {n_soon} coming-soon cards, found {len(keep)}")
    s = s[:more_a] + "".join(keep) + s[more_b:]
    s = sub1(r'<h2 class="heading-style-h2" fd-h2="">8 more games on the way</h2>',
             f'<h2 class="heading-style-h2" fd-h2="">{n_soon} more {esc(world)} game{"s" if n_soon > 1 else ""} on the way</h2>', s)

    # --- hub copy, before the coming-soon section
    li = lambda xs: "".join(f"<li>{esc(x)}</li>" for x in xs)
    game_rows = "".join(
        f'<li><a href="{g["href"]}">{esc(g["name"])}</a>: {esc(g["learn"])}, ages {g["age"].replace("-", "–")}, {g["min"]} min</li>'
        for g in games)
    faq = "".join(f'<div class="game-info_q"><h3 class="game-info_q-title">{esc(q)}</h3><p class="game-info_a">{esc(a_)}</p></div>'
                  for q, a_ in w["faq"])
    others = "".join(f'<a class="hub_world" href="/worlds/{o["slug"]}">{esc(o["world"])}</a>'
                     for o in WORLDS if o is not w)
    copy = f'''<section class="section_hub">
<div class="game-info_card hub_card">
<div class="game-info_tag">{esc(world)} world</div>
<h2 class="game-info_title">What kids learn in the {esc(world)} world</h2>
{"".join(f'<p class="game-info_lead">{esc(p)}</p>' for p in w["intro"])}
<ul class="hub_list">{li(w["skills"])}</ul>
<h2 class="hub_h">The games</h2>
<ul class="hub_list">{game_rows}</ul>
<h2 class="hub_h">Talk about it</h2>
<p class="game-info_a">For parents and teachers: after a game, try one of these questions.</p>
<ul class="hub_list">{li(w["prompts"])}</ul>
<h2 class="hub_h">Questions</h2>
<div class="game-info_faq">{faq}<div class="game-info_q"><h3 class="game-info_q-title">Is it free?</h3><p class="game-info_a">Yes. Every Flowkidz game is free, with no ads, no account and nothing to download.</p></div></div>
<h2 class="hub_h">Explore other worlds</h2>
<div class="hub_worlds">{others}<a class="hub_world is-all" href="/pick-a-game">All games</a></div>
</div>
</section>
'''
    s = sub1(r'(<section class="section_more">)', lambda m: copy + m.group(1), s)

    style = '''<style>
.hub_crumbs{display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:1.5rem;font-family:"Nunito Sans",Arial,sans-serif;font-size:.9rem;font-weight:700;color:#5a596e}
.hub_crumbs a{color:#6440f2;text-decoration:underline}
.section_hub{padding:4rem 1.25rem}
.hub_card{max-width:52rem}
.hub_h{margin:2rem 0 .75rem;font-family:Chewy,Arial,sans-serif;font-size:1.75rem;font-weight:400;line-height:1.2;color:#17162e}
.hub_list{margin:0 0 1rem;padding-left:1.25rem;font-family:"Nunito Sans",Arial,sans-serif;font-size:1rem;line-height:1.6;color:#3d3b57}
.hub_list li{margin-bottom:.35rem}
.hub_list a,.hub_card .game-info_a a{color:#6440f2;font-weight:800;text-decoration:underline}
.hub_worlds{display:flex;flex-wrap:wrap;gap:8px}
.hub_world{padding:8px 16px;border-radius:100vw;background:#ece6ff;color:#4a2bd1;font-family:"Nunito Sans",Arial,sans-serif;font-weight:800;text-decoration:none}
.hub_world.is-all{background:#ffe9a8;color:#8a5a00}
.hub_world:hover,.hub_world:focus-visible{text-decoration:underline}
@media (max-width:767px){.section_hub{padding:2.5rem 1rem}.hub_h{font-size:1.5rem}}
</style>
'''
    s = sub1(r"(</head>)", lambda m: style + m.group(1), s)
    return s


def main():
    tpl = (ROOT / "pick-a-game.html").read_text()
    out = ROOT / "worlds"
    out.mkdir(exist_ok=True)
    for w in WORLDS:
        (out / f"{w['slug']}.html").write_text(build(w, tpl))
        print(f"worlds/{w['slug']}.html")


if __name__ == "__main__":
    main()
