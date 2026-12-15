# Data model and report guide

Open PowerBI/Market.pbip in Power BI Desktop for Windows with enhanced report format support and refresh the embedded tables. Keep both sibling folders beside the shortcut. The five-page web report uses SwedenAds and a separate skill selector. All five online pages share Career, Experience level, Language Accessibility, Metro Area and City filters. The [Service gallery](README.md#power-bi-portfolio) shows the saved report. The online report and the Desktop build have separate layouts and measures. The portable Desktop build uses the same snapshot with a relational model and five pages. Local checks cover JSON, data and field bindings. Desktop rendering and DAX execution still need a Windows test.

## Model

```mermaid
erDiagram
  DimRole ||--o{ FactAds : classifies
  DimLocation ||--o{ FactAds : locates
  DimEmployer ||--o{ FactAds : posts
  DimSource ||--o{ FactAds : supplies
  DimLanguage ||--o{ FactAds : describes
  FactAds ||--o{ BridgeSkills : mentions
  DimSkill ||--o{ BridgeSkills : identifies
```

An ad can have zero or more skill links. Single-direction filters keep the ad denominator stable under a skill selection. Matching ads counts distinct ad IDs in the bridge. Extra beyond SQL subtracts the SQL ad set from the current skill set. High per employer averages employer-specific rates in the current selection. Posted and Snapshot are different dates. No trends are inferred from one snapshot.

| Page | Check with filters cleared |
|---|---|
| Market overview | 584 ads, 271 employer labels, 61.5% SQL given Power BI |
| Skill strategy | Filter to BI & analysis and check that Power BI adds 31 ads beyond SQL |
| English access | 142 high, 111 potential, 108 uncertain, 223 Swedish required |
| Source quality | 20 summaries, 239 unclear language requirements and 150 without a skill match |
| Explore ads | Inspect language evidence, posting date and source URL |

## Interpretation

LanguageGroup covers Swedish and English only. The word “only” means one of those two was detected. Both means evidence for both. The two unclear labels describe the posting language. AdLanguage comes from source metadata or common word counts. Evidence records the basis for the decision. A request to send an English CV is insufficient evidence of English-only eligibility.

High includes English-only signals or optional Swedish. Potential covers remaining English ads with unclear requirements. Uncertain includes Swedish ads with unclear requirements and one client-dependent English role. Swedish required includes both-language signals. This triage rule does not predict eligibility or hiring outcomes.

## Collection boundary

The snapshot uses [JobStream](https://jobstream.api.jobtechdev.se/), [JobAd Links](https://links.api.jobtechdev.se/) and employer postings through Greenhouse, Ashby and SmartRecruiters. Source read counts refer to different stages and cannot be summed as unique vacancies. Repeated IDs collapse. Application identifiers and normalised title, employer and location matches remove likely duplicates. A supplementary link feed also uses title and city. Reposts and false merges remain possible. Employers use case-insensitive names, so subsidiaries and spelling variants may remain separate. Only derived records are included. Original job descriptions stay outside the repository.

[language.py](language.py) preserves the initial text classifier and the final triage rule. [Review decisions](language_decisions.json) capture targeted corrections by ad ID. A recurring phrase about Swedish skills under optional experience was handled separately for similar postings. The public build checks every triage label against the final evidence fields. It cannot rerun text extraction without the original descriptions.
