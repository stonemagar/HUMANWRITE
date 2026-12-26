import unittest
from tools.validate import validate

class LiteralTests(unittest.TestCase):
    def test_required_found(self):
        self.assertEqual(validate({"required_literals":["1 hour"]}, "1 hour")["status"], "PASS")
    def test_required_missing(self):
        self.assertEqual(validate({"required_literals":["1 hour"]}, "4 hours")["status"], "FAIL")
    def test_forbidden(self):
        self.assertEqual(validate({"forbidden_literals":["TODO"]}, "TODO")["status"], "FAIL")
    def test_count_bounds(self):
        self.assertEqual(validate({"min_words":2,"max_words":2}, "two words")["status"], "PASS")
        self.assertEqual(validate({"max_words":1}, "two words")["status"], "FAIL")
    def test_exact(self):
        self.assertEqual(validate({"exact_text":"Original.\n"}, "Original.\n")["status"], "PASS")
        self.assertEqual(validate({"exact_text":"Original.\n"}, "Original.")["status"], "FAIL")
    def test_empty_contract_rejected(self):
        with self.assertRaises(ValueError): validate({}, "anything")
    def test_invalid_contract_rejected(self):
        for contract in ({"unknown":1}, {"min_words":True}, {"min_words":3,"max_words":2}, {"required_literals":[""]}):
            with self.subTest(contract=contract), self.assertRaises(ValueError): validate(contract, "text")
    def test_literal_only_limit(self):
        report = validate({"required_literals":["1 hour","4 hours"]}, "Database: 4 hours. Order service: 1 hour.")
        self.assertEqual(report["status"], "PASS")
        self.assertIn("claim relationships", report["limitations"])

if __name__ == "__main__":
    unittest.main()
