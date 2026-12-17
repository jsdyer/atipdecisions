import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {decisionCSV, decisionSource} from '../web/model.mjs';

const origin = 'https://www.oic-ci.gc.ca';
const index = origin + '/en/decisions';
const listing = {summary:'',title:'Library and Archives Canada, 5822-07240', source_url:origin};
const direct = {summary:'',title:'Report', source_url:origin+'/en/resources/reports-publications/annexes#h1'};

test('listing-only titles use a public file reference and direct documents retain anchors', () => {
  const lookup = {document:'', listing:index+'?search_api_fulltext=5822-07240'};
  for (const source_url of [origin, origin+'/', origin+'#', '#', '', null, index, index+'/final-reports/',
                            'https://example.org/en/decisions/file', origin+'@example.org/en/file']) {
    assert.deepEqual(decisionSource({...listing,source_url}),lookup);
  }
  assert.deepEqual(decisionSource(direct), {document:direct.source_url, listing:''});
  for (const number of ['A-2024-000359','117-2023-797','CIRNAC-A-2024-00089']) {
    assert.equal(decisionSource({title:'Institution, '+number}).listing,index+'?search_api_fulltext='+number);
  }
  const title = 'Access & privacy + reports';
  const url = new URL(decisionSource({title}).listing);
  assert.deepEqual([...url.searchParams], [['search_api_fulltext', title]]);
  assert.equal(decisionSource({}).listing,index);
});

test('each exported row separates search and original document without changing captured data', () => {
  const rows = [direct, listing];
  const saved = structuredClone(rows);
  const csv = decisionCSV(rows, [{key:'title', label:'Title'}]);
  assert.equal(csv, [
    '"Title","Summary","Original report","Official listing search"',
    '"Report","","'+direct.source_url+'",""',
    '"'+listing.title+'","","","'+index+'?search_api_fulltext=5822-07240"'
  ].join('\r\n'));
  assert.deepEqual(rows, saved);
});

test('all current and historic records and change examples have a usable link', () => {
  const load = name => readFileSync(new URL('../'+name, import.meta.url));
  const versions = [JSON.parse(load('data/current.json')),
    ...JSON.parse(load('data/history.json')).map(entry => JSON.parse(gunzipSync(load(entry.file))))];
  for (const version of versions) {
    const examples = (version.changes?.examples || []).flatMap(e => [e.before, e.after]).filter(Boolean);
    for (const row of [...version.records, ...examples]) {
      const source = decisionSource(row);
      assert.notEqual(Boolean(source.document), Boolean(source.listing));
      if (source.document) {
        assert.equal(source.document, row.source_url);
        assert.ok(new URL(source.document).pathname.startsWith('/en/'));
      } else {
        assert.ok(source.listing.startsWith(index+'?search_api_fulltext='));
        assert.ok(new URL(source.listing).searchParams.get('search_api_fulltext'));
      }
    }
  }
});
