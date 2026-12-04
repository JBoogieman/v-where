#!/usr/bin/env python3
"""Make a stock reference from a lab export: keep what ConfigMgr changed, leave out the lab's own changes.

A lab site picks up things a stock site doesn't have: custom hardware inventory classes, collections
you created, and changes to Default Client Settings. Published as-is, v_Where would describe your lab
instead of ConfigMgr. This keeps the reference stock:

  - The header (export time, SQL Server and ConfigMgr version) comes from the new export.
  - Collection views your site created are left out (v_CM_RES_COLL_ ones that don't start with SMS;
    built-in collections like SMS00001 and SMSDM001 stay), plus anything matching --drop.
  - An object whose only change is its inventory flags (collected or not, which columns are off)
    keeps the reference's version, since those flags follow your lab's client settings.
  - Everything else comes from the new export, so real product changes come through. New objects
    are listed: check them, and rerun with --drop for any that are yours.

Usage (from the repo root):
    python3 tools/stock_schema.py data/schema.json new-export.json                      # report only
    python3 tools/stock_schema.py data/schema.json new-export.json --drop LAYER8 --out data/schema.json

Reads either exporter's file, including sqlcmd's (byte order mark, line breaks mid-word). Writes one
object per line, like the PowerShell exporter, so git diffs stay readable.
"""
import argparse
import json
import pathlib
import re
import sys

SETTINGS = {'hinv', 'offColumns'}                       # follow the site's client settings, not the product
OWN_COLLECTION = re.compile(r'^(v|fn_rbac)_CM_RES_COLL_(?!SMS)', re.I)


def load(path):
    text = pathlib.Path(path).read_text(encoding='utf-8-sig')
    return json.loads(text.replace('\r', '').replace('\n', ''))   # sqlcmd breaks long output into lines


def dump(obj):
    return json.dumps(obj, separators=(',', ':'), ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('reference', help='the current stock schema, usually data/schema.json')
    ap.add_argument('export', help='the new export from your lab site')
    ap.add_argument('--drop', action='append', default=[], metavar='REGEX',
                    help='leave out objects whose name matches (case-insensitive); repeat for more')
    ap.add_argument('--out', help='write the result here (left out: just report)')
    args = ap.parse_args()

    ref, new = load(args.reference), load(args.export)
    ref_by = {o['name']: o for o in ref['objects']}
    drops = [re.compile(d, re.I) for d in args.drop]

    kept, dropped, settings_kept, added, changed = [], [], [], [], []
    for o in new['objects']:
        name = o['name']
        if OWN_COLLECTION.search(name) or any(d.search(name) for d in drops):
            dropped.append(name)
            continue
        r = ref_by.get(name)
        if r is None:
            added.append(name)
        elif r != o:
            diff = {k for k in set(r) | set(o) if r.get(k) != o.get(k)}
            if diff <= SETTINGS:
                o = r
                settings_kept.append(name)
            else:
                changed.append(f"{name} ({', '.join(sorted(diff))})")
        kept.append(o)
    gone = sorted(set(ref_by) - {o['name'] for o in new['objects']})

    header = {k: v for k, v in new.items() if k != 'objects'}
    header['counts'] = {
        'views': sum(o['kind'] == 'view' for o in kept),
        'functions': sum(o['kind'] == 'function' for o in kept),
        'columns': sum(len(o['columns']) for o in kept),
        'aliases': sum(len(o.get('aliases', [])) for o in kept),
        'inventoryViews': sum(1 for o in kept if o.get('hinv')),
    }

    show = lambda title, items: print(f"{title} ({len(items)}){':' if items else ''}" + ''.join(f'\n  {i}' for i in items))
    print(f"Export: {header.get('generatedUtc')}, ConfigMgr {header.get('cmVersion', '?')}, SQL {header.get('sqlVersion', '?')}")
    show('Left out (your collections and --drop)', dropped)
    show('Kept the reference version (only client-settings flags differ)', settings_kept)
    show('New, kept: check these are ConfigMgr\'s and not yours', added)
    show('Changed, kept', changed)
    show('In the reference but not in the export', gone)
    print('Counts: ' + ', '.join(f'{k} {v}' for k, v in header['counts'].items()))

    if args.out:
        text = dump(header)[:-1] + ',"objects":[\n' + ',\n'.join(dump(o) for o in kept) + '\n]}\n'
        pathlib.Path(args.out).write_text(text, encoding='utf-8', newline='\n')
        print(f'Wrote {args.out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
