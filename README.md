# Sweden Data & AI Job Intelligence

**Which skill should a SQL learner add next, and where might English be enough to work?** This project uses 584 job ads from Sweden to guide a career adviser working with international candidates. It covers the listings collected on 13 December 2026. Some were posted months earlier.

![SQL and Power BI mentions in five role families](preview.svg)

[**Open interactive dashboard**](https://yutings6688-cpu.github.io/sweden-job-intelligence/dashboard.html) · [SQL](analysis.sql) · [Power BI model](PowerBI/Market.pbip) · [DAX](docs/measures.dax) · [Methods](PowerBI.md)

Open the dashboard above without signing in. For offline use, download the repository and open **dashboard.html**. Select **BI & analysis**, choose SQL under **My skills**, then select **Add one skill** to compare additional coverage. Use the job titles to check the original listings while they remain available.

## Recommendations

**Tailor the second skill to the role.** Of 144 BI and analysis ads, 47 mentioned SQL. Adding Power BI to a keyword search picked up 31 additional ads, bringing the union to 78. Adding Python to SQL yielded just 8 additional ads in this group. In data engineering, Python added 15 on top of 89 SQL ads. [Compare skills within each role](results/skill_lift.csv).

**Check the denominator.** Among Power BI ads, 56/91 (61.5%) mentioned SQL. Looking in the opposite direction, 56/176 (31.8%) of SQL ads mentioned Power BI. A combined workshop is particularly relevant to data engineers using Power BI (29/30). In BI and analysis the overlap was 24/55. Skill mentions alone cannot establish proficiency or hiring requirements.

**Use language evidence for triage.** The rules prioritise 142 ads for an English-speaking applicant. Another 111 English-language ads need a closer look. The 239 ads with unclear requirements include 132 in English and 107 in Swedish. These are separate classification axes, so the totals must not be added together.

**Stress-test the headline.** One employer contributed 21 of the 142 high-access ads. Removing that employer changes the share from 24.3% to 21.5%. Giving each employer equal weight yields 22.6%. A career adviser should show the range alongside the headline. [Sensitivity analysis](results/sensitivity.csv)

## Explore the evidence

Choose **Metro Area** to narrow **City**, or switch the map to a metro overview and select a region to explore its municipalities. Choose a city, select your skills and sort **Job explorer** by highest skill match. Expand a score to inspect matched and missing skills. [Definitions, QA and uncertainty](Methods.md) explain why 350 ads retain an unconfirmed level.

## Power BI portfolio

These screenshots show two pages from the five-page Power BI Service report built on the imported SwedenAds table.

![Power BI Service market overview](overview.jpg)

![Power BI Service skill overlap](skills.jpg)

The [Desktop project](PowerBI/Market.pbip) contains five pages, eight tables and seven relationships. See the [model diagram](PowerBI.md#model) and [DAX measures](docs/measures.dax). Data and field bindings were checked programmatically. Windows rendering and DAX execution remain unverified. Interactive city mapping, experience filters and personal matching run in the HTML dashboard.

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
