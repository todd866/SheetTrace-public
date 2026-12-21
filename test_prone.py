import unittest

from findings.checks.prone import ROWS, analyze


class Prone(unittest.TestCase):
    def test_figure(self):
        self.assertEqual([sum(x) for x in zip(*ROWS.values())], [292, 1187, 341, 1137])
        d = analyze()
        self.assertEqual([round(x, 2) for x in d.pop("overall")], [.77, .63, .93])
        self.assertEqual([round(x[-1], 2) for x in d.values()], [.36, .42, .69])

    def test_separate_changes(self):
        self.assertEqual(analyze(move=True)["overall"], analyze()["overall"])
        self.assertEqual(analyze(True)["long vs short"][1], analyze()["long vs short"][1])
        self.assertEqual(analyze(True, True)["long vs short"][1][0], 1.3128)
        self.assertEqual(analyze(omit=True)["overall"][0], .7484)

    def test_all_ventilation_splits(self):
        from findings.checks.prone import bounds
        d = bounds()
        self.assertEqual(d["overall"], [.7396, .7643])
        self.assertEqual(d["upper95"], [.9033, .9328])
        self.assertEqual(d["shorter_OR"], [.5282, 4.7131])
        self.assertEqual(d["duration_p"], [.0476, .9971])
        below = [(a, c) for a in range(7) for c in range(6)
                 if analyze(move=True, invasive=(a, c))["long vs short"][2] < .05]
        self.assertEqual(below, [(6, 1)])
