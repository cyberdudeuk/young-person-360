#!/usr/bin/env python3
"""Build the council children's data gaps feed from the Public Sector Data Quality Commons catalogue.

For each council in the UK and each kind of council record about children (children in need, children in care and
care leavers, special educational needs, school census, admissions, free school meals) and the two about families
that include children (homelessness, domestic abuse safe accommodation), it says whether data.gov.uk holds a
catalogue record. A gap means no catalogue record was found, not that the data does not exist. Most of these
records hold personal data and must never be open: the gap is in the metadata that says the data exists, who holds
it and who it is shared with.

Writes data/council-children-data-gaps.json (the feed) and docs/council-children-data-gaps.md (what it shows).

Usage: python3 tools/council_gaps.py PATH COMMIT DATE
PATH is a checkout of cyberdudeuk/dq-commons at COMMIT (its catalogue/ folder, CC BY 4.0).
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FEED = ROOT / 'data' / 'council-children-data-gaps.json'
PAGE = ROOT / 'docs' / 'council-children-data-gaps.md'
CHILDREN = ['LA04', 'LA05', 'LA06', 'LA16', 'LA17', 'LA18']   # records about children
FAMILIES = ['LA07', 'LA20']                                   # records about households that include children
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')


def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def build(clone, commit, date):
    cat = Path(clone) / 'catalogue'
    types = {t['id']: t for t in yaml.safe_load((cat / 'reference' / 'local-authority-asset-types.yaml').read_text(encoding='utf-8'))['types']}
    wanted = CHILDREN + FAMILIES
    councils = {r['gss_code']: r for r in rows(cat / 'data' / 'local-authorities.csv')}
    held = {}
    for g in rows(cat / 'data' / 'local-authority-asset-gaps.csv'):
        if g['asset_type_id'] in wanted:
            held.setdefault(g['gss_code'], {})[g['asset_type_id']] = 'gap' if g['status'].startswith('gap') else 'found'
    out_types = []
    for tid in wanted:
        t = types[tid]
        status = [h[tid] for h in held.values() if tid in h]
        out_types.append({
            'id': tid, 'name': t['name'], 'about': 'children' if tid in CHILDREN else 'families with children',
            'peopleAtRisk': t.get('people_at_risk', ''), 'sharedWith': t.get('shared_with', []), 'route': t.get('route', ''),
            'open': str(t.get('open', '')), 'nations': t.get('nations', []), 'source': t.get('source', ''),
            'councilsHolding': len(status), 'councilsShowing': status.count('found'), 'councilsMissing': status.count('gap'),
        })
    out_councils = []
    for gss, h in sorted(held.items()):
        c = councils[gss]
        out_councils.append({'gss': gss, 'name': c['authority'], 'type': c['council_type'], 'nation': c['nation'],
                             'holds': sorted(h), 'missing': sorted(k for k, v in h.items() if v == 'gap')})
    nations = Counter(c['nation'] for c in councils.values())
    held_nations = Counter(c['nation'] for c in out_councils)
    feed = {
        'title': "Council records about children: where data.gov.uk has no catalogue record",
        'source': {'repository': 'https://github.com/cyberdudeuk/dq-commons', 'path': 'catalogue/', 'commit': commit,
                   'commitDate': date, 'licence': 'CC BY 4.0 (built from Open Government Licence v3.0 data)'},
        'caution': ('A gap means no catalogue record was found on data.gov.uk, not that the data does not exist. Most of '
                    'these records hold personal data and must never be open: the gap is in the metadata. Keyword matching '
                    'can miss a record published under another name or elsewhere. These record types are defined for '
                    'England; Wales, Scotland and Northern Ireland keep their own equivalents, not yet listed.'),
        'councilsInUK': sum(nations.values()), 'councilsByNation': dict(sorted(nations.items())),
        'councilsHoldingAny': len(out_councils), 'councilsHoldingAnyByNation': dict(sorted(held_nations.items())),
        'types': out_types, 'councils': out_councils,
    }
    if EMAIL.search(json.dumps(feed)):
        raise SystemExit('refusing to write: an email address appeared')
    return feed


def page(feed):
    t = {x['id']: x for x in feed['types']}
    care = t['LA05']
    with_child = [c for c in feed['councils'] if set(c['holds']) & set(CHILDREN)]
    none_shown = sum(1 for c in with_child if set(c['missing']) >= set(c['holds']) & set(CHILDREN))
    lines = [
        "# Council records about children: where the catalogue is silent",
        "",
        (f"Built from the [Public Sector Data Quality Commons catalogue]({feed['source']['repository']}/tree/main/catalogue) "
        f"at commit `{feed['source']['commit'][:7]}` ({feed['source']['commitDate']}). Machine-readable: "
        "[`data/council-children-data-gaps.json`](../data/council-children-data-gaps.json)."),
        "",
        "## What it shows",
        "",
        (f"- **Children in care and care leavers are almost invisible in the national catalogue.** Of the "
        f"{care['councilsHolding']} councils that keep looked-after children and care leaver records, "
        f"{care['councilsShowing']} have a catalogue record on data.gov.uk. Leaving care also has no GOV.UK journey, "
        "so these records are the main place a care leaver's needs show in data."),
        (f"- **{none_shown} of the {len(with_child)} councils with children's services show none of their records about "
        "children on data.gov.uk.**"),
        ("- **Wales, Scotland and Northern Ireland are not yet covered.** These record types are defined for England; "
        "the devolved nations keep their own equivalents."),
        "",
        "## Each kind of record",
        "",
        "| Record | About | Councils that keep it | With a catalogue record | Without | Who is at risk if it is missing or wrong |",
        "|---|---|---|---|---|---|",
    ]
    for x in feed['types']:
        lines.append(f"| [{x['name']}]({x['source']}) | {x['about']} | {x['councilsHolding']} | {x['councilsShowing']} | "
                     f"{x['councilsMissing']} | {x['peopleAtRisk']} |")
    lines += [
        "",
        "## Read this with care",
        "",
        f"- {feed['caution']}",
        ("- A missing catalogue record is still a real gap. Without one, a department, a researcher or another council "
        "cannot tell the data exists, who holds it or who it is shared with, and the children it describes stay unseen "
        "in national data."),
        ("- The catalogue's council record types are a judgement by the Data Quality Commons, not a government "
        "classification. Each links to a GOV.UK page about it."),
        "",
        "## Refresh",
        "",
        "```",
        "python3 tools/council_gaps.py PATH-TO-DQ-COMMONS COMMIT DATE",
        "python3 tools/check.py",
        "```",
        "",
        ("Data: CC BY 4.0, from the Data Quality Commons catalogue, itself built from GOV.UK, data.gov.uk and ONS data "
        "under the Open Government Licence v3.0."),
        "",
    ]
    return "\n".join(lines)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    feed = build(*sys.argv[1:])
    FEED.parent.mkdir(exist_ok=True)
    FEED.write_text(json.dumps(feed, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    PAGE.write_text(page(feed), encoding='utf-8')
    print(f"wrote {FEED.relative_to(ROOT)} and {PAGE.relative_to(ROOT)}: {len(feed['councils'])} councils, "
          f"{len(feed['types'])} record types")
