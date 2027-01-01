"""Local, dependency-free WSGI interface for the engineering calculator catalogue."""
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import parse_qs, urlencode
from wsgiref.simple_server import make_server

from calculator_catalog import BY_SLUG, CATEGORIES, find_calculators
from calculator_icons import icon

ASSETS = {
    "/style.css": ("text/css", "calculator_app.css"),
    "/toolbox.js": ("text/javascript", "calculator_app.js"),
    "/shaft.svg": ("image/svg+xml", "shaft.svg"),
}
MAX_FORM = 4096


def e(value):
    return escape(str(value), quote=True)


def filters(query, category):
    params = {key: value for key, value in (("q", query), ("category", category)) if value}
    return "?" + e(urlencode(params)) if params else ""


def search(query="", category=""):
    return f"""<form role="search" action="/" id="search">
    <label class="sr" for="q">Search calculators</label>{icon("search")}
    <input id="q" name="q" type="search" autocomplete="off" maxlength="200"
           value="{e(query)}" aria-keyshortcuts="/" placeholder="Search calculators, quantities or units…">
    <input type="hidden" name="category" value="{e(category)}">
    <kbd aria-hidden="true">/</kbd></form>"""


def layout(title, content, *, home=False):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | Engineering Toolbox</title>
<link rel="stylesheet" href="/style.css"><script defer src="/toolbox.js"></script>
</head><body><a class="skip" href="#main">Skip to content</a>
<header><div class="shell nav">
<a class="brand" href="/">{icon("logo")}Engineering Toolbox</a>
{"" if home else search()}
<details class="guide"><summary>{icon("help")}Quick guide</summary>
<div><strong>Finding a calculator</strong>
<p>Search by name, quantity or input unit. Choose a discipline to narrow the list.</p>
<p class="enhanced">Press <kbd>/</kbd> to focus search. In the library, use ↑ and ↓ to move through results, Enter to open and Esc to clear the search.</p>
<strong>Using a calculator</strong>
<p>Replace the example inputs in the units shown, then select Calculate. Reset example restores the original inputs. Check the assumptions before using a result.</p></div>
</details></div></header>
<main id="main">{content}</main>
<footer class="shell">{icon("info")}<span>Educational estimates only · Verify assumptions and units before use · Not certified engineering design software</span></footer>
</body></html>"""


def discipline_nav(query, category, counts):
    links = []
    for name in ("", *CATEGORIES):
        count = counts[name]
        current = ' aria-current="true"' if category == name else ""
        links.append(f'<a href="/{filters(query, name)}"{current}>{icon(name or "grid")}'
                     f'{e(name or "All disciplines")}<span>{count}</span></a>')
    return f"""<nav aria-label="Disciplines"><h2>Disciplines</h2>
    <button id="toggle" type="button" aria-expanded="false" aria-controls="disciplines">
    {icon("filter")}{e(category or "All disciplines")}{icon("down")}</button>
    <div id="disciplines">{"".join(links)}</div></nav>"""


def result_link(c, suffix):
    return f"""<li><a class="entry" href="/calculator/{e(c.slug)}{suffix}">
    <span class="symbol">{icon(c.slug)}</span>
    <span class="description"><strong>{e(c.title)}</strong>{e(c.summary)}
    <span class="equation">{e(c.formula)}</span></span>
    <span class="topic">{e(c.category)}<span>{e(c.topic)}</span></span>
    {icon("arrow")}</a></li>"""


def catalogue(query, category):
    found = find_calculators(query)
    counts = Counter(c.category for c in found)
    counts[""] = len(found)
    matches = [c for c in found if not category or c.category == category]
    suffix = filters(query, category)
    count = len(matches)
    heading = f'{count} {"calculator" if count == 1 else "calculators"}'
    if query.strip():
        heading = f'{count} {"result" if count == 1 else "results"} for “{e(query)}”'
    rows = "".join(result_link(c, suffix) for c in matches)
    if not rows:
        broaden = ""
        if category and found:
            broaden = f'<a href="/{filters(query, "")}">Search all disciplines</a>'
        rows = f"""<li class="empty">{icon("search")}<h3>No matching calculators</h3>
        <p>Try a shorter term, a unit like rpm or a quantity like stress.</p>
        {broaden}<a href="/">Clear all filters</a></li>"""
    examples = " ".join(f'<a href="/?q={q}">{q}</a>' for q in ("Reynolds", "torque", "pump", "heat", "stress"))
    return layout("Library", f"""<div class="hero"><div class="shell">
    <h1>Calculator library</h1>{search(query, category)}
    <div class="examples">Try {examples}</div></div></div>
    <div class="shell library">{discipline_nav(query, category, counts)}
    <section aria-label="Calculator results">
    <div class="toolbar"><h2 id="count" aria-live="polite" aria-atomic="true">{heading}</h2>
    <label class="switch enhanced"><input type="checkbox" id="formulas">Show formulas</label></div>
    <ul id="matches">{rows}</ul></section></div>""", home=True)


def calculator_page(c, values, results=None, error=None, *, suffix=""):
    example = results is None and error is None
    if example:
        results = c.calculate(c.example())
    url = f"/calculator/{e(c.slug)}{suffix}"
    fields = "".join(
        f'<label for="{e(f.key)}">{e(f.label)}'
        f'<span class="field"><input id="{e(f.key)}" type="number" step="any" required '
        f'name="{e(f.key)}" value="{e(values.get(f.key, ""))}"><span>{e(f.unit)}</span></span></label>'
        for f in c.fields)
    rows = "".join(
        f'<div class="result"><dt>{e(r.label)}</dt><dd>'
        f'{e(format(r.value, ".8g") if isinstance(r.value, (float, int)) else r.value)}'
        f' <small>{e(r.unit)}</small></dd></div>' for r in results or [])
    output = (f'<dl>{rows}</dl>' if rows else
              '<p>Check the highlighted input message.</p>')
    alert = (f'<p class="error" role="alert" tabindex="-1" {"" if error else "hidden"}>'
             f'{e(error or "")}</p>')
    return layout(c.title, f"""<div class="shell detail">
    <a class="back" href="/{suffix}">{icon("back")}{"Back to results" if suffix else "All calculators"}</a>
    <div class="title"><span class="symbol">{icon(c.slug)}</span>
    <div><span>{e(c.category)} / {e(c.topic)}</span><h1>{e(c.title)}</h1></div></div>
    <p>{e(c.summary)}</p>
    <div class="workspace"><section class="panel"><h2>{icon("filter")}Inputs</h2>
    <p>Example values are pre-filled. Use the units shown.</p>
    {alert}<form method="post" action="{url}" id="inputs">{fields}
    <div class="actions"><button type="submit">Calculate {icon("forward")}</button>
    <a href="{url}">{icon("reset")}Reset example</a></div></form></section>
    <div><section class="panel results" aria-labelledby="results" tabindex="-1" data-state="{"example" if example else "submitted"}">
    <h2 id="results">{icon("chart")}Results</h2>
    <div aria-live="polite" aria-atomic="true"><div id="output">{output}</div>
    <p hidden id="stale"></p></div></section>
    <section class="panel notes"><h2>Formula</h2><div class="formula">{e(c.formula)}</div>
    <h3>Assumptions and limits</h3><p>{e(c.assumptions)}</p></section></div>
    </div></div>""")


def respond(start_response, status, content, kind="text/html; charset=utf-8"):
    body = content.encode("utf-8")
    start_response(status, [("Content-Type", kind), ("Content-Length", str(len(body))),
        ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"),
        ("Content-Security-Policy", "default-src 'none'; style-src 'self'; img-src 'self'; script-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")])
    return [body]


def application(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO", "/")
    if method not in ("GET", "POST"):
        return respond(start_response, "405 Method Not Allowed", layout("Error", "<h1>Method not allowed</h1>"))
    if method == "GET" and path in ASSETS:
        mime, filename = ASSETS[path]
        content = Path(__file__).with_name(filename).read_text(encoding="utf-8")
        return respond(start_response, "200 OK", content, mime + "; charset=utf-8")
    if path == "/" or path.startswith("/calculator/"):
        try:
            raw = environ.get("QUERY_STRING", "")
            if len(raw) > MAX_FORM:
                raise ValueError("Query too long.")
            params = parse_qs(raw, max_num_fields=8)
        except ValueError:
            return respond(start_response, "400 Bad Request", layout("Error", "<h1>Invalid search</h1>"))
        query = params.get("q", [""])[0]
        category = params.get("category", [""])[0]
        if category not in CATEGORIES:
            category = ""
        if method == "GET" and path == "/":
            return respond(start_response, "200 OK", catalogue(query, category))
    c = BY_SLUG.get(path.removeprefix("/calculator/")) if path.startswith("/calculator/") else None
    if c is None:
        return respond(start_response, "404 Not Found", layout("Not found", '<h1>Calculator not found</h1><a href="/">Return to catalogue</a>'))
    suffix = filters(query, category)
    if method == "GET":
        return respond(start_response, "200 OK", calculator_page(c, c.example(), suffix=suffix))
    values = {}
    try:
        length = int(environ.get("CONTENT_LENGTH", "0") or "0")
        if not 0 <= length <= MAX_FORM:
            raise ValueError("Input is too large.")
        if environ.get("CONTENT_TYPE", "").split(";")[0] != "application/x-www-form-urlencoded":
            raise ValueError("Invalid form format.")
        raw = environ["wsgi.input"].read(length).decode("utf-8")
        params = parse_qs(raw, keep_blank_values=True, max_num_fields=16)
        if any(len(v) != 1 for v in params.values()):
            raise ValueError("Provide one value for each input.")
        values = {k: v[0] for k, v in params.items()}
        results = c.calculate(values)
    except (ValueError, UnicodeError, OverflowError) as exc:
        return respond(start_response, "400 Bad Request", calculator_page(c, values, error=str(exc), suffix=suffix))
    return respond(start_response, "200 OK", calculator_page(c, values, results=results, suffix=suffix))


if __name__ == "__main__":
    # Local development only; use a reviewed production WSGI deployment for hosting.
    with make_server("127.0.0.1", 8000, application) as server:
        print("Engineering Toolbox: http://127.0.0.1:8000 (Ctrl+C to stop)", flush=True)
        server.serve_forever()
