import io
import unittest
from urllib.parse import urlencode
from calculator_catalog import CATALOG, BY_SLUG, find_calculators
from calculator_app import application


class CatalogueTests(unittest.TestCase):
    def test_unique_slugs_and_examples(self):
        self.assertEqual(len(CATALOG), len(BY_SLUG))
        for c in CATALOG:
            with self.subTest(calculator=c.slug):
                self.assertTrue(c.formula and c.assumptions)
                self.assertTrue(c.calculate(c.example()))

    def test_reference_results(self):
        expected = {"hydraulic-power": 1, "pipe-flow": 0.5092958179,
                    "sensible-heat": 836000, "buoyancy": 100,
                    "axial-deformation": 10, "ideal-gas": 0.024943387854,
                    "wall-conduction": 0.1, "shaft-power": 62.8318530718, "hydrostatic-pressure": 19.6133, "thermal-expansion": 0.0012, "stream-energy-balance": 80000, "spring-energy": -20}
        for slug, value in expected.items():
            with self.subTest(slug=slug):
                self.assertAlmostEqual(BY_SLUG[slug].calculate(BY_SLUG[slug].example())[0].value, value)

    def test_search_and_category(self):
        self.assertEqual([c.slug for c in find_calculators("reynolds")], ["pipe-flow"])
        self.assertEqual(len(find_calculators(category="Thermal engineering")), 4)
        self.assertFalse(find_calculators("not-a-real-calculator"))

    def test_search_vocabulary_and_ranking(self):
        for query, expected in {
            "torque": "shaft-power", "  rEyNoLdS  ": "pipe-flow", "pump": "hydraulic-power",
            "heat": "sensible-heat", "stress": "axial-deformation", "wall heat": "wall-conduction",
            "Re": "pipe-flow", "pipe-flo": "pipe-flow", "m3/s": "pipe-flow",
            "water head": "hydrostatic-pressure", "thermal expansion": "thermal-expansion", "heat exchanger": "stream-energy-balance", "spring stiffness": "spring-energy", "gas law": "ideal-gas", "Archimedes": "buoyancy", "rotat pow": "shaft-power",
        }.items():
            with self.subTest(query=query):
                self.assertEqual(find_calculators(query)[0].slug, expected)
        self.assertEqual([c.slug for c in find_calculators("heat")],
                         ["sensible-heat", "stream-energy-balance", "wall-conduction"])

    def test_disciplines_and_search_intersect(self):
        self.assertEqual(len(find_calculators("power", "Fluid mechanics")), 1)
        self.assertFalse(find_calculators("torque", "Fluid mechanics"))
        self.assertFalse(find_calculators("pipe torque"))
        self.assertFalse(find_calculators("buckling"))  # excluded by the model
        self.assertFalse(find_calculators("???"))
        self.assertEqual(len(find_calculators("  ")), len(CATALOG))
        for c in CATALOG:
            self.assertTrue(c.topic and c.aliases)
            self.assertEqual(find_calculators(c.title, c.category)[0], c)

    def test_bad_inputs(self):
        c = BY_SLUG["hydraulic-power"]
        for value in ("nan", "inf", "", "-1", "not a number"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                c.calculate({**c.example(), "pressure": value})
        with self.assertRaises(ValueError):
            c.calculate({"pressure": "10"})


class WebTests(unittest.TestCase):
    def request(self, path, method="GET", params=None, query=""):
        payload = urlencode(params or {}).encode()
        env = {"PATH_INFO": path, "REQUEST_METHOD": method, "QUERY_STRING": query,
               "CONTENT_LENGTH": str(len(payload)), "CONTENT_TYPE": "application/x-www-form-urlencoded",
               "wsgi.input": io.BytesIO(payload)}
        status = []
        body = b"".join(application(env, lambda s, h: status.append(s))).decode()
        return status[0], body

    def test_catalogue(self):
        status, html = self.request("/")
        self.assertEqual(status, "200 OK")
        for c in CATALOG:
            self.assertIn(f"/calculator/{c.slug}", html)
        self.assertIn("Plane-wall conduction", html)

    def test_filter_and_empty_search(self):
        _, html = self.request("/", query="q=reynolds")
        self.assertIn("Circular pipe flow", html)
        self.assertNotIn("Hydrostatic buoyancy", html)
        _, html = self.request("/", query="q=absolutelynothing")
        self.assertIn("No matching calculators", html)

    def test_each_calculator_form_and_post(self):
        for c in CATALOG:
            with self.subTest(slug=c.slug):
                path = f"/calculator/{c.slug}"
                status, html = self.request(path)
                self.assertEqual(status, "200 OK")
                self.assertIn("Reset example", html)
                status, html = self.request(path, "POST", c.example())
                self.assertEqual(status, "200 OK")
                self.assertIn('class="result"', html)
                self.assertIn(c.calculate(c.example())[0].label, html)

    def test_invalid_form_keeps_input(self):
        c = BY_SLUG["hydraulic-power"]
        status, html = self.request("/calculator/hydraulic-power", "POST", {**c.example(), "efficiency": "2"})
        self.assertEqual(status, "400 Bad Request")
        self.assertIn("efficiency must be", html)
        self.assertIn('value="2"', html)

    def test_escape_search_and_unknown_path(self):
        _, html = self.request("/", query=urlencode({"q": "<script>"}))
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertEqual(self.request("/calculator/unknown")[0], "404 Not Found")

    def test_css(self):
        status, body = self.request("/style.css")
        self.assertEqual(status, "200 OK")
        self.assertIn("@media", body)

    def test_accessible_controls_and_caveats(self):
        _, html = self.request("/")
        self.assertIn('role="search"', html)
        self.assertIn('for="q"', html)
        self.assertIn('aria-live="polite"', html)
        self.assertIn('aria-controls="disciplines"', html)
        for c in CATALOG:
            with self.subTest(slug=c.slug):
                _, html = self.request("/calculator/" + c.slug)
                self.assertIn("Educational estimates only", html)
                self.assertIn(c.assumptions, html)
                self.assertIn('aria-labelledby="results"', html)
                for field in c.fields:
                    self.assertIn(f'for="{field.key}"', html)
                    self.assertIn(f'id="{field.key}"', html)
                    self.assertIn(f'<span>{field.unit}</span>', html)

    def test_search_context_survives_calculation(self):
        query = urlencode({"q": "pump", "category": "Fluid mechanics"})
        suffix = "?q=pump&amp;category=Fluid+mechanics"
        path = "/calculator/hydraulic-power"
        _, html = self.request("/", query=query)
        self.assertIn(f'href="{path}{suffix}"', html)
        self.assertNotIn('/calculator/pipe-flow', html)
        _, html = self.request(path, "POST", BY_SLUG["hydraulic-power"].example(), query)
        self.assertIn(f'href="/{suffix}"', html)
        self.assertIn(f'href="{path}{suffix}"', html)
        self.assertIn(f'action="{path}{suffix}"', html)

    def test_empty_discipline_offers_global_match(self):
        _, html = self.request("/", query="q=torque&category=Fluid+mechanics")
        self.assertIn('href="/?q=torque">Search all disciplines', html)
        self.assertIn('Clear all filters', html)

    def test_invalid_posts_and_query_limits(self):
        for params in ({"rpm": "nan", "torque": "0"}, {"rpm": "1"},
                       [("rpm", "1"), ("rpm", "2"), ("torque", "10")]):
            status, html = self.request("/calculator/shaft-power", "POST", params)
            self.assertEqual(status, "400 Bad Request")
            self.assertIn('role="alert"', html)
            self.assertNotIn('class="result"', html)
        for path in ("/", "/calculator/shaft-power"):
            self.assertEqual(self.request(path, query="q=" + "x" * 4097)[0], "400 Bad Request")

    def test_local_assets(self):
        for path in ("/toolbox.js", "/shaft.svg"):
            self.assertEqual(self.request(path)[0], "200 OK")
        self.assertEqual(self.request("/calculator_app.py")[0], "404 Not Found")

    def test_initial_results_use_validated_example(self):
        for c in CATALOG:
            with self.subTest(slug=c.slug):
                path = "/calculator/" + c.slug
                _, page = self.request(path)
                _, posted = self.request(path, "POST", c.example())
                self.assertIn('data-state="example"', page)
                self.assertIn('data-state="submitted"', posted)
                self.assertEqual(page.split('<dl>')[1].split('</dl>')[0],
                                 posted.split('<dl>')[1].split('</dl>')[0])

    def test_preview_error_never_displays_example_results(self):
        _, html = self.request("/calculator/shaft-power", "POST", {"rpm": "", "torque": "1"})
        self.assertIn("enter a number", html)
        self.assertNotIn("<dl>", html)
        self.assertIn('id="output"', html)

    def test_workspace_controls(self):
        _, html = self.request("/")
        self.assertIn('class="diagram"', html)
        self.assertIn('aria-label="List view"', html)
        for c in CATALOG:
            with self.subTest(slug=c.slug):
                self.assertIn(f'aria-label="Favorite {c.title}"', html)
                self.assertIn(f'data-slug="{c.slug}"', html)

    def test_diagram_fallback_for_new_calculators(self):
        from calculator_diagrams import drawing
        self.assertIn('aria-hidden="true"', drawing("unregistered-calculator"))
        self.assertIn('<svg', drawing("unregistered-calculator"))
