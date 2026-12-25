# The databases of Word Atlas and the Word Atlas Reader

Written by `document_databases.py` on 2026-12-15. Do not edit: it is written afresh each time.

Every database file found under the two program folders, with its schema in `documentation/schemas/`.

| Database | Program | Size | Tables | What it holds | Written by | Schema |
|---|---|---:|---:|---|---|---|
| `word_atlas/atlas.db` | Word Atlas | 189.6 MB | 18 | The atlas itself: every count the pages are made from (words, books, chapters, neighbors, echoes, shadows, themes). | build_atlas.py | [atlas_schema.md](schemas/atlas_schema.md) |
| `word_atlas/atlas_source.db` | Word Atlas | 188.5 MB | 6 | Word Atlas's own Bible text: the King James with its Strong's tags and the translations free of copyright, taken once out of Bible Search Lite's bibles.db. | atlas_source.py make | [atlas_source_schema.md](schemas/atlas_source_schema.md) |
| `word_atlas/cross_references.db` | Word Atlas | 12.8 MB | 2 | The OpenBible cross references between verses. | openbible_import.py | [cross_references_schema.md](schemas/cross_references_schema.md) |
| `word_atlas/lxx.db` | Word Atlas | 184.7 MB | 6 | The original-language layer: the Septuagint, STEPBible's Greek New Testament (TAGNT) and Hebrew Old Testament (TAHOT), word by word, with the older word families. | build_lxx.py, build_gnt.py, build_tahot.py | [lxx_schema.md](schemas/lxx_schema.md) |
| `word_atlas/metadata.db` | Word Atlas | 2.6 MB | 19 | What is known about the books: their kind, dates, sections, named passages, sources.  Kept by hand through the program. | create_metadata_db.py, atlas_metadata.py | [metadata_schema.md](schemas/metadata_schema.md) |
| `word_atlas/renderings_cache.db` | Word Atlas | 19.2 MB | 3 | The learned pairings of each translation's words with the King James. | atlas_renderings.py align | [renderings_cache_schema.md](schemas/renderings_cache_schema.md) |
| `word_atlas/sefaria_links.db` | Word Atlas | 219.6 MB | 3 | Pairs of passages that Sefaria's library cites together. | sefaria_links.py | [sefaria_links_schema.md](schemas/sefaria_links_schema.md) |
| `word_atlas/translations_index.db` | Word Atlas | 44.0 MB | 7 | An index of the English translations, for the translations layer. | atlas_translations.py | [translations_index_schema.md](schemas/translations_index_schema.md) |
| `word_atlas/builds/english.db` | Word Atlas | 215.3 MB | 13 | A kept build of the atlas under a label: the same tables as atlas.db, kept so that two builds can be compared. | build_atlas.py, kept from the window's Build box | [english_schema.md](schemas/english_schema.md) |
| `word_atlas/builds/strongs.db` | Word Atlas | 189.2 MB | 13 | A kept build of the atlas under a label: the same tables as atlas.db, kept so that two builds can be compared. | build_atlas.py, kept from the window's Build box | [strongs_schema.md](schemas/strongs_schema.md) |
| `word_atlas/grid_eval_test/grid.db` | Word Atlas | 83.0 MB | 5 | A database of the grid experiment (grid_eval_test), kept apart from the program. | the scripts of grid_eval_test | [grid_schema.md](schemas/grid_schema.md) |
| `word_atlas/grid_eval_test/passages.db` | Word Atlas | 75.3 MB | 9 | A database of the grid experiment (grid_eval_test), kept apart from the program. | the scripts of grid_eval_test | [passages_schema.md](schemas/passages_schema.md) |
| `word_atlas/reports/results.db` | Word Atlas | 870.2 MB | 24 | The results: every page of every run as rows, the heat tables, the constellations, and notes on its own schema.  The Reader's dataset is packed from it. | atlas_query.py dossier all --results, atlas_heat.py, atlas_sets.py | [results_schema.md](schemas/results_schema.md) |
| `word_atlas/reports/history10/results.db` | Word Atlas | 274.3 MB | 6 | An earlier results.db, kept so that runs can be compared with the newest. | atlas_results.py | [results_2_schema.md](schemas/results_2_schema.md) |
| `word_atlas/reports/history13/results.db` | Word Atlas | 857.5 MB | 6 | An earlier results.db, kept so that runs can be compared with the newest. | atlas_results.py | [results_3_schema.md](schemas/results_3_schema.md) |
| `word_atlas/reports/history14/results.db` | Word Atlas | 282.1 MB | 6 | An earlier results.db, kept so that runs can be compared with the newest. | atlas_results.py | [results_4_schema.md](schemas/results_4_schema.md) |
| `word_atlas/reports/history15/results.db` | Word Atlas | 282.1 MB | 6 | An earlier results.db, kept so that runs can be compared with the newest. | atlas_results.py | [results_5_schema.md](schemas/results_5_schema.md) |
| `word_atlas/reports/history16/results.db` | Word Atlas | 293.0 MB | 6 | An earlier results.db, kept so that runs can be compared with the newest. | atlas_results.py | [results_6_schema.md](schemas/results_6_schema.md) |
| `word_atlas/reports/history17/results.db` | Word Atlas | 294.4 MB | 6 | An earlier results.db, kept so that runs can be compared with the newest. | atlas_results.py | [results_7_schema.md](schemas/results_7_schema.md) |
| `word_atlas/word_map/word_map.db` | Word Atlas | 50.7 MB | 10 | The word map: runs, intersections, meetings, echoes, their levels, and the words and verses that have a place in it. | word_map/map_build.py | [word_map_schema.md](schemas/word_map_schema.md) |
| `word_atlas/word_map/words.db` | Word Atlas | 32.0 MB | 1 | The word map's word table: one row for every Hebrew word of the Old Testament with its family. | word_map/runs_scan.py | [words_schema.md](schemas/words_schema.md) |
| `word_atlas/reports/word_atlas_0.10.117_2026-10-27.wadb > results.db` | Word Atlas | 149.4 MB | 29 | The results: every page of every run as rows, the heat tables, the constellations, and notes on its own schema.  The Reader's dataset is packed from it. | atlas_query.py dossier all --results, atlas_heat.py, atlas_sets.py | [results_8_in_pack_schema.md](schemas/results_8_in_pack_schema.md) |
| `word_atlas_reader/datasets/results.db` | Word Atlas Reader | 823.2 MB | 16 | The Reader's dataset opened out of its pack: the results as the Reader reads them. | the Reader, from a .wadb pack | [results_9_schema.md](schemas/results_9_schema.md) |
| `word_atlas_reader/datasets/word_atlas_0.10.115_2026-10-26.wadb > results.db` | Word Atlas Reader | 149.3 MB | 29 | The Reader's dataset opened out of its pack: the results as the Reader reads them. | the Reader, from a .wadb pack | [results_10_in_pack_schema.md](schemas/results_10_in_pack_schema.md) |

## Are all the databases inside the program folders?

Every database listed above lies inside `word_atlas` or `word_atlas_reader`. The code also names these databases OUTSIDE them:

| Outside database | There now? | What it is for | What stands in for it inside |
|---|---|---|---|
| `~/Documents/BibleSearchLite/database/bibles.db` | no | Bible Search Lite's database.  Word Atlas reads it only to make atlas_source.db; once that file exists Word Atlas needs no bibles.db. | atlas_source.db |
| `~/projects/translation_workbench/projects/english_literal/project.db` | yes | The translation workbench's project.  A brief shows the workbench's glossary for a root when this file is there, and leaves the line out when it is not. | nothing: an optional extra |

`atlas_source.db` is present, so Word Atlas can be built and run with no database outside its own folder.
The Reader needs only its dataset, a `.wadb` pack, which lies in its own `datasets` folder.
