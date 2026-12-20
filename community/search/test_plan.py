"""Offline fixtures. Run python -I -B -X utf8 test_plan.py locally."""
import csv
import io
import json
import socket
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0,str(Path(__file__).resolve().parent))
import plan

class PlanChecks(unittest.TestCase):
    def setUp(self):
        for method in ('getaddrinfo','create_connection','socket'):
            trap = patch.object(socket,method,side_effect=AssertionError('network'))
            spy=trap.start()
            self.addCleanup(trap.stop)
            self.addCleanup(spy.assert_not_called)

    def test_single_problem(self):
        rows = list(plan.plans([plan.problem('demo.series','Square summable complex series')],plan.providers()))
        self.assertEqual(len(rows),15)
        self.assertEqual(len({r[2] for r in rows}),15)
        self.assertEqual(sum(r[2]=='zenodo' for r in rows),1)
        self.assertTrue(all(r[6]=='pending' for r in rows))
        self.assertEqual(rows[0][2:5],('arxiv','all:"Square summable complex series"',''))
        self.assertTrue(all(urlsplit(r[4]).scheme=='https' for r in rows[1:]))
        self.assertTrue(all('arxiv.org' not in r[4] for r in rows))

    def test_safe_query_and_bibliographic_characters(self):
        q='Erdős & P + Q? x=5 #16'
        sources={s['id']:s for s in plan.providers()}
        self.assertEqual(parse_qs(urlsplit(plan.link(sources['openaire'],q)).query)['search'],[q])
        self.assertEqual(urlsplit(plan.link(sources['dblp'],q)).netloc, 'api.dblp.org')
        z = urlsplit(plan.link(sources['zenodo'], q))
        self.assertEqual((z.netloc,z.path),('zenodo.org','/api/records'))
        self.assertEqual(parse_qs(z.query),{'q':[q], 'size':['25'], 'sort':['bestmatch']})
        self.assertNotIn('/',urlsplit(plan.link(sources['doaj'],'X/Y')).path.split('/articles/')[1])
        self.assertEqual(plan.query_text(r'$\Theta$'), '$ Theta$')
        for src in sources.values():
            u=urlsplit(plan.link(src,q))
            self.assertFalse(u.fragment)
            self.assertEqual(u.netloc,urlsplit(src['template']).netloc)
            self.assertFalse(u.username or u.password)
            self.assertFalse(set(parse_qs(u.query)) & {'api_key','key','x','token','callback','next'})

    def test_refuse_links_and_protect_spreadsheets(self):
        for value in ['','https://example.invalid','a//c','ftp://example.invalid','https%253A%252F%252Fexample.invalid','key=value','some\u200bthing','abc%0Dfoo']:
            with self.assertRaises(ValueError):
                plan.problem('x',value)
        for pid in ['../out','candidate;run','id\\example','email@example.invalid','a' * 200]:
            with self.assertRaises(ValueError):
                plan.problem(pid,'series')
        for s in ['=1+1','@topic','-1','+1','  =5']:
            self.assertEqual(plan.cell(s), "'"+s)

    def test_optional_denial_stops_before_output(self):
        with patch.object(Path,'read_text',return_value='# example\nOPENALEX.org.\tblocked\n'):
            with self.assertRaisesRegex(ValueError,'denied'):
                plan.providers('fixture.txt')
        for s in ['\n','bad:host','https://example.invalid']:
            with patch.object(Path,'read_text',return_value=s):
                with self.assertRaises(ValueError):
                    plan.providers('fixture.txt')

    def test_pin(self):
        rows=plan.providers()
        rows[0]['template']='https://example.invalid/?q={query}'
        with patch.object(Path,'read_bytes',return_value=json.dumps(rows).encode()):
            with self.assertRaisesRegex(ValueError,'changed'):
                plan.providers()

    def test_existing_directory_not_reused(self):
        with self.assertRaises(FileExistsError):
            plan.build(plan.HERE,[plan.problem('demo','series')],plan.providers())

    def test_catalogue_opt_in(self):
        raw='id,name,search_phrase,search_eligible\nmath.a,A series,a | b | a,yes\nmath.b,B series,b,no\nmath.c,C series,c,\n'
        with patch.object(Path,'open',return_value=io.StringIO(raw)):
            accepted,held=plan.read_catalogue('fixture.csv')
        self.assertEqual(accepted,[('math.a','A series',['a','b'])])
        self.assertEqual([r[0] for r in held],[3,4])
        with patch.object(Path,'open',return_value=io.StringIO(raw+'math.a,A series,z,yes\n')):
            with self.assertRaisesRegex(ValueError,'Duplicate'):
                plan.read_catalogue('fixture.csv')

    def test_cli(self):
        out={}
        def intercept(file,header,rows):
            out[file.name]=(tuple(header),list(rows))
        with patch.object(Path,'mkdir') as mkdir,patch.object(plan,'emit',side_effect=intercept),redirect_stdout(io.StringIO()):
            plan.main(['--id','demo.example','--title','Graph coloring','--out','plan'])
        mkdir.assert_called_once_with(parents=True,exist_ok=False)
        self.assertEqual(out['plan.csv'][0],plan.PLAN)
        self.assertEqual(len(out['plan.csv'][1]),15)
        self.assertEqual(len(out['sources.csv'][1]),14)
        self.assertEqual(out['still-to-fetch.csv'][1],[])
        self.assertEqual(out['held.csv'][1],[])
        self.assertEqual(out['search-log.csv'][1],[])

if __name__=='__main__':
    unittest.main()
