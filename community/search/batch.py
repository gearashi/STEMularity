"""Plan and optionally check the first metadata page from approved public indexes."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
from http.client import HTTPSConnection, HTTPException
from itertools import zip_longest
import json
import os
from pathlib import Path
import re
import ssl
import sys
import time
from urllib.parse import urlsplit, unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan

# IDs and hosts are a second check on the pinned registry. No result URL,
# saved URL, custom endpoint, proxy, cookie or API key is used for requests.
AUTO = {
    'crossref': ('api.crossref.org', 'message.items'),
    'openalex': ('api.openalex.org', 'results'),
    's2': ('api.semanticscholar.org', 'data'),
    'datacite': ('api.datacite.org', 'data'),
    'doaj': ('doaj.org', 'results'),
    'hal': ('api.archives-ouvertes.fr', 'response.docs'),
    'europepmc': ('www.ebi.ac.uk', 'resultList.result'),
    'inspire': ('inspirehep.net', 'hits.hits'),
    'osti': ('www.osti.gov', ''),
    'loc': ('www.loc.gov', 'results'),
    'dblp': ('api.dblp.org', 'result.hits.hit'),
    'zenodo': ('zenodo.org', 'hits.hits'),
}
MANUAL = {
    'arxiv': 'Check authorized existing metadata offline. No direct requests.',
    'zbmath': 'Manual lookup. Review the service terms first.',
    'openaire': 'Review current service limits and check individually.',
}
MAX_BYTES = 6 * 1024 * 1024
INTERVAL = 3.25
STATUS = ('id', 'source', 'query', 'state', 'run_utc', 'hits', 'evidence', 'note')
LOG = ('id', 'source', 'query', 'run_utc', 'pages_checked', 'hits', 'selected_ids', 'gaps', 'state')
PRIVATE = re.compile(r'[\w.-]+@[\w.-]+|(?:[/\\](?:home|users|mnt|private)[/\\])|'
                     r'(?:password|secret|credential|key|token)\s*[:=]|bearer\s+\S+|'
                     r'\b(?:ghp_|github_pat_|sk-|AKIA)[\w-]{12,}', re.I)


def public_problem(entry):
    return not any(PRIVATE.search(unquote(unquote(s))) for s in (entry[1], *entry[2]))


def registry(extra):
    # Check every available policy, including the working project's downloader list.
    paths = [HERE / 'bad_hosts.txt', Path.cwd() / 'bad_hosts.txt']
    if len(HERE.parents) >= 3:
        paths.append(HERE.parents[2] / 'Search finds downloader/data/bad_hosts.txt')
    sources = plan.providers()
    for path in set(paths):
        if path.is_file():
            plan.providers(path)
    if extra:
        plan.providers(extra)
    if {s['id'] for s in sources} | {'arxiv'} != set(AUTO) | set(MANUAL):
        raise ValueError('Review the source registry before requesting metadata')
    return sources


def field(obj, path):
    for key in path.split('.') if path else ():
        if isinstance(obj, dict):
            obj = obj.get(key)
        elif isinstance(obj, list) and key == '0' and obj:
            obj = obj[0]
        else:
            return None
    return obj


def scalar(obj, *paths):
    for path in paths:
        value = field(obj, path)
        if type(value) not in (str, int):
            continue
        s = ' '.join(str(value).split())
        s = re.sub(r'^https?://(?:dx\.)?doi\.org/', '', s, flags=re.I)
        s = re.sub(r'^https://openalex\.org/(W\d+)$', r'\1', s)
        if s and not PRIVATE.search(s) and not re.search(r'://|[<>]|[\x00-\x1f\u202a-\u202e\u2066-\u2069]', s):
            return s[:800]
    return ''


def record(raw):
    if not isinstance(raw, dict):
        raise ValueError('Unsupported record')
    obj = next((raw[k] for k in ('attributes', 'metadata', 'bibjson', 'info')
                if isinstance(raw.get(k), dict)), raw)
    # Select bibliographic fields only. Never keep raw responses, links or abstracts.
    fields = {
        'title': scalar(obj, 'title', 'title.0', 'title_s.0', 'titles.0.title'),
        'year_or_date': scalar(obj, 'year', 'publication_year', 'publicationYear', 'publication_date',
                               'pubYear', 'date', 'producedDate_s', 'issued.date-parts.0.0',
                               'earliest_date'),
        'source_id': scalar(raw, 'id', 'paperId', 'halId_s', 'docid', 'osti_id', 'info.key'),
        'doi': scalar(obj, 'DOI', 'doi', 'externalIds.DOI', 'doiId_s', 'doiId_s.0', 'dois.0.value'),
        'arxiv': scalar(obj, 'externalIds.ArXiv', 'arxivId_s', 'arxivId_s.0', 'arxiv_eprints.0.value'),
        'first_author': scalar(obj, 'author.0.family', 'author.0.name', 'authors.0.name',
                               'authorString', 'authorships.0.author.display_name', 'authors.0.full_name',
                               'authFullName_s.0', 'creators.0.name', 'creators.0.person_or_org.name',
                               'authors.author.0.text',
                               'authors.author.text', 'contributor.0', 'authors.0'),
    }
    for person in obj.get('identifier') or []:
        if field(person, 'type') == 'doi':
            fields['doi'] = scalar(person, 'id')
            break
    return {k:v for k,v in fields.items() if v}


def records(source, body):
    payload = json.loads(body.decode('utf-8-sig'))
    items = field(payload, AUTO[source][1])
    if source == 'dblp' and items is None and str(field(payload, 'result.hits.@total')) == '0':
        return []
    if source == 'europepmc' and items is None and field(payload, 'hitCount') == 0:
        return []
    if not isinstance(items, list) or len(items) > 1000:
        raise ValueError('Unexpected result structure')
    rows = [record(item) for item in items]
    if source == 'zenodo':
        for item, row in zip(items, rows):
            # Use the deposit's version DOI. A concept DOI can cover multiple editions.
            for doi in (row.pop('doi', ''), scalar(item, 'pids.doi.identifier'), scalar(item, 'doi')):
                if re.fullmatch(r'10\.[0-9]{4,9}/\S+', doi):
                    row['doi'] = doi
                    break
    return rows


def retry_delay(header):
    if not header:
        return 0
    if re.fullmatch(r'\d{1,9}', header):
        return int(header)
    try:
        return max(0, parsedate_to_datetime(header).timestamp() - time.time())
    except (TypeError, ValueError, OverflowError, OSError):
        return 60


def request(source, url):
    parsed = urlsplit(url)
    if source not in AUTO or parsed.scheme != 'https' or parsed.netloc != AUTO[source][0] or parsed.fragment:
        raise ValueError('Invalid destination')
    result = {'delay':0}
    session = HTTPSConnection(parsed.netloc, timeout=20, context=ssl.create_default_context())
    try:
        session.request('GET', parsed.path + '?' + parsed.query, headers={
            'Accept':'application/json', 'Accept-Encoding':'identity',
            'User-Agent':'STEMularity/1.0 (public bibliographic metadata search)',
        })
        response = session.getresponse()
        code = response.status
        delay = retry_delay(response.getheader('Retry-After'))
        if any(response.getheader(h) == '0' for h in ('X-RateLimit-Remaining','X-Rate-Limit-Remaining','RateLimit-Remaining')):
            delay = max(delay, 86400)
        result = {'http':code, 'delay':delay}
        if code == 429:
            return dict(result, state='rate_limited', delay=max(delay,60))
        if 300 <= code < 400:
            return dict(result, state='redirect_blocked')
        if code in (401, 403, 407):
            return dict(result, state='credentials_or_access_required')
        if code != 200:
            return dict(result, state='error')
        content = (response.getheader('Content-Type') or '').split(';')[0].strip().lower()
        if not re.fullmatch(r'application/(?:[\w.-]+\+)?json', content):
            return dict(result, state='unexpected_content')
        if response.getheader('Content-Encoding', 'identity') != 'identity':
            return dict(result, state='unexpected_content')
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            return dict(result, state='too_large')
        if response.getheader('Content-Length') and len(raw) != int(response.getheader('Content-Length')):
            return dict(result, state='incomplete_response')
        rows = records(source, raw)
        if source == 'zenodo' and not all(rows):
            return dict(result, state='unexpected_schema', delay=max(delay, 60))
        return dict(result, state='first_page', hits=len(rows), records=rows,
                    response_sha256=hashlib.sha256(raw).hexdigest())
    except (HTTPException, OSError, ValueError, TypeError, RecursionError):
        # Do not print request objects, headers, credential challenges or response text.
        return dict(result, state='error', delay=max(60,result['delay']))
    finally:
        session.close()


def check_resume(folder, entries, sources):
    for name in ('plan.csv','search-log.csv','batch-history.jsonl','batch-status.csv','evidence'):
        if (folder/name).is_symlink():
            raise ValueError('Use a local batch directory without symbolic links')
    with (folder/'plan.csv').open(encoding='utf-8-sig', newline='') as stream:
        expected = plan.plans(entries, sources)
        actual = csv.reader(stream)
        if tuple(next(actual, [])) != plan.PLAN:
            raise ValueError('Invalid plan header')
        for row, job in zip_longest(actual, expected):
            if job is None or row != [plan.cell(s) for s in job]:
                raise ValueError('Inputs or plan changed. Choose a new output folder.')
    with (folder/'search-log.csv').open(encoding='utf-8-sig', newline='') as stream:
        if tuple(next(csv.reader(stream), [])) != LOG:
            raise ValueError('Invalid search log')


def history(folder):
    latest = {}
    paused = {}
    dblp = 0
    last = 0
    path = folder/'batch-history.jsonl'
    if path.exists():
        with path.open(encoding='utf-8') as f:
            for line in f:
                event = json.loads(line)
                src = event['source']
                key = (src, event['query'])
                when = event['time']
                last = max(last, when)
                paused[src] = max(paused.get(src,0), when + event['delay'])
                if src == 'dblp' and when > time.time() - 86400:
                    dblp += 1
                latest[key] = event
    return latest, paused, last, dblp


def write_status(folder, jobs, latest):
    totals = Counter()
    def rows():
        for pid, _, source, query, *_ in jobs:
            event = latest.get((source,query), {})
            state = event.get('state', 'manual' if source in MANUAL else 'pending')
            totals[state] += 1
            yield (pid, source, query, state, event.get('utc',''), event.get('hits',''),
                   event.get('evidence',''), event.get('note', MANUAL.get(source,'')))
    temp = folder/'batch-status.csv.tmp'
    plan.emit(temp, STATUS, rows())
    os.replace(temp, folder/'batch-status.csv')
    print('Problem rows · ' + ', '.join(f'{name} {count}' for name,count in sorted(totals.items())))


def run(args, entries, sources):
    folder = args.out
    latest, paused, last, dblp = history(folder)
    sent = 0
    seen = set()
    stopped = set()
    def jobs():
        return plan.plans(entries, sources)
    try:
        if not args.run:
            return
        for pid, _, source, query, url, *_ in jobs():
            key = source, query
            if sent >= args.limit:
                break
            if source not in args.sources or source in stopped or key in seen:
                continue
            prev = latest.get(key)
            if prev and (not args.retry or prev['state'] not in ('error','rate_limited','incomplete_response','unexpected_schema')):
                continue
            if time.time() < paused.get(source, 0) or (source=='dblp' and dblp >= 600):
                continue
            seen.add(key)
            time.sleep(max(0, last + INTERVAL - time.time()))
            result = request(source, url)
            sent += 1
            dblp += int(source=='dblp')
            last = time.time()
            utc = datetime.fromtimestamp(last, timezone.utc).isoformat(timespec='seconds')
            state = result['state']
            note = 'First metadata page only. Further pages and editions unchecked.'
            evidence = ''
            if state == 'first_page':
                digest = hashlib.sha256(plan.canonical([source,query])).hexdigest()
                evidence = 'evidence/'+digest+'.json'
                data = dict(source=source, query=query, utc=utc, records=result['records'],
                            response_sha256=result['response_sha256'])
                with (folder/evidence).open('x',encoding='utf-8') as f:
                    json.dump(data,f,ensure_ascii=False)
            else:
                stopped.add(source)
                note = state + (' HTTP ' + str(result['http']) if 'http' in result else '')
            delay = result['delay']
            if state != 'first_page':
                delay = max(delay,60)
            paused[source] = last + delay
            if delay:
                note += ' Pause until ' + datetime.fromtimestamp(last+delay,timezone.utc).isoformat(timespec='seconds')
            event = dict(source=source,query=query,state=state,utc=utc,time=last,delay=delay,
                         hits=result.get('hits',''),evidence=evidence,note=note)
            with (folder/'batch-history.jsonl').open('a',encoding='utf-8') as f:
                f.write(json.dumps(event)+'\n')
            latest[key] = event
            with (folder/'search-log.csv').open('a',encoding='utf-8',newline='') as log:
                row = (pid,source,query,utc,int(state=='first_page'),event['hits'],'',note,state)
                csv.writer(log).writerow([plan.cell(x) for x in row])
    finally:
        write_status(folder, jobs(), latest)
        print(f'{sent} metadata request(s). No full texts or submissions.')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--id')
    mode.add_argument('--catalogue',type=Path)
    p.add_argument('--title')
    p.add_argument('--phrase')
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--deny',type=Path)
    p.add_argument('--run',action='store_true',help='Send selected public query phrases to anonymous metadata APIs')
    p.add_argument('--sources',default='crossref,openalex,s2',help='Comma-separated source IDs. Available: '+', '.join(AUTO))
    p.add_argument('--limit',type=int,default=14,help='Maximum requests in this invocation')
    p.add_argument('--resume',action='store_true',help='Continue a matching plan in the same folder')
    p.add_argument('--retry',action='store_true',help='Revisit transient failures after their cooldown')
    args = p.parse_args(argv)
    args.sources = {s.strip() for s in args.sources.split(',')}
    if not args.sources <= AUTO.keys() or args.limit < 1:
        p.error('Select listed API sources and a positive limit')
    if args.retry and not (args.resume and args.run):
        p.error('Use --retry only with --run --resume')
    try:
        sources = registry(args.deny)
        if args.catalogue:
            if args.title or args.phrase:
                p.error('Use --title and --phrase only with --id')
            entries,held = plan.read_catalogue(args.catalogue)
        else:
            if not args.title:
                p.error('Provide a public title with --id')
            entries,held = [plan.problem(args.id,args.title,args.phrase or '')],[]
        if not entries or not all(map(public_problem,entries)):
            p.error('Check approved public records for private data or missing fields')
        if args.resume:
            check_resume(args.out, entries, sources)
        else:
            plan.build(args.out, entries, sources, held)
        (args.out/'evidence').mkdir(exist_ok=True)
        lock = args.out/'.batch.lock'
        with lock.open('x',encoding='ascii'):
            pass
        try:
            run(args, entries, sources)
        finally:
            lock.unlink()
    except (OSError, ValueError, TypeError, KeyError, csv.Error) as exc:
        p.exit(2, f'Batch stopped ({type(exc).__name__}). Check the approved inputs, host list, folder, lock and matching plan.\n')
    except KeyboardInterrupt:
        p.exit(130, 'Stopped. Reuse the command with --resume.\n')


if __name__ == '__main__':
    main()
