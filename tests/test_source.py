import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from source import outcome
class SourceTests(unittest.TestCase):
 def test_literal_findings_do_not_turn_negation_into_well_founded(self):self.assertEqual(outcome('The complaint was not well-founded.'),'not well founded');self.assertEqual(outcome('The complainant argued it was well founded.'),'Not classified from summary')

class SourceLinkTests(unittest.TestCase):
 def parse(self,heading):
  from source import parse_oic
  raw=f'''<h2>1 decisions found</h2>
  <article class="decisions teaser row" data-history-node-id="2721">
    <h3 class="decision-title">{heading}</h3>
    <div class="decision-date-day">Jul 11<br>2024</div>
  </article>'''.encode()
  rows,_,total=parse_oic(raw)
  self.assertEqual(total,len(rows))
  return rows[0]

 def test_in_place_and_plain_titles_share_the_stable_origin_marker(self):
  from source import OIC
  row=self.parse('<a href="#">Example, 5822-07240</a>')
  self.assertEqual(row['source_url'],OIC)
  self.assertEqual(row['id'],'oic-2721')
  self.assertEqual(self.parse('Example, 5822-07240'),row)
  self.assertEqual(self.parse('<a>Example, 5822-07240</a>'),row)

 def test_real_document_is_preserved_and_missing_title_is_not_silently_dropped(self):
  from source import OIC
  path='/en/decisions/final-reports/example#section'
  self.assertEqual(self.parse(f'<a href="{path}">Title</a>')['source_url'],OIC+path)
  for markup in ('', '<a href="https://example.org/en/report">Title</a>'):
   with self.assertRaises(ValueError):self.parse(markup)
