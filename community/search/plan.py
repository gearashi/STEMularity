"""Build local search plans for public STEMularity problems. No network access."""
import argparse
import csv
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

HERE = Path(__file__).resolve().parent
# Pin the structured provider configuration across Windows and Unix line endings.
PROVIDER_DIGEST = 'e919143abdf89883d6e2b098986104f4715025c02ea8568f333c5885bb996ece'
PLAN = ('id','title','source','query','link','access','state','notes')
FETCH = ('id','citation','edition','doi_or_arxiv','needed_for','legal_source','access_issue','checked_utc','status')
SOURCE_ID = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9._-]{0,191}')
HOST = re.compile(r'[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?')
INDIRECT = re.compile(r'://|//|\\\\|[A-Z]:\\|(?:https?|file|data|javascript):|(?:target|dest|next|callback|redirect|token|key|url)=', re.I)

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()

def denied_hosts(path=None):
    if path is None:
        return set()
    hosts = set()
    for line in Path(path).read_text(encoding='utf-8-sig').splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        host = line.split()[0].casefold().removeprefix('*.').rstrip('.')
        if not HOST.fullmatch(host) or '..' in host:
            raise ValueError('Invalid host list')
        hosts.add(host.removeprefix('www.'))
    if not hosts:
        raise ValueError('Empty host list')
    return hosts

def providers(deny=None):
    rows = json.loads((HERE / 'sources.json').read_bytes())
    if hashlib.sha256(canonical(rows)).hexdigest() != PROVIDER_DIGEST:
        raise ValueError('Provider list changed. Review the configuration before using it.')
    hosts = denied_hosts(deny)
    for row in rows:
        if row['template'].count('{query}') != 1:
            raise ValueError('Invalid query placeholder')
        for link in (row['template'], row['docs']):
            u = urlsplit(link)
            if u.scheme != 'https' or not u.hostname or u.netloc != u.hostname or u.fragment:
                raise ValueError('Invalid provider')
            if any(u.hostname == h or u.hostname.endswith('.' + h) for h in hosts):
                raise ValueError('A provider is denied by the local host list')
    return rows

def clean(value):
    s = unicodedata.normalize('NFC', ' '.join(value.split()))
    if not s or len(s) > 500 or any(unicodedata.category(c) in ('Cc','Cs','Cf') for c in s):
        raise ValueError('Missing, overlong or invalid text')
    for _ in range(3):
        if INDIRECT.search(s) or any(ord(c) < 32 for c in s):
            raise ValueError('Use a public problem title or phrase without links or credentials')
        s = unquote(s)
    return unicodedata.normalize('NFC',' '.join(value.split()))

def problem(pid, title, phrase=''):
    if not SOURCE_ID.fullmatch(pid) or '..' in pid:
        raise ValueError('Use a short catalogue ID with letters, digits, periods, underscores or hyphens')
    name = clean(title)
    choices = [clean(p) for p in phrase.split(' | ') if p.strip()] or [name]
    return pid, name, list(dict.fromkeys(choices))

def read_catalogue(path):
    seen = set()
    entries, held = [], []
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.DictReader(stream)
        if not {'id','name','search_phrase','search_eligible'} <= set(rows.fieldnames or []):
            raise ValueError('Use an approved additions.csv with search_eligible and search_phrase columns')
        for row in rows:
            key = row['id']
            if key in seen:
                raise ValueError('Duplicate ID on line ' + str(rows.line_num))
            seen.add(key)
            if row.get('search_eligible','') != 'yes':
                held.append((rows.line_num, 'Not approved for search'))
                continue
            try:
                entries.append(problem(key,row['name'],row['search_phrase'] or ''))
            except (ValueError, TypeError, AttributeError):
                held.append((rows.line_num, 'Check the ID, title and search phrase'))
    return entries, held

def cell(value):
    s = str(value)
    return "'" + s if s.lstrip()[:1] in ('=', '+', '-', '@') else s

def emit(path, fields, rows):
    with path.open('x', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows([cell(x) for x in row] for row in rows)

def query_text(phrase):
    s = ' '.join(phrase.replace('"',' ').replace('\\',' ').split())
    if not s or s in ('.','..'):
        raise ValueError('Supply a descriptive phrase')
    return s

def link(source, phrase):
    text = query_text(phrase)
    if source['id'] == 'doaj':
        # This endpoint receives a path segment rather than a query parameter.
        text = ' '.join(text.replace('/', ' ').split())
        if not text or text in ('.','..'):
            raise ValueError('DOAJ requires a phrase with letters or digits')
    return source['template'].replace('{query}', quote(text, safe=''))

def plans(entries, sources):
    for pid, name, phrases in entries:
        for term in phrases:
            text = query_text(term)
            yield (pid,name,'arxiv','all:"'+text+'"','','Metadata query only','pending',
                   'Check existing metadata first. Use only an exact Google dataset edition for a PDF.')
            for src in sources:
                yield (pid,name,src['id'],text,link(src,term),src['access'],'pending',src['note'])

def build(target, entries, sources, held=()):
    if not entries:
        raise ValueError('No approved public problems')
    for _, _, phrases in entries:
        for term in phrases:
            for src in sources:
                link(src, term)
    target.mkdir(parents=True,exist_ok=False)
    emit(target / 'plan.csv', PLAN, plans(entries,sources))
    emit(target / 'still-to-fetch.csv', FETCH, [])
    emit(target / 'held.csv', ('line','reason'), held)
    emit(target / 'search-log.csv', ('id','source','query','run_utc','pages_checked','hits','selected_ids','gaps','state'), [])
    emit(target / 'sources.csv', ('source','name','scope','coverage','docs','access','note'),
         ((r['id'],r['name'],r['scope'],r['description'],r['docs'],r['access'],r['note']) for r in sources))
    count = sum(len(t[2]) for t in entries)*(1+len(sources))
    print(f'{len(entries)} problem(s), {count} pending rows, {len(held)} held. No searches or downloads performed.')

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--id',help='Public, approved problem ID')
    mode.add_argument('--catalogue',type=Path,help='Approved additions.csv')
    parser.add_argument('--title')
    parser.add_argument('--phrase',help='One precise, public search expression')
    parser.add_argument('--out',type=Path,required=True,help='A new directory')
    parser.add_argument('--deny',type=Path,help='Optional additional host denylist')
    args = parser.parse_args(argv)
    try:
        if args.catalogue is not None:
            if args.title or args.phrase:
                parser.error('--title and --phrase apply only to one problem')
            entries, held = read_catalogue(args.catalogue)
        else:
            if not args.title:
                parser.error('--id requires --title')
            entries, held = [problem(args.id,args.title,args.phrase or '')], []
        build(args.out,entries,providers(args.deny),held)
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f'Could not write a plan. {exc}\n')

if __name__ == '__main__':
    main()
