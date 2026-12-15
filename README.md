# Sweden Data & AI Job Intelligence

**Where should an English-speaking data professional look for work in Sweden, and which skills would expand their search?**

[**Explore the interactive dashboard**](https://yutings6688-cpu.github.io/sweden-job-intelligence/dashboard.html) · [Power BI gallery](#power-bi-portfolio) · [SQL](analysis.sql) · [DAX](docs/measures.dax) · [Data dictionary](Methods.md)

I analysed **584 job ads from 271 employers** collected on 13 December 2026. Python extracts experience and language signals. SQLite links ads to 24 skills through 1,450 ad–skill records. Power BI measures recalculate coverage, language accessibility and employer concentration as users change filters.

![Power BI city opportunities across Sweden with a regional comparison and a city ranking](cities.jpg)

## What changes a job search?

| Decision | Finding | Implication |
|---|---|---|
| Where to search | Greater Stockholm has 299 ads, including 67 rated High for English access. Greater Malmö has 50 ads, including 17 rated High. | Stockholm offers more leads. Malmö has a higher share rated High at 34.0% versus 22.4%. |
| Which skills to add | SQL or Power BI reaches 211 ads (36.1%). Adding Python and Machine Learning reaches 141 additional ads. | The four-skill search reaches 352 distinct ads (60.3%). Check each listing for required proficiency. |
| How broadly to apply | Five employers account for 106 ads (18.2%). | Compare distinct employers alongside ad volume, especially in smaller cities. |

**Try it in the public dashboard.** Select Greater Stockholm under Metro Area, then Solna under City. The selection narrows from 299 ads to 19. Choose your skills to compare coverage and sort the job list by match. The dashboard opens without a Power BI account and also runs offline from `dashboard.html`.

## Power BI portfolio

These screenshots come from the five-page Power BI Service report. Career, experience level, language accessibility, metro area and city selections carry across all five pages. The public dashboard linked above is a separate HTML implementation.

### 01 · Market overview

Compare five career families and distinguish explicit language requirements from the language of the ad. The summary shows how much the selected market depends on a few employers.

![Market overview with 584 ads, 271 employers and 24.3% rated High](overview.jpg)

### 02 · Skill overlap

Of 91 Power BI ads, 56 also mention SQL (61.5%). The reverse share is 56 of 176 (31.8%). Bubble size represents total ads in each role family.

![Role-level skill matrix and SQL versus Power BI bubble chart](skills.jpg)

### 03 · Explore job ads

Review titles, employers, cities, seniority and language requirements in the selected segment. Check the original posting before applying.

![Job explorer with experience, language and skill fields](jobs.jpg)

### 04 · My skills & jobs

Select skills to rank individual ads and see which additional skill or pair brings the most new listings. Match scores include optional mentions. A full score does not establish eligibility.

![SQL and Power BI selected with 211 covered ads and a two-skill recommendation](matching.jpg)

### 05 · City opportunities

[Open the full map screenshot](cities.jpg) shown above. The map uses marker size for ad count and colour for English accessibility. The regional and municipal tables show how much results change with geography.

The [Desktop project](PowerBI/Market.pbip) is a separate five-page build with eight tables and seven relationships. See the [model diagram](PowerBI.md#model) and [Desktop measures](docs/measures.dax). Data and field bindings were checked programmatically. Windows rendering and DAX execution for the Desktop build remain unverified.

## Analytical checks

**Tailor the second skill to the role.** Of 144 BI and analysis ads, 47 mentioned SQL. Adding Power BI to a keyword search picked up 31 additional ads, bringing the union to 78. Adding Python to SQL yielded just 8 additional ads in this group. In data engineering, Python added 15 on top of 89 SQL ads. [Compare skills within each role](results/skill_lift.csv).

**Check the denominator.** Among Power BI ads, 56/91 (61.5%) mentioned SQL. Looking in the opposite direction, 56/176 (31.8%) of SQL ads mentioned Power BI. A combined workshop is particularly relevant to data engineers using Power BI (29/30). In BI and analysis the overlap was 24/55. Skill mentions alone cannot establish proficiency or hiring requirements.

**Use language evidence for triage.** The rules prioritise 142 ads for an English-speaking applicant. Another 111 English-language ads need a closer look. The 239 ads with unclear requirements include 132 in English and 107 in Swedish. These are separate classification axes, so the totals must not be added together.

**Stress-test the headline.** One employer contributed 21 of the 142 high-access ads. Removing that employer changes the share from 24.3% to 21.5%. Giving each employer equal weight yields 22.6%. A career adviser should show the range alongside the headline. [Sensitivity analysis](results/sensitivity.csv)

## Architecture

```mermaid
flowchart TD
 A[Platsbanken, JobAd Links and employer sites] --> B[Private collection and deduplication]
 B --> C[584 public derived records]
 B --> D[Experience and skill cues]
 C --> E[SQLite fact, dimensions and skill bridge]
 C --> F[Power BI Service]
 E --> G[Power BI Desktop project]
 E --> H[SQL checks and CSV results]
 C --> I[Interactive HTML dashboard]
 D --> I
 J[Sweden boundary and city locations] --> I
```

## Reproduce the analysis

Run `python3 run.py` from the repository root with Python 3.10+ and SQLite 3.25+. No credentials, paid services or downloads are needed. The input is a frozen, derived snapshot. This build does not recollect job ads.

1. Load [the snapshot](snapshot/SwedenAds.csv) and normalise employers, roles, locations, sources, language groups and skills in SQLite.
2. Build the ad fact table and skill bridge. Recompute the tool flags from 1,450 ad–skill links and check them against the input, including 150 ads with no recognised skill.
3. Export [role results](results/segments.csv), [quality checks](results/quality.csv), a local SQLite database, the offline explorer and a five-page Power BI Desktop project.
4. Decode each embedded Power BI table and compare its rows with SQLite. Check the relationship keys, field references and snapshot totals. The checks fail on drift.

## Scope

524 Platsbanken ads, 40 direct employer ads and 20 JobAd Links summaries. Broad title matching includes adjacent roles and academic posts. The sample is concentrated in one source. Summary-only records can understate skill and language mentions. Ads may have expired. Language labels combine structured fields, text rules and targeted AI-assisted review. Accuracy has not been measured on an independently labelled test set.

[Source counts](snapshot/sources.csv) · [Deduplication log](snapshot/duplicates.csv) · [Data model and limitations](PowerBI.md)
