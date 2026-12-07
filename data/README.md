# Noor-e-Islam Offline Library Data

This directory contains the local-data foundation for the Quran, Hadith and Tafsir library. The Arabic Uthmani Quran (Tanzil v1.1) is installed at `quran/arabic-uthmani-v1.1.txt`; 6,236 non-empty ayah lines across 114 surahs were validated. Four requested Urdu translations are installed locally with 6,236 ayah records each: Kanz-ul-Iman (`ur.kanzuliman.txt`), Fateh Muhammad Jalandhry (`urd-jalandhry.json`), Tafheem-ul-Quran / Maududi (`ur.maududi.txt`), and Muhammad Junagarhi (`ur.junagarhi.txt`). Tanzil editions are non-commercial only and must remain unchanged with attribution. Its original notice is retained and the text is not modified.

## Safety and accuracy rules
- Never invent Quran text, translation wording, Hadith numbering, narrator chains, or grading.
- Preserve each source's original wording and numbering.
- Store source, edition, compiler/translator, license/permission status, and verification date with every dataset.
- Do not bundle copyrighted translations or tafsir books until redistribution permission is confirmed.
- Keep the Arabic Quran text verbatim and retain the source's required attribution notice.
- Hadith grading is source-specific; record the grader and reference rather than presenting disputed grades as universal.
- Keep large books in separate JSON files, not one enormous HTML page.
- The Quran Arabic reader now works from the local file and does not call a Quran text API. Other readers must work from local files and show a clear message if a dataset is not yet installed; no silent API fallback.

## Planned structure
- `quran/arabic-uthmani-v1.1.txt` — installed verbatim Tanzil Uthmani text, 114 surahs / 6,236 ayat; see `quran/manifest.json` for attribution and provenance.
- `quran/translations/<edition>.json` — one file per Urdu translation.
- `hadith/<collection>.json` — one file per Hadith collection, preserving source numbering and available sanad/grading metadata.
- `tafsir/<work>.json` — one file per tafsir and verified edition.
- `sources.json` — source and license register.
- `../library.html` — public catalogue showing requested editions and whether their texts are actually installed.

## Initial sources
- Tanzil Project Quran text: https://tanzil.net — must be copied verbatim with its copyright/license notice and source link.
- Translation and tafsir texts require individual rights checks; availability online does not automatically grant redistribution rights.
- Hadith text, numbering, sanad and grading must be tied to an identifiable printed/digital edition.

Arabic Uthmani Quran: installed and count-checked (6,236 ayah lines / 114 surahs). Kanz-ul-Iman, Jalandhry, Maududi and Junagarhi Urdu translations: installed and count-checked (6,236 verse records each), for non-commercial use with Tanzil attribution. Other requested translations, Hadith collections and tafsir are not marked complete until their full record count, edition, metadata and redistribution rights have been checked.
