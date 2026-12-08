"""Reference rendering checks against the actual shared BibTeX records."""
import unittest

from bibliography import Bibliography
from curriculum import ROOT
from export_program_md import Source, export_ii


class BibliographyChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bib = Bibliography(ROOT)

    def test_real_reference_has_author_title_publisher_and_year(self):
        text = self.bib.reference('pallas2012sensors')
        for value in ('Pallas-Areny', 'Webster', 'Sensors and signal conditioning', 'John Wiley & Sons', '2012'):
            self.assertIn(value, text)
        self.assertNotIn(r'\&', text)
        self.assertNotIn('pallas2012sensors', text)

    def test_corporate_author_and_url_are_readable(self):
        text = self.bib.reference('iso26262')
        self.assertIn('International Organization for Standardization', text)
        self.assertIn('https://www.iso.org/standard/68383.html', text)
        self.assertNotIn(r'\url', text)
        self.assertNotIn('{', text)

    def test_missing_optional_publisher_is_not_invented(self):
        text = self.bib.reference('nasa2017')
        self.assertIn('Nasa systems engineering handbook', text)
        self.assertIn('2017', text)
        self.assertNotIn('Unknown', text)

    def test_course_order_and_actual_bibtex_provenance_are_preserved(self):
        src = Source(ROOT)
        text = src.references(['pallas2012sensors', 'ida2020sensors'])
        self.assertTrue(text.startswith('1. '))
        self.assertLess(text.index('Sensors and signal conditioning'), text.index('Sensors, actuators'))
        self.assertIn('inputs/bibliografias/bibIEE.bib', src.bib_used)

    def test_unknown_key_fails(self):
        with self.assertRaisesRegex(ValueError, 'Unknown bibliography key'):
            self.bib.reference('missing_book')

    def test_publication_links_and_series_are_included(self):
        text = self.bib.reference('NADCAP')
        self.assertIn('[https://p-r-i.org/nadcap/](https://p-r-i.org/nadcap/)', text)
        self.assertNotIn(r'\url', text)
        self.assertIn('ISO 8573', self.bib.reference('iso2010compressedair'))

    def test_program_contains_full_references_instead_of_keys(self):
        text = export_ii(Source(ROOT), 'EE0305')
        self.assertIn('Sensors, actuators, and their interfaces', text)
        self.assertIn('Handbook of Modern Sensors', text)
        self.assertNotIn('ida2020sensors', text)


if __name__ == '__main__':
    unittest.main()
