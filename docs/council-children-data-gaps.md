# Council records about children: where the catalogue is silent

Built from the [Public Sector Data Quality Commons catalogue](https://github.com/cyberdudeuk/dq-commons/tree/main/catalogue) at commit `79096e3` (2026-12-05). Machine-readable: [`data/council-children-data-gaps.json`](../data/council-children-data-gaps.json).

## What it shows

- **Children in care and care leavers are almost invisible in the national catalogue.** Of the 153 councils that keep looked-after children and care leaver records, 6 have a catalogue record on data.gov.uk. Leaving care also has no GOV.UK journey, so these records are the main place a care leaver's needs show in data.
- **138 of the 153 councils with children's services show none of their records about children on data.gov.uk.**
- **Wales, Scotland and Northern Ireland are not yet covered.** These record types are defined for England; the devolved nations keep their own equivalents.

## Each kind of record

| Record | About | Councils that keep it | With a catalogue record | Without | Who is at risk if it is missing or wrong |
|---|---|---|---|---|---|
| [Children in need records](https://www.gov.uk/guidance/children-in-need-census) | children | 153 | 4 | 149 | Children and families in contact with children's social care, including disabled children. |
| [Looked-after children and care leavers records](https://www.gov.uk/guidance/children-looked-after-return) | children | 153 | 6 | 147 | Children in care and care leavers. GOV.UK has no journey for leaving care, so this data is how their needs are seen. |
| [Special educational needs and EHC plan records](https://www.gov.uk/guidance/special-educational-needs-survey) | children | 153 | 7 | 146 | Disabled children and young people and those with special educational needs. |
| [Pupil and school census records](https://www.gov.uk/guidance/complete-the-school-census) | children | 153 | 11 | 142 | Children eligible for free school meals, children with special educational needs and children missing education. |
| [School admissions](https://www.gov.uk/government/publications/school-admissions-code--2) | children | 153 | 12 | 141 | Children in care, children with EHC plans and families who move often. |
| [Free school meals eligibility](https://www.gov.uk/apply-free-school-meals) | children | 153 | 4 | 149 | Children in low-income families. |
| [Homelessness case records](https://www.gov.uk/guidance/homelessness-data-notes-and-definitions) | families with children | 296 | 15 | 281 | People who are homeless or at risk, including people fleeing domestic abuse, care leavers and people with disabilities. |
| [Domestic abuse safe accommodation](https://www.gov.uk/government/collections/support-in-domestic-abuse-safe-accommodation) | families with children | 153 | 1 | 152 | Victims and survivors of domestic abuse and their children. |

## Read this with care

- A gap means no catalogue record was found on data.gov.uk, not that the data does not exist. Most of these records hold personal data and must never be open: the gap is in the metadata. Keyword matching can miss a record published under another name or elsewhere. These record types are defined for England; Wales, Scotland and Northern Ireland keep their own equivalents, not yet listed.
- A missing catalogue record is still a real gap. Without one, a department, a researcher or another council cannot tell the data exists, who holds it or who it is shared with, and the children it describes stay unseen in national data.
- The catalogue's council record types are a judgement by the Data Quality Commons, not a government classification. Each links to a GOV.UK page about it.

## Refresh

```
python3 tools/council_gaps.py PATH-TO-DQ-COMMONS COMMIT DATE
python3 tools/check.py
```

Data: CC BY 4.0, from the Data Quality Commons catalogue, itself built from GOV.UK, data.gov.uk and ONS data under the Open Government Licence v3.0.
