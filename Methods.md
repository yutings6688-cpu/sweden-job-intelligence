# Dashboard data dictionary

One row represents one retained ad. All counts refer to the 13 December 2026 snapshot. A listing may cover multiple vacancies. There is no live availability check.

| Field | Meaning and interpretation |
|---|---|
| AdID, Source, URL | Retained identifier and provenance. Follow the link to verify current requirements. |
| Posted, Snapshot | Publication date and collection date. |
| Title, Employer, Role | Original label, hiring organisation and one of five title-based career groups. |
| Municipality | City filter. A municipality can include smaller towns. The map uses approximate representative points, including city-centre estimates. |
| LanguageGroup, AdLanguage, Evidence | Detected requirement group, language of the text and classification rationale. |
| Accessibility | High indicates English alone or Swedish optional. Potential indicates an English ad with unclear requirements. Uncertain includes Swedish ads with unclear requirements and client-dependent cases. Swedish required includes bilingual requirements. |
| Skills, SQL, Power BI, Python, Both tools | Distinct tracked mentions and binary flags. Both tools refers to SQL and Power BI. |
| Level, Basis, Years | Title signals take priority, followed by explicit entry wording and finally a single distinct year estimate. Years records numeric mentions, using the lower end of ranges. Zero maps to entry, 1–2 to junior, 3–4 to mid-level and 5+ to senior. Lead or manager titles do not prove people management. |
| Hints | Nearby wording suggests a required or optional skill. Conflicting or absent cues remain unconfirmed. |

## Validation and limitations

| Check | Result | Interpretation |
|---|---:|---|
| Unique snapshot IDs linked to signals | 584 / 584 | One signal record per ad |
| Experience basis | 178 title, 2 text, 54 year proxy, 350 unconfirmed | Years can refer to a particular technology. Missing experience is never treated as zero. |
| Skill links | 1,450 across 24 skills | 12 required cues, 108 optional cues and 1,330 unconfirmed. These are exploratory text rules. |
| No tracked skill | 150 | Match is unknown. These ads sort after scored ads. |
| Unknown municipality | 10 | Included in totals and city list, omitted from the map |

**Coverage** counts distinct ads mentioning any selected skill divided by all ads meeting the other filters. Suggestions count newly reached ads once. Each member of a suggested pair must contribute some unique coverage. The matching-only switch narrows results while preserving the original coverage denominator.

**Job match** divides matched tags by all tracked tags in one ad. All tags carry equal weight. A 100% score on one tag says little about broader fit. Missing means absent from your selection. Scores do not estimate hiring probability.

The build uses [frozen signals](job-signals.json). [Extraction code](enrich.py) documents the rules and requires private source text to regenerate them. No independent accuracy benchmark is available. The [map geometry](sweden.json) uses the [Natural Earth 1:50m country boundary](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_50m_admin_0_countries.geojson). Nearby dots can overlap. Use the list to select individual cities.

## Metropolitan areas

[SCB metropolitan definitions](https://www.scb.se/contentassets/1e02934987424259b730c5e9a82f7e74/storstadsomr_karta_scb.pdf) group 26 municipalities in Greater Stockholm, 13 in Greater Gothenburg and 12 in Greater Malmö. The [lookup](metro.json) assigns one region per municipality. Other Sweden groups known locations outside these three areas. Unknown remains separate. City means municipality. Percentages use ads in the active selection. Regional rates are calculated from ad counts, without averaging municipality percentages.
