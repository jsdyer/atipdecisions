import {counts, csv} from './shared.mjs';

const OIC = 'https://www.oic-ci.gc.ca';
const decisions = OIC + '/en/decisions';

// In every archived version, the Commissioner's href="#" was resolved to
// the origin. Keep the immutable capture intact and interpret it at read time.
export function decisionSource(row) {
  let url;
  try { url = new URL(row.source_url); } catch { /* No direct document. */ }
  const path = url?.pathname.replace(/\/+$/, '');
  if (url?.origin === OIC && !url.username && !url.password && path.startsWith('/en/')
      && !['/en/decisions', '/en/decisions/final-reports', '/en/search-results'].includes(path)) {
    return {document: url.href, listing: ''};
  }
  // Use only public source text, never a visitor's query or filter choices.
  const title = row.title?.trim() || '';
  const reference = title.match(/,\s*([a-z0-9]+(?:-[a-z0-9]+)+)$/i)?.[1];
  const lookup = new URL(decisions);
  if (title) lookup.searchParams.set('search_api_fulltext', reference || title);
  return {document: '', listing: lookup.href};
}

export function decisionCSV(rows, columns) {
  const records = rows.map(row => ({...row, ...decisionSource(row)}));
  return csv(records, [...columns, {key:'summary', label:'Summary'},
    {key:'document', label:'Original report'}, {key:'listing', label:'Official listing search'}]);
}

export function present(rows) { return rows; }

// Preserve a filter for reports with no named institution, without treating
// that label as a department or grouping unrelated departments together.
export function indexedRows(rows) {
  return rows.map(row => ({
    ...row,
    institutions: row.institutions?.length ? row.institutions : ['Not named']
  }));
}

export function analyse(rows) {
  const year = counts(rows,'year').sort((a,b)=>a.label.localeCompare(b.label));
  const institutions = counts(rows,'institutions').filter(x=>x.label!=='Not named');
  return {
    metrics: [
      {label:'Matching reports',value:rows.length,note:'Selected federal decisions'},
      {label:'Named institutions',value:institutions.length,note:'Distinct names in the index'},
      {label:'Known decision dates',value:rows.filter(r=>r.decision_date).length,note:'Other reports have a listing date only'},
      {label:'Recognized findings',value:rows.filter(r=>r.outcome!=='Not classified from summary').length,note:'Matched phrases in the summaries'}
    ],
    panels: [
      {title:'Most frequently named institutions',items:institutions,note:'Up to 12 names. A report can name several institutions. These counts cannot measure complaint rates.'},
      {type:'line',title:'Reports by listing year',items:year,note:'Listing years can differ from decision years.'},
      {title:'Findings in the summaries',items:counts(rows,'outcome'),note:'Unclassified means CoolCode could not identify a finding from the wording. Select a title to check the source.'}
    ]
  };
}
