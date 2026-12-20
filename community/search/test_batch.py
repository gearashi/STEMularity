"""Offline fixtures for the portable first-page runner. No live API calls."""
import csv
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import socket
import sys
import tempfile
import unittest
import uuid
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import batch


class Response:
    def __init__(self,status=200,body=None,**headers):
        self.status = status
        self.headers = {'Content-Type':'application/json',**headers}
        self.body = body if isinstance(body,bytes) else json.dumps(body).encode()

    def getheader(self,name,default=None):
        return self.headers.get(name,default)

    def read(self,limit):
        return self.body[:limit]


class BatchTests(unittest.TestCase):
    def setUp(self):
        for method in ('getaddrinfo','create_connection','socket'):
            trap = patch.object(socket,method,side_effect=AssertionError('No network'))
            spy = trap.start()
            self.addCleanup(trap.stop)
            self.addCleanup(spy.assert_not_called)
        # Allow Windows to inherit the sandbox's ACL on a fresh, unique directory.
        self.root = Path(tempfile.gettempdir()) / ('stem-fixture-'+uuid.uuid4().hex)
        self.root.mkdir()
        self.addCleanup(self.clean_fixture)
        self.out = self.root/'plan with spaces'
        self.args = ['--id','math.demo','--title','Erdős series','--phrase','odd sums']
        factory = patch.object(batch,'HTTPSConnection')
        self.connect = factory.start()
        self.addCleanup(factory.stop)
        self.session = self.connect.return_value
        delay = patch.object(batch.time,'sleep')
        self.sleep = delay.start()
        self.addCleanup(delay.stop)

    def clean_fixture(self):
        for file in sorted(self.root.rglob('*'),reverse=True):
            self.assertTrue(file.resolve().is_relative_to(self.root.resolve()))
            file.rmdir() if file.is_dir() else file.unlink()
        self.root.rmdir()

    def call(self,*args):
        with redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
            batch.main(self.args + ['--out',str(self.out),*args])

    def read(self,name='batch-status.csv'):
        with (self.out/name).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))

    def states(self):
        return {r['source']:r['state'] for r in self.read()}

    def test_plan_and_resume(self):
        self.call()
        self.assertEqual(len(self.read()),15)
        self.assertEqual(sum(r['state']=='manual' for r in self.read()),3)
        self.assertEqual(self.read('search-log.csv'),[])
        self.connect.assert_not_called()
        self.session.getresponse.return_value = Response(body={'message':{'items':[]}})
        self.call('--resume','--run','--sources','crossref')
        self.assertEqual(self.states()['crossref'],'first_page')
        self.assertEqual(self.read('search-log.csv')[0]['hits'],'0')
        self.assertEqual(self.states()['s2'],'pending')
        self.assertEqual(self.connect.call_args.args[0],'api.crossref.org')
        verb,target = self.session.request.call_args.args
        self.assertEqual(verb,'GET')
        self.assertIn('odd%20sums',target)
        self.assertNotIn('Authorization',self.session.request.call_args.kwargs['headers'])
        self.call('--resume','--run','--retry','--sources','crossref')
        self.connect.assert_called_once()

    def test_first_pages_and_projection(self):
        self.session.getresponse.side_effect = [
            Response(body={'results':[{'id':'https://openalex.org/W1','title':'Series','publication_year':2011,
                          'abstract':'discard me','url':'https://not-a-result.invalid/'}]}),
            Response(body={'data':[{'paperId':'p','title':'A title','externalIds':{'ArXiv':'1001.0001'}}]}),
            Response(body={'message':{'items':[{'DOI':'10.1234/odd','title':['An example'],'issued':{'date-parts':[[2020]]}}]}}),
        ]
        self.call('--run')
        self.assertEqual(self.session.request.call_count,3)
        self.assertGreater(self.sleep.call_args.args[0],3)
        records = [json.loads((self.out/r['evidence']).read_bytes()) for r in self.read() if r['evidence']]
        self.assertEqual(records[0]['records'][0],{'source_id':'W1','title':'Series','year_or_date':'2011'})
        self.assertEqual(records[1]['records'][0]['arxiv'],'1001.0001')
        self.assertEqual(records[2]['records'][0]['doi'],'10.1234/odd')
        self.assertFalse(any('discard me' in str(r) or 'not-a-result' in str(r) for r in records))
        self.assertTrue(all(len(r['response_sha256'])==64 for r in records))
        self.assertEqual(self.read('still-to-fetch.csv'),[])

    def test_zenodo_editions_resume_and_minimal_fields(self):
        hits = [
            {'id': 10, 'metadata': {'title':'Odd sums', 'publication_date':'2020-10-10',
                                   'creators':[{'name':'Author A'}], 'doi':'10.5281/zenodo.10'},
             'links': {'self':'https://example.invalid'}, 'files':[{'key':'private.pdf'}]},
            {'id': '11', 'metadata': {'title':'Revised', 'creators':[{'person_or_org':{'name':'Author B'}}]},
             'pids':{'doi':{'identifier':'https://doi.org/10.5281/zenodo.11'}}, 'conceptdoi':'10.5281/zenodo.9'},
            {'id': 12, 'metadata':{'title':'No version DOI'}, 'conceptdoi':'10.5281/zenodo.9'},
        ]
        self.session.getresponse.return_value = Response(body={'hits':{'hits':hits}})
        self.call('--run','--sources','zenodo')
        self.call('--run','--resume','--sources','zenodo')
        self.connect.assert_called_once()
        self.assertEqual(self.connect.call_args.args[0],'zenodo.org')
        self.assertEqual(self.session.request.call_args.args,('GET','/api/records?q=odd%20sums&size=25&sort=bestmatch'))
        row, = [r for r in self.read() if r['source']=='zenodo']
        self.assertEqual((row['state'],row['hits']),('first_page','3'))
        self.assertEqual(json.loads((self.out/row['evidence']).read_bytes())['records'],[
            {'source_id':'10','title':'Odd sums','year_or_date':'2020-10-10','first_author':'Author A','doi':'10.5281/zenodo.10'},
            {'source_id':'11','title':'Revised','first_author':'Author B','doi':'10.5281/zenodo.11'},
            {'source_id':'12','title':'No version DOI'},
        ])

    def test_zenodo_denylist_and_unsupported_record(self):
        deny = self.root/'deny.txt'
        deny.write_text('zenodo.org\n', encoding='utf8')
        with self.assertRaises(SystemExit):
            self.call('--run','--sources','zenodo','--deny',str(deny))
        self.connect.assert_not_called()
        self.assertFalse(self.out.exists())
        self.session.getresponse.return_value = Response(body={'hits':{'hits':[{'id':7},{}]}})
        self.call('--run','--sources','zenodo')
        self.assertEqual(self.states()['zenodo'],'unexpected_schema')
        self.assertEqual(list((self.out/'evidence').iterdir()),[])
        self.assertEqual(batch.records('zenodo',b'{"hits":{"hits":[]}}'),[])

    def test_problem_aliases_share_lookups_and_resume(self):
        path = self.root/'approved.csv'
        path.write_text('id,name,search_phrase,search_eligible\na,First,A,yes\nb,Second,A,yes\nc,Third,B,no\nd,Fourth,C,yes\n',encoding='utf8')
        self.args = ['--catalogue',str(path)]
        self.session.getresponse.return_value = Response(body={'results':[]})
        self.call('--run','--sources','openalex','--limit','1')
        self.assertEqual(len(self.read('held.csv')),1)
        self.assertEqual(len(self.read()),45)
        evidence = [r['evidence'] for r in self.read() if r['evidence']]
        self.assertEqual(len(evidence),2)
        self.assertEqual(evidence[0],evidence[1])
        self.call('--run','--sources','openalex','--resume')
        self.assertEqual(len(self.read('search-log.csv')),2)
        self.assertEqual(self.session.request.call_count,2)

    def test_denials_and_plan_tampering(self):
        deny = self.root/'deny.txt'
        deny.write_text('openalex.org\n',encoding='utf8')
        with self.assertRaises(SystemExit):
            self.call('--run','--deny',str(deny))
        self.assertFalse(self.out.exists())
        self.call()
        path = self.out/'plan.csv'
        path.write_bytes(path.read_bytes().replace(b'api.crossref.org',b'example.invalid'))
        with self.assertRaises(SystemExit):
            self.call('--run','--resume')
        self.connect.assert_not_called()

    def test_protected_routes_and_private_inputs(self):
        for bad in ('arxiv','zbmath','openaire','https://example.invalid'):
            with self.assertRaises(SystemExit):
                self.call('--run','--sources',bad)
        for bad in ('a@example.org','password=hidden','https://example.org','token%3Dhi'):
            self.args[-1]=bad
            with self.assertRaises(SystemExit):
                self.call('--run')
        for bad in ('https://arxiv.org/abs/0001.1234','http://api.crossref.org','https://api.crossref.org@evil.invalid'):
            with self.assertRaises(ValueError):
                batch.request('crossref',bad)
        self.connect.assert_not_called()

    def test_redirects_and_credential_challenges(self):
        self.session.getresponse.side_effect = [
            Response(302,Location='https://example.invalid'),
            Response(401), Response(403),
        ]
        self.call('--run')
        self.assertEqual(self.states()['openalex'],'redirect_blocked')
        self.assertEqual(self.states()['s2'],'credentials_or_access_required')
        self.call('--run','--resume','--retry')
        self.assertEqual(self.session.request.call_count,3)
        self.assertEqual(list((self.out/'evidence').iterdir()),[])

    def test_rate_limit_persists(self):
        self.session.getresponse.side_effect = [
            Response(429,**{'Retry-After':'3600'}), Response(body={'results':[]}),
        ]
        with patch.object(batch.time,'time',return_value=1740000000):
            self.call('--run','--sources','openalex')
            self.call('--resume','--run','--retry','--sources','openalex')
            self.assertEqual(self.states()['openalex'],'rate_limited')
            self.session.request.assert_called_once()
        with patch.object(batch.time,'time',return_value=1740003601):
            self.call('--resume','--run','--retry','--sources','openalex')
            self.assertEqual(self.states()['openalex'],'first_page')
            self.assertEqual(self.session.request.call_count,2)

    def test_non_metadata_and_transport_failures(self):
        self.session.getresponse.side_effect = [
            Response(200,b'login',**{'Content-Type':'text/html'}),
            Response(body={'invalid':[]}), TimeoutError('PRIVATE MESSAGE'),
        ]
        self.call('--run')
        self.assertEqual(self.states()['openalex'],'unexpected_content')
        self.assertEqual(self.states()['s2'],'error')
        self.assertEqual(self.states()['crossref'],'error')
        self.assertNotIn('PRIVATE MESSAGE',(self.out/'batch-history.jsonl').read_text())
        self.assertTrue(all(r['hits']=='' for r in self.read()))

    def test_fixture_shapes(self):
        fixtures = {
            'hal': {'response':{'docs':[{'title_s':['Notes']}] }},
            'europepmc': {'resultList':{'result':[{'title':'Notes'}]}},
            'doaj': {'results':[{'bibjson':{'title':'Notes'}}]},
            'datacite': {'data':[{'attributes':{'titles':[{'title':'Notes'}]}}]},
            'dblp': {'result':{'hits':{'hit':[{'info':{'title':'Notes'}}]}}},
            'inspire': {'hits':{'hits':[{'metadata':{'titles':[{'title':'Notes'}]}}]}},
            'osti': [{'title':'Notes'}],
            'loc': {'results':[{'title':'Notes'}]},
        }
        for source,fixture in fixtures.items():
            self.assertEqual(batch.records(source,json.dumps(fixture).encode()),[{'title':'Notes'}])
        self.assertEqual(batch.records('dblp',b'{"result":{"hits":{"@total":"0"}}}'),[])


if __name__ == '__main__':
    unittest.main()
