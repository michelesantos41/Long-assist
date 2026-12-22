const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'index.html'), 'utf8');
const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(x => x[1]);
assert.equal(ids.length, new Set(ids).size);
class E {
  constructor() {
    this.children = []; this.classList = {add(){},remove(){},toggle(){}};
    this.style = {}; this.dataset = {}; this.textContent = '';
    this.parentElement = {setAttribute(){}};
  }
  append(...x){this.children.push(...x)}
  appendChild(x){this.children.push(x);return x}
  replaceChildren(...x){this.children=x}
  addEventListener(){}
}
const el = Object.fromEntries(ids.map(x => [x, new E()]));
const document = {getElementById:id=>el[id],querySelectorAll:()=>[],createElement:()=>new E(),createTextNode:s=>s};
const ctx = vm.createContext({document,window:{scrollTo(){}},setTimeout:()=>0,clearTimeout(){},console});
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], ctx);
const run = code => vm.runInContext(code, ctx);
assert.equal(run('freeDocks().length'),2);
assert.equal(run('freeDrivers().length'),3);
assert.equal(run('remain()'),6550);
assert.match(run('answer("Quais docas estão liberadas?")'),/Doca 03, Doca 07/);
run('checkIn();assign(3)');
assert.equal(run('state.queue'),0);
assert.equal(run('freeDocks().length'),1);
run('advance()');
assert.equal(run('state.processed'),19200);
assert.match(run('answer("Quantos pacotes foram processados?")'),/19\.200/);
assert.match(run('answer("Preciso de apoio de motorista. Simule uma solicitação.")'),/aguardando aprovação/);
assert.equal(run('freeDrivers().length'),2);
run('advance();advance()');
assert.equal(run('state.processed'),20700);
assert(run('freeDocks().length') > 1);
run('state=initial();render();welcome()');
assert.equal(run('state.processed'),18450);
assert.equal(run('freeDrivers().length'),3);
console.log('Testes de lógica do assistente aprovados.');
