# -*- coding: utf-8 -*-
"""Live tests against the real APIs. Skipped unless RR_LIVE=1 (they need internet and are slower).

    RR_LIVE=1 python -m unittest tests.test_live -v
"""
import os, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
LIVE = os.environ.get("RR_LIVE") == "1"

if LIVE:
    import net, oa, scholar

NO_KEY = ["openalex", "crossref", "europepmc", "pubmed", "core", "datacite", "zenodo", "jstage", "cinii", "inspire", "eric",
          "openaire", "doaj", "hal", "arxiv", "clinicaltrials"]
QUERY = {"jstage": "虚無主義", "cinii": "虚無主義", "inspire": "dark matter", "eric": "reading fluency",
         "clinicaltrials": "psilocybin depression", "arxiv": "transformer attention", "hal": "nihilisme", "doaj": "nihilism"}


@unittest.skipUnless(LIVE, "set RR_LIVE=1 to run live tests")
class TestLive(unittest.TestCase):
    def test_each_keyless_provider_answers(self):
        for name in NO_KEY:
            with self.subTest(provider=name):
                recs = scholar.PROVIDERS[name][0](QUERY.get(name, "predictive coding"), 2, {})
                self.assertGreaterEqual(len(recs), 1, name)
                self.assertTrue(recs[0]["title"], name)

    def test_retraction_flag(self):
        d, _ = net.get_json("https://api.openalex.org/works/https://doi.org/10.1016/S0140-6736(97)11096-0", {"select": "is_retracted"})
        self.assertTrue(d["is_retracted"])

    def test_open_access_full_text(self):
        r = oa.recover("10.1093/scan/nst032")
        self.assertGreater(len(r["text"]), 6000)
        self.assertIn("Europe PMC", r["via"])

    def test_biomedical_registries_answer(self):
        import biomed
        self.assertEqual(biomed.trial("NCT03429075")["enrolment"], 59)
        p = biomed.paper("10.1056/NEJMoa1200303")
        self.assertIn("retraction", [n["kind"] for n in p["notices"]])
        self.assertEqual(biomed.lookup("cite", "Nature|1993|365|611|Rauscher")[0]["pmid"], "8413624")
        self.assertIn("10.1016/j.cell.2021.06.021", [c["doi"] for c in biomed.preprint("10.1101/2020.12.31.424729")["candidates"]])
        self.assertTrue(biomed.drug("rofecoxib")["chembl"]["withdrawn"])
        self.assertGreater(biomed.variant("BRAF V600E", 5)["total"], 50)
        self.assertTrue(biomed.disease("narcolepsy", 5)["targets"])
        self.assertTrue(biomed.related("20855902", 5))

    def test_paywalled_without_open_copy_is_declared(self):
        r = oa.recover("10.1016/S0140-6736(97)11096-0")
        self.assertEqual(r["text"], "")
        self.assertTrue(r["attempts"])


if __name__ == "__main__":
    unittest.main()
