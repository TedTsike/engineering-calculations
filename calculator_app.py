"""Local, dependency-free WSGI interface for the engineering calculator catalogue."""
from html import escape
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from calculator_catalog import BY_SLUG, CATALOG, CATEGORIES, find_calculators

CSS = (Path(__file__).parent / "calculator_app.css").read_text(encoding="utf-8")
MAX_FORM = 4096


def e(value):
    return escape(str(value), quote=True)


def layout(title, content):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | Engineering Toolbox</title><link rel="stylesheet" href="/style.css">
</head><body><header><div class="shell nav"><a class="brand" href="/">ENG<span> / </span>TOOLBOX</a>
<span class="small">Engineering calculation workspace</span></div></header>
<main class="shell">{content}</main><footer class="shell">Educational estimates only · Verify assumptions and units before use · Not certified engineering design software</footer></body></html>"""


def catalogue(query, category):
    options = '<option value="">All disciplines</option>' + "".join(
        f'<option value="{e(c)}"{" selected" if category == c else ""}>{e(c)}</option>' for c in CATEGORIES)
    matches = find_calculators(query, category)
    cards = "".join(
        f'<a class="card" href="/calculator/{c.slug}"><span class="tag">{e(c.category)}</span>'
        f'<h2>{e(c.title)}</h2><p>{e(c.summary)}</p><span class="formula">{e(c.formula)}</span>'
        '<span class="open">Open calculator →</span></a>' for c in matches)
    return layout("Catalogue", f"""<section class="hero"><span class="eyebrow">ENGINEERING REFERENCE · {len(CATALOG)} CALCULATORS</span>
<h1>Find the right calculation.</h1><p>Choose a discipline, enter your values, and get transparent results with units, formulas and assumptions.</p>
</section><form class="filter" method="get" action="/"><label>Search
<input name="q" value="{e(query)}" placeholder="e.g. heat, Reynolds, torque"></label>
<label>Discipline<select name="category">{options}</select></label>
<button type="submit">Find</button><a class="secondary" href="/">Clear</a></form>
<div class="section-head"><h2>Calculator library</h2><span>{len(matches)} available</span></div>
<div class="grid">{cards or '<p>No matching calculators. Try a different search.</p>'}</div>""")


def calculator_page(c, values, results=None, error=None):
    fields = "".join(
        f'<label for="{e(field.key)}">{e(field.label)} <span class="unit">{e(field.unit)}</span>'
        f'<input id="{e(field.key)}" type="number" step="any" required name="{e(field.key)}" '
        f'value="{e(values.get(field.key, ""))}" inputmode="decimal"></label>'
        for field in c.fields)
    rows = "" if results is None else "".join(
        f'<div class="result"><span>{e(r.label)}</span><strong>'
        f'{e(format(r.value, ".8g") if isinstance(r.value, (float, int)) else r.value)}'
        f' <small>{e(r.unit)}</small></strong></div>' for r in results)
    result_panel = (f'<div class="results" aria-live="polite">{rows}</div>' if rows else
                    '<p class="muted">Enter values and calculate to see the result here.</p>')
    error_panel = f'<p class="error" role="alert">{e(error)}</p>' if error else ""
    return layout(c.title, f"""
<a class="back" href="/">← All calculators</a>
<section class="detail-head"><span class="tag">{e(c.category)}</span><h1>{e(c.title)}</h1><p>{e(c.summary)}</p></section>
<div class="workspace"><section class="panel"><h2>Inputs</h2><p class="muted">Example values are pre-filled. Replace them with your own.</p>
{error_panel}<form method="post" action="/calculator/{c.slug}"><div class="inputs">{fields}</div>
<div class="actions"><button type="submit">Calculate</button><a class="secondary" href="/calculator/{c.slug}">Reset example</a></div></form></section>
<section class="panel"><h2>Results</h2>{result_panel}<hr><h3>Formula</h3><div class="formula">{e(c.formula)}</div>
<h3>Assumptions and limits</h3><p>{e(c.assumptions)}</p></section></div>""")


def respond(start_response, status, content, kind="text/html; charset=utf-8"):
    body = content.encode("utf-8")
    start_response(status, [("Content-Type", kind), ("Content-Length", str(len(body))),
        ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"),
        ("Content-Security-Policy", "default-src 'none'; style-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")])
    return [body]


def application(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO", "/")
    if method not in ("GET", "POST"):
        return respond(start_response, "405 Method Not Allowed", layout("Error", "<h1>Method not allowed</h1>"))
    if method == "GET" and path == "/style.css":
        return respond(start_response, "200 OK", CSS, "text/css; charset=utf-8")
    if method == "GET" and path == "/":
        try:
            raw = environ.get("QUERY_STRING", "")
            if len(raw) > MAX_FORM:
                raise ValueError("Query too long.")
            params = parse_qs(raw, max_num_fields=8)
        except ValueError:
            return respond(start_response, "400 Bad Request", layout("Error", "<h1>Invalid search</h1>"))
        return respond(start_response, "200 OK", catalogue(params.get("q", [""])[0], params.get("category", [""])[0]))
    c = BY_SLUG.get(path.removeprefix("/calculator/")) if path.startswith("/calculator/") else None
    if c is None:
        return respond(start_response, "404 Not Found", layout("Not found", '<h1>Calculator not found</h1><a href="/">Return to catalogue</a>'))
    if method == "GET":
        return respond(start_response, "200 OK", calculator_page(c, c.example()))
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
        return respond(start_response, "400 Bad Request", calculator_page(c, values, error=str(exc)))
    return respond(start_response, "200 OK", calculator_page(c, values, results=results))


if __name__ == "__main__":
    # Local development only; use a reviewed production WSGI deployment for hosting.
    with make_server("127.0.0.1", 8000, application) as server:
        print("Engineering Toolbox: http://127.0.0.1:8000 (Ctrl+C to stop)", flush=True)
        server.serve_forever()
