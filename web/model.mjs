import {counts} from './shared.mjs';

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
      {title:'Findings in the summaries',items:counts(rows,'outcome'),note:'Unclassified means CoolCode could not identify a finding from the wording. Open the report to check.'}
    ]
  };
}
