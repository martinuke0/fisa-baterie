import unittest
from fisa_baterie.core import run

class Tests(unittest.TestCase):
    def test_published_example(self):
        result = run({"kwh": 10, "project": 15000, "prosumer": True, "previous_funding": False, "chemistry": "lfp", "new_battery": True}, {"max_subsidy": 15000, "lei_per_kwh": 1500, "grant_share": 0.75, "min_kwh": 10})
        self.assertTrue(result["eligible"])
        self.assertEqual(result["subsidy"], 11250)
        self.assertEqual(result["points"], 55)

    def test_full_score(self):
        result = run({"kwh": 15, "project": 30000, "prosumer": True, "previous_funding": False, "chemistry": "lfp", "new_battery": True}, {"max_subsidy": 15000, "lei_per_kwh": 1500, "grant_share": 0.75, "min_kwh": 10})
        self.assertEqual(result["points"], 100)

if __name__ == '__main__':
    unittest.main()
