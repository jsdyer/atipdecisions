import test from 'node:test';import assert from 'node:assert/strict';
import {analyse} from '../web/model.mjs';
test('listing date never fills an unknown decision date',()=>{const a=analyse([{institution:'X',year:'2026',listing_date:'2026-01-01',decision_date:null,outcome:'Not classified from summary'}],{},{});assert.equal(a.metrics[2].value,0);assert.equal(a.metrics[3].value,0);});

import {indexedRows} from '../web/model.mjs';
import {filterRows} from '../web/shared.mjs';
test('joint reports match either named institution and unnamed reports stay searchable',()=>{
 const rows=indexedRows([{institutions:['A','B'],year:'2025'},{institutions:[],year:'2025'}]);
 assert.equal(analyse(rows).metrics[1].value,2);
 assert.deepEqual(analyse(rows).panels[0].items.map(x=>x.label),['A','B']);
 for(const name of ['A','B','Not named']){
  assert.equal(filterRows(rows,{facets:{institutions:name}}).length,1);
 }
});
