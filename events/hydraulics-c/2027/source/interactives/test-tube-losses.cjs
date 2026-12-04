'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const nodes = {};
function querySelector(id) {
  return nodes[id] ||= {
    querySelector, addEventListener(name,handler) {this[name]=handler;},
    get selectedOptions(){return [{textContent:this.value}];}
  };
}
const form=querySelector('#test-settings');
form.elements={constraint:{value:'flow'}};
querySelector('#flow').value='2';
querySelector('#pressure').value='160';
const script=fs.readFileSync(path.join(__dirname,'runtime/tube-losses.js'),'utf8');
vm.runInNewContext(script,{document:{querySelector}});
const verdict=()=>nodes['#verdict'].textContent;
assert.match(verdict(),/16 times/);
nodes['#routes'].value='device';
nodes['#routes'].change();
form.change();
assert.match(verdict(),/3.54 times/);
assert.match(verdict(),/0.19 N/);
assert.equal(nodes['#result-wide'].textContent,'377 Pa');
assert.equal(nodes['#result-narrow'].textContent,'1337 Pa');
nodes['#flow'].value='6';
form.change();
assert.equal(nodes['#result-narrow'].textContent,'Outside model');
form.elements.constraint.value='pressure';
form.change();
assert.match(verdict(),/3.54 times/);
nodes['#routes'].value='equal';
form.change();
assert.match(verdict(),/16 times/);
console.log('Equal-length and device route pressure, flow, hand force and model-limit checks passed.');
