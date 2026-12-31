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
                    "wall-conduction": 0.1, "shaft-power": 62.8318530718}
        for slug, value in expected.items():
            with self.subTest(slug=slug):
                self.assertAlmostEqual(BY_SLUG[slug].calculate(BY_SLUG[slug].example())[0].value, value)

    def test_search_and_category(self):
        self.assertEqual([c.slug for c in find_calculators("reynolds")], ["pipe-flow"])
        self.assertEqual(len(find_calculators(category="Thermal engineering")), 3)
        self.assertFalse(find_calculators("not-a-real-calculator"))

    def test_search_vocabulary_and_ranking(self):
        for query, expected in {
            "torque": "shaft-power", "  rEyNoLdS  ": "pipe-flow", "pump": "hydraulic-power",
            "heat": "sensible-heat", "stress": "axial-deformation", "wall heat": "wall-conduction",
            "Re": "pipe-flow", "pipe-flo": "pipe-flow", "m3/s": "pipe-flow",
            "gas law": "ideal-gas", "Archimedes": "buoyancy", "rotat pow": "shaft-power",
        }.items():
            with self.subTest(query=query):
                self.assertEqual(find_calculators(query)[0].slug, expected)
        self.assertEqual([c.slug for c in find_calculators("heat")],
                         ["sensible-heat", "wall-conduction"])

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
