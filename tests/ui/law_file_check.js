const fs = require('fs');
const path = require('path');
const vm = require('vm');

const [uiDir, given] = process.argv.slice(2);
const window = { addEventListener() {}, matchMedia: () => ({ matches: false, addEventListener() {} }) }, document = { addEventListener() {}, querySelectorAll: () => [], documentElement: {} };
vm.runInNewContext(fs.readFileSync(path.join(uiDir, 'law_badge.js'), 'utf8'), { window, document, console, MutationObserver: class { observe() {} } });
console.log(JSON.stringify(JSON.parse(fs.readFileSync(given, 'utf8')).map((spec) => window.GSD_BADGE.makeup(spec))));
