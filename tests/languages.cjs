// Run with node --test tests/languages.cjs
const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const path = require('node:path');
test('startup publishes a language dictionary for every menu choice', () => {
  const read = file => fs.readFileSync(path.join(__dirname, '../static', file), 'utf8');
  const window = {};
  vm.runInNewContext(read('js/translations.js'), { window });
  const menu = read('index.html').split('id="lang-select"')[1].split('</select>')[0];
  const codes = Array.from(menu.matchAll(/option value="([^"]+)"/g), m => m[1]);
  assert.equal(codes.length, 11);
  for (const code of codes) assert.ok(window.I18N[code]?.run_agent, code);
});
