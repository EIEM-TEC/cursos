# EE5003 bibliography corrections

Corrected two bibliographic records using publisher evidence. Kept stable BibTeX
keys to avoid breaking references; their year-like key suffixes are identifiers,
not the publication dates rendered in the program.

| Key | Verified data |
| --- | --- |
| capehart2020guide | Capehart, Turner and Kennedy; Guide to Energy Management; eighth edition; 2016; River Publishers; print ISBN 9781498759335 |
| thumann2020handbook | Albert Thumann, Terry Niehus and William J. Younger; Handbook of Energy Audits; ninth edition; 2012; River Publishers; print ISBN 9781466561625 |

Sources: [Guide publisher record](https://www.riverpublishers.com/book_details.php?book_id=890)
and [Audits publisher record](https://www.riverpublishers.com/book_details.php?book_id=864).
The latter lists availability in November 2012; that year follows the publisher's
record. The former lists March 2016. Both print ISBN checksums are valid.

The third entry, hohenthal2021footprint, could not be verified by exact title,
author/title or ISBN searches. The user explicitly instructed removing it from
EE5003. Removed its selection and its unused BibTeX record; a copy of the old
record is preserved in verification.json. No replacement book was invented.
Search failure is not proof that no such work exists.

Regenerated EE5003 PDF and Markdown from JSON using the local profes directory.
All seven pages rendered with Poppler and visually reviewed. All objectives and
methodology entries remain present in both formats; verified author names and
ISBNs appear and the removed entry and invalid ISBNs do not. Six references remain.
No Biber warnings, undefined citations, missing characters, blank pages or text
outside page bounds. Markdown freshness and curriculum validation passed, as did
the existing bibliography tests. The two historical saber links remain pending.

The three edited records were referenced only by EE5003. Other PDFs were not
rebuilt. All 81 Markdown exports were refreshed so their provenance comments
record the current shared bibliography hash; their selected reference content
did not change. The complete Markdown freshness check then passed.

No course objectives, methodology, evaluation or faculty assignments changed.
The source correction and generated products are separate from institutional
approval and base synchronization. Publication follows the user's subsequent
instruction to push all accumulated changes.
