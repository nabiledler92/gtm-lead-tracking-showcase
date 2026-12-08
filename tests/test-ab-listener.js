// Checks the A/B listener: every push carries ab_test and ab_variant. Run: node tests/test-ab-listener.js
const fs = require('fs'), assert = require('assert');
const src = fs.readFileSync(__dirname + '/../custom-html/ab-form-interaction-listener.html', 'utf8').split('<script>')[1].split('</script>')[0];
function run(path) {
  const dl = [], handlers = {};
  const form = { attrs: {}, getAttribute(k) { return this.attrs[k] || null; }, setAttribute(k, v) { this.attrs[k] = v; },
    addEventListener(t, f) { handlers[t] = f; }, querySelector() { return null; }, querySelectorAll() { return []; } };
  const win = { dataLayer: dl, innerHeight: 800, addEventListener() {},
    IntersectionObserver: function (cb) { this.observe = () => cb([{ isIntersecting: true, intersectionRect: { height: 800 }, boundingClientRect: { height: 900 } }]); this.disconnect = () => {}; } };
  const doc = { querySelector: () => form, querySelectorAll: () => [], addEventListener() {}, visibilityState: 'visible' };
  new Function('window', 'document', 'location', 'IntersectionObserver', 'setTimeout', src)(
    win, doc, { pathname: path }, win.IntersectionObserver, setTimeout);
  if (handlers.focusin) handlers.focusin({ target: { tagName: 'INPUT', type: 'text', closest: () => null, getAttribute: () => null, labels: [] } });
  return dl;
}
for (const [path, want] of [['/landing-page/', 'A_original'], ['/landing-page-a/', 'B_new_form'], ['/Landing-Page-A', 'B_new_form']]) {
  const dl = run(path);
  assert(dl.length >= 1, 'no events on ' + path);
  for (const e of dl) { assert.strictEqual(e.ab_variant, want, path + ' ' + e.event); assert.strictEqual(e.ab_test, 'landing_page_lead_form'); assert.ok(e.form_mode); }
  console.log(path, dl.map(e => e.event + ':' + e.ab_variant).join(', '));
}
assert.strictEqual(run('/contact/').length, 0, 'should not run on other pages');
console.log('ALL OK');
