"""Collect the public decision listing, checking identities across pages and releases."""
from collections import Counter
import argparse
import concurrent.futures
import json
import re
import time
from urllib.parse import urlencode

from common import ROOT, save
import source

INDEX = source.OIC + '/en/decisions'
REPORTS = INDEX + '/final-reports'
MAX_SEARCHES = 8


def merge(rows, unique):
    for row in rows:
        identity = row['id']
        if identity in unique and unique[identity] != row:
            raise ValueError(f'Conflicting listings for {identity}. Review the source before publishing.')
        unique[identity] = row


def recover_reports(unique, expected, dates, previous, missing_dates):
    """Use search only to locate an official listing for an independently indexed URL."""
    repeated_years = {day[:4] for day in missing_dates}
    seen = {row['source_url'] for row in unique.values()}
    prior = {row['source_url']: row['id'] for row in previous if row['id'] not in unique}
    candidates = []
    for url in dates.keys() - seen:
        match = re.search(r'-(\d{4})-oic-(\d+)$', url)
        if not match or not url.startswith(REPORTS + '/'):
            continue
        year, number = match.groups()
        if url in prior or year in repeated_years:
            candidates.append((url not in prior, url, year, number))

    for _, url, year, number in sorted(candidates)[:MAX_SEARCHES]:
        if len(unique) >= expected:
            break
        # The search can return partial matches in arbitrary order. Neither a
        # matching citation nor a similar title establishes the record identity.
        query = urlencode({'year': year, 'search_api_fulltext': number})
        time.sleep(.3)
        results, _, _ = source.parse_oic(source.get(INDEX + '?' + query))
        exact = [r for r in results if r['source_url'] == url and r['listing_date'] in missing_dates]
        if not exact:
            continue
        ids = {r['id'] for r in exact}
        if len(ids) != 1 or (url in prior and prior[url] not in ids):
            raise ValueError('Inconsistent decision identifier for a final report')
        merge(exact, unique)


def capture(previous=()):
    first, last, expected = source.parse_oic(source.get(INDEX + '?page=0'))
    if not first or not expected or not 0 <= last < 500:
        raise ValueError('Missing decision count or unexpected pagination')
    width = len(first)
    if last != (expected - 1) // width:
        raise ValueError('Unexpected number of decision pages')

    def pages(indices, ascending=False):
        def page(index):
            time.sleep(.3)
            sort = 'sort_bef_combine=field_release_date_ASC&' if ascending else ''
            rows, _, total = source.parse_oic(source.get(f'{INDEX}?{sort}page={index}'))
            if len(rows) != min(width, expected - index * width) or total != expected:
                raise ValueError('Decision pagination changed during capture')
            return rows

        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            yield from pool.map(page, indices)

    listings = list(first)
    for part in pages(range(1, last + 1)):
        listings.extend(part)
    days = [r['listing_date'] for r in listings]
    if days != sorted(days, reverse=True):
        raise ValueError('Unexpected order of the public decision listing')

    unique = {}
    merge(listings, unique)
    slots = Counter(days)

    def missing():
        return slots - Counter(r['listing_date'] for r in unique.values())

    if len(unique) < expected:
        # Within a date the Commissioner can repeat an ID on two pages. In
        # reverse order only the pages that span those dates need rechecking.
        affected = missing()
        reverse_days = days[::-1]
        indices = sorted({i // width for i, day in enumerate(reverse_days) if day in affected})
        for index, part in zip(indices, pages(indices, ascending=True), strict=True):
            if [r['listing_date'] for r in part] != reverse_days[index * width:(index + 1) * width]:
                raise ValueError('Decision dates changed between pagination passes')
            merge([r for r in part if r['listing_date'] in affected], unique)

    (source.ROOT / 'final-reports.html').unlink(missing_ok=True)
    dates = source.decision_dates()
    if not dates:
        raise ValueError('No dates in the separate final reports index')
    if len(unique) < expected:
        recover_reports(unique, expected, dates, previous, missing())
    if missing():
        raise ValueError('Missing public decision listings by date: ' + str(dict(missing())))
    for row in unique.values():
        row['decision_date'] = dates.get(row['source_url'])
    # The order of decisions published on a single date varies with pagination.
    rows = sorted(unique.values(), key=lambda r: (r['listing_date'], int(r['id'][4:])), reverse=True)
    return {'rows': rows, 'source_reported_count': expected}


def verify_coverage(rows, expected, previous):
    if not rows or len(rows) != expected or len({r['id'] for r in rows}) != expected:
        raise ValueError(f'Expected {expected} distinct decisions. Retaining the previous capture.')
    missing = {r['id'] for r in previous} - {r['id'] for r in rows}
    if missing:
        sample = ', '.join(sorted(missing)[:5])
        raise ValueError(f'{len(missing)} prior decision IDs disappeared ({sample}). Review removals before publishing.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', action='store_true')
    args = parser.parse_args()
    path = ROOT / 'data/current.json'
    previous = json.loads(path.read_text())['records'] if path.exists() else []
    data = json.loads((source.ROOT / 'atipdecisions.json').read_text()) if args.seed else capture(previous)
    rows = data['rows']
    expected = data.get('source_reported_count', data.get('expected_count', len(rows)))
    verify_coverage(rows, expected, previous)
    for row in rows:
        row['year'] = row['listing_date'][:4]
        row['issues'] = sorted(set(row['issues'] + ['Act section ' + s for s in row['sections']]))
    warnings = ['Selected published reports are not the complete universe of access complaints. Issue tags are summary-keyword aids; original reports control interpretation.']
    save(rows, sources=[
        {'label': 'Information Commissioner decisions', 'url': INDEX},
        {'label': 'Final reports and decision dates', 'url': REPORTS},
        {'label': 'Quarterly complaint statistics (different denominator)', 'url': source.OIC + '/en/information-commissioners-guidance/quarterly-statistics'}
    ], coverage=f"{len(rows):,} distinct published decisions · source reports {expected:,} · listing dates {min(r['listing_date'] for r in rows)} to {max(r['listing_date'] for r in rows)}",
        warnings=warnings, extra={'source_reported_count': expected, 'coverage_complete': True})


if __name__ == '__main__':
    main()
