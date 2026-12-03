import os
import unittest

import yaml

from depends_on_health import lint

FIXTURES = os.path.join(os.path.dirname(__file__), "..", "fixtures")


def load(name):
    with open(os.path.join(FIXTURES, name), encoding="utf-8") as handle:
        return yaml.safe_load(handle)


class LintTest(unittest.TestCase):
    def test_good_file_has_no_findings(self):
        self.assertEqual(lint(load("good.yaml")), [])

    def test_bad_file_reports_every_rule_once(self):
        rules = sorted(f.rule for f in lint(load("bad.yaml")))
        self.assertEqual(rules, ["DOH001", "DOH002", "DOH003", "DOH004"])

    def test_list_form_depends_on_is_short_form(self):
        doc = {"services": {
            "db": {"healthcheck": {"test": ["CMD", "true"]}},
            "api": {"depends_on": ["db"]},
        }}
        self.assertEqual([f.rule for f in lint(doc)], ["DOH003"])

    def test_test_none_counts_as_disabled(self):
        doc = {"services": {
            "db": {"healthcheck": {"test": ["NONE"]}},
            "api": {"depends_on": {"db": {"condition": "service_healthy"}}},
        }}
        self.assertEqual([f.rule for f in lint(doc)], ["DOH004"])

    def test_empty_document_is_clean(self):
        self.assertEqual(lint(None), [])


if __name__ == "__main__":
    unittest.main()
