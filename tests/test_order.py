from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
from findings.checks.eq_variance import PLOT, reconstruct


class OrderedProfiles(TestCase):
    def test_forest(self):
        rows,stats=reconstruct()
        self.assertEqual(rows,list(PLOT))
        self.assertEqual(stats,[.8930,.6566,1.1295,7.4024,.3149])

    def test_another_speech_file_is_refused(self):
        from findings.checks import speech_files
        with patch.object(speech_files, "urlopen", return_value=BytesIO(b"another file")), self.assertRaises(ValueError):
            speech_files.fetch(speech_files.FILES[0])
