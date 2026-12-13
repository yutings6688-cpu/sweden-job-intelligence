-- SQLite 3.25+. One retained advertisement is the unit of analysis.
PRAGMA foreign_keys=ON;
CREATE TABLE DimEmployer(EmployerID INTEGER PRIMARY KEY, Employer TEXT UNIQUE COLLATE NOCASE);
CREATE TABLE DimRole(RoleID INTEGER PRIMARY KEY, Role TEXT UNIQUE);
CREATE TABLE DimLocation(LocationID INTEGER PRIMARY KEY, Municipality TEXT UNIQUE);
CREATE TABLE DimSource(SourceID INTEGER PRIMARY KEY, Source TEXT UNIQUE);
CREATE TABLE DimLanguage(LanguageID INTEGER PRIMARY KEY, LanguageGroup TEXT UNIQUE);
CREATE TABLE DimSkill(SkillID INTEGER PRIMARY KEY, Skill TEXT UNIQUE);
CREATE TABLE FactAds(
 AdID TEXT PRIMARY KEY NOT NULL, EmployerID INTEGER REFERENCES DimEmployer NOT NULL,
 RoleID INTEGER REFERENCES DimRole NOT NULL, LocationID INTEGER REFERENCES DimLocation NOT NULL,
 SourceID INTEGER REFERENCES DimSource NOT NULL, LanguageID INTEGER REFERENCES DimLanguage NOT NULL,
 Title TEXT NOT NULL, Posted TEXT NOT NULL, Snapshot TEXT NOT NULL, URL TEXT NOT NULL,
 AdLanguage TEXT, Evidence TEXT, Accessibility TEXT NOT NULL,
 CHECK(date(Posted) IS NOT NULL AND date(Snapshot) IS NOT NULL AND Posted<=Snapshot),
 CHECK(Accessibility IN ('High','Potential','Uncertain','Swedish required')));
CREATE TABLE BridgeSkills(AdID TEXT REFERENCES FactAds, SkillID INTEGER REFERENCES DimSkill,
 PRIMARY KEY(AdID,SkillID)) WITHOUT ROWID;
INSERT INTO DimEmployer(Employer) SELECT min(Employer) FROM raw GROUP BY Employer COLLATE NOCASE ORDER BY 1;
INSERT INTO DimRole(Role) SELECT DISTINCT Role FROM raw ORDER BY 1;
INSERT INTO DimSource(Source) SELECT DISTINCT Source FROM raw ORDER BY 1;
INSERT INTO DimLocation(Municipality) SELECT DISTINCT Municipality FROM raw ORDER BY 1;
INSERT INTO DimLanguage(LanguageGroup) SELECT DISTINCT LanguageGroup FROM raw ORDER BY 1;
INSERT INTO FactAds
 SELECT AdID, EmployerID, RoleID, LocationID, SourceID, LanguageID, Title, Posted,
 Snapshot, URL, AdLanguage, Evidence, Accessibility
 FROM raw a JOIN DimEmployer e ON e.Employer=a.Employer
 JOIN DimRole USING(Role) JOIN DimLocation USING(Municipality)
 JOIN DimSource USING(Source) JOIN DimLanguage USING(LanguageGroup);
CREATE TEMP TABLE tokens AS
 WITH RECURSIVE split(AdID,skill,rest) AS (
 SELECT AdID,'',Skills||',' FROM raw WHERE Skills<>'No match'
 UNION ALL SELECT AdID,trim(substr(rest,1,instr(rest,',')-1)),substr(rest,instr(rest,',')+1)
 FROM split WHERE rest<>'')
 SELECT AdID,skill FROM split WHERE skill<>'';
INSERT INTO DimSkill(Skill) SELECT DISTINCT skill FROM tokens ORDER BY 1;
INSERT INTO BridgeSkills SELECT DISTINCT AdID,SkillID FROM tokens JOIN DimSkill USING(Skill);

-- Restore ad grain before computing any ratios. The left join retains ads with no matches.
CREATE VIEW ads AS
 WITH flags AS (SELECT AdID, max(Skill='SQL') AS sql_flag,max(Skill='Power BI') AS bi_flag,
 max(Skill='Python') AS py_flag FROM BridgeSkills JOIN DimSkill USING(SkillID) GROUP BY AdID)
 SELECT f.*,Role,Employer,Source,Municipality,LanguageGroup,
 coalesce(sql_flag,0) AS "SQL",coalesce(bi_flag,0) AS "Power BI",coalesce(py_flag,0) AS Python,
 coalesce(sql_flag*bi_flag,0) AS "Both tools"
 FROM FactAds f JOIN DimRole USING(RoleID) JOIN DimSource USING(SourceID)
 JOIN DimEmployer USING(EmployerID) JOIN DimLocation USING(LocationID)
 JOIN DimLanguage USING(LanguageID) LEFT JOIN flags USING(AdID);
CREATE VIEW totals AS SELECT count(*) ads,count(distinct EmployerID) employers,
 sum("SQL") sql_ads,sum("Power BI") bi_ads,sum("Both tools") joint_ads,sum(Python) python_ads FROM ads;
CREATE VIEW segments AS
 SELECT Role,count(*) ads,sum("SQL") sql_ads,sum("Power BI") bi_ads,sum("Both tools") joint_ads,
 round(100.0*sum("Both tools")/nullif(sum("Power BI"),0),1) sql_given_bi_pct,
 sum(Accessibility='High') high,sum(Accessibility='Potential') potential,
 round(100.0*avg(Accessibility='High'),1) high_pct,
 sum(LanguageGroup LIKE '%unclear') unclear FROM ads GROUP BY Role;
CREATE VIEW skill_lift AS
 WITH base AS (SELECT RoleID,count(*) total,sum("SQL") baseline FROM ads GROUP BY RoleID),
 extra AS (SELECT RoleID,Skill,count(*) incremental FROM ads JOIN BridgeSkills USING(AdID)
 JOIN DimSkill USING(SkillID) WHERE "SQL"=0 GROUP BY RoleID,Skill)
 SELECT Role,Skill,baseline,incremental,baseline+incremental AS union_ads,total,
 dense_rank() OVER(PARTITION BY RoleID ORDER BY incremental DESC) AS priority
 FROM extra JOIN base USING(RoleID) JOIN DimRole USING(RoleID);
CREATE VIEW sensitivity AS
 WITH exposure AS (SELECT *,count(*) OVER(PARTITION BY EmployerID) AS employer_size FROM ads)
 SELECT 'All ads' scenario,count(*) n,sum(Accessibility='High') high,
 round(100.0*avg(Accessibility='High'),1) high_pct FROM exposure
 UNION ALL SELECT 'One vote per employer',count(*),NULL,round(100.0*avg(rate),1)
 FROM (SELECT EmployerID,avg(Accessibility='High') rate FROM exposure GROUP BY EmployerID)
 UNION ALL SELECT 'Exclude largest contributor to High',count(*),sum(Accessibility='High'),
 round(100.0*avg(Accessibility='High'),1) FROM exposure WHERE EmployerID<>(
 SELECT EmployerID FROM ads WHERE Accessibility='High' GROUP BY EmployerID ORDER BY count(*) DESC,EmployerID LIMIT 1);
CREATE VIEW quality AS SELECT Source,count(*) ads,sum(Evidence='Summary only') summaries,
 sum(LanguageGroup LIKE '%unclear') unclear,sum(Municipality='Unknown') unknown_location,
 sum(AdID NOT IN (SELECT AdID FROM BridgeSkills)) no_skill_match,
 sum(julianday(Snapshot)-julianday(Posted)>90) older_than_90d FROM ads GROUP BY Source;
