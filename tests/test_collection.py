"""A tied date can displace an entire report in both page orders."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import collect
import source

URL = collect.REPORTS + '/example-re-2024-oic-39'
LOOKUP = 'year=2024&search_api_fulltext=39'


def listing(identity, day=11, url='#'):
    return f'''<article class="decisions" data-history-node-id="{identity}">
        <h3 class="decision-title"><a href="{url}">Decision {identity}</a></h3>
        <span class="decision-date-day">Jul {day}<br>2024</span>
    </article>'''


def results(*rows, count=8):
    return (f'<h2>{count} decisions found</h2><a rel="last" href="?page=3">Last</a>'
            + ''.join(rows)).encode()


class CollectionTests(unittest.TestCase):
    def setUp(self):
        tied = listing(5)
        self.pages = {
            'page=0': results(listing(8, 13), listing(7, 13)),
            'page=1': results(listing(6, 12), tied),
            'page=2': results(tied, listing(3)),
            'page=3': results(listing(2, 10), listing(1, 10)),
            'sort_bef_combine=field_release_date_ASC&page=1': results(tied, listing(3)),
            'sort_bef_combine=field_release_date_ASC&page=2': results(tied, listing(6, 12)),
            LOOKUP: results(listing(39), listing(4, url=URL), count=2),
        }
        self.root = tempfile.TemporaryDirectory()
        self.addCleanup(self.root.cleanup)
        self.enterContext(patch.object(source, 'ROOT', Path(self.root.name)))
        self.enterContext(patch.object(collect.time, 'sleep'))
        self.enterContext(patch.object(source, 'decision_dates', return_value={URL: '2024-07-09'}))
        self.requests = self.enterContext(patch.object(
            source, 'get', side_effect=lambda url: self.pages[url.split('?')[1]]))

    def test_independent_report_and_exact_listing_agree(self):
        capture = collect.capture([])
        rows = capture['rows']
        self.assertEqual(capture['source_reported_count'], 8)
        self.assertEqual({r['id'] for r in rows}, {f'oic-{i}' for i in range(1, 9)})
        recovered = next(r for r in rows if r['id'] == 'oic-4')
        self.assertEqual(recovered['decision_date'], '2024-07-09')
        self.assertEqual(recovered['listing_date'], '2024-07-11')
        self.assertEqual(self.requests.call_count, 7)
        self.assertEqual(collect.capture(rows), capture)

    def test_reverse_order_can_recover_a_non_report_without_search(self):
        self.pages['sort_bef_combine=field_release_date_ASC&page=2'] = results(listing(4), listing(6, 12))
        self.assertEqual(len(collect.capture([])['rows']), 8)
        self.assertEqual(self.requests.call_count, 6)

    def test_unmatched_alias_wrong_date_and_multiple_candidates_are_not_guesses(self):
        for candidates in ([listing(4)], [listing(4, 12, URL)],
                           [listing(4, url=URL), listing(39, url=URL)]):
            self.pages[LOOKUP] = results(*candidates)
            with self.subTest(candidates=candidates), self.assertRaises(ValueError):
                collect.capture([])

    def test_sources_with_contradictory_node_id_or_total_block_the_capture(self):
        self.pages['page=2'] = results(listing(5, url=URL), listing(3))
        with self.assertRaisesRegex(ValueError, 'Conflicting listings'):
            collect.capture([])
        for page in (results(listing(5)), results(listing(5), listing(3), count=9)):
            self.pages['page=2'] = page
            with self.assertRaisesRegex(ValueError, 'pagination'):
                collect.capture([])

    def test_alternate_results_must_preserve_dates_and_prior_ids(self):
        with self.assertRaisesRegex(ValueError, 'identifier'):
            collect.capture([{'source_url': URL, 'id': 'oic-99'}])
        self.pages['sort_bef_combine=field_release_date_ASC&page=1'] = results(listing(4, 10), listing(3))
        with self.assertRaisesRegex(ValueError, 'dates changed'):
            collect.capture([])

    def test_equal_total_cannot_hide_lost_identity(self):
        old = [{'id': 'oic-1'}, {'id': 'oic-2'}]
        collect.verify_coverage(old[::-1], 2, old)
        for new, count in ((old, 3), (old[:1] * 2, 2), (old[1:] + [{'id': 'oic-3'}], 2)):
            with self.subTest(new=new), self.assertRaises(ValueError):
                collect.verify_coverage(new, count, old)

    def test_invalid_node_ids_rejected(self):
        for invalid in ('', '1.5', '0', 'undefined'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                source.parse_oic(results(listing(invalid)))
