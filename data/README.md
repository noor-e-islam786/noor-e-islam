# Noor-e-Islam Offline Library Data

This directory is the local-data foundation for the Quran, Hadith and Tafsir library.

## Safety and accuracy rules
- Never invent Quran text, translation wording, Hadith numbering, narrator chains, or grading.
- Preserve each source's original wording and numbering.
- Store source, edition, compiler/translator, license/permission status, and verification date with every dataset.
- Do not bundle copyrighted translations or tafsir books until redistribution permission is confirmed.
- Keep the Arabic Quran text verbatim and retain the source's required attribution notice.
- Hadith grading is source-specific; record the grader and reference rather than presenting disputed grades as universal.
- Keep large books in separate JSON files, not one enormous HTML page.
- Readers must work from local files and show a clear message if a dataset is not yet installed; no silent API fallback.

## Planned structure
- `quran/arabic-uthmani.json` — complete Arabic Quran, 114 surahs / 6,236 ayat.
- `quran/translations/<edition>.json` — one file per Urdu translation.
- `hadith/<collection>.json` — one file per Hadith collection, preserving source numbering and available sanad/grading metadata.
- `tafsir/<work>.json` — one file per tafsir and verified edition.
- `sources.json` — source and license register.
- `../library.html` — public catalogue showing requested editions and whether their texts are actually installed.

## Initial sources
- Tanzil Project Quran text: https://tanzil.net — must be copied verbatim with its copyright/license notice and source link.
- Translation and tafsir texts require individual rights checks; availability online does not automatically grant redistribution rights.
- Hadith text, numbering, sanad and grading must be tied to an identifiable printed/digital edition.

No dataset is marked complete until its full record count and source attribution have been checked.
