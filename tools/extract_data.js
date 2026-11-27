// One-time: pull the text data arrays (flavors, treats, terms, photo captions) out of the design file
// into content/data.json so build.py doesn't retype them. Ingredients come from the OLD site (content/ingredients-raw.json).
const fs = require('fs');
const path = require('path');
const site = path.resolve(__dirname, '..');
const src = fs.readFileSync(path.join(site, 'assets-src', 'design-source.html'), 'utf8');
function grab(name) {
  const re = new RegExp('const ' + name + '=\\[');
  const m = re.exec(src);
  if (!m) throw new Error('missing ' + name);
  let i = m.index + m[0].length - 1, depth = 0, inStr = null;
  for (let j = i; j < src.length; j++) {
    const c = src[j];
    if (inStr) { if (c === '\\') { j++; continue; } if (c === inStr) inStr = null; continue; }
    if (c === "'" || c === '"' || c === '`') { inStr = c; continue; }
    if (c === '[') depth++;
    if (c === ']') { depth--; if (depth === 0) return eval('(' + src.slice(i, j + 1) + ')'); }
  }
}
const data = { PHOTOS: grab('PHOTOS'), FLAVORS: grab('FLAVORS'), TREATS: grab('TREATS'), TERMS: grab('TERMS') };
fs.writeFileSync(path.join(site, 'content', 'data.json'), JSON.stringify(data, null, 1));
console.log(Object.fromEntries(Object.entries(data).map(([k, v]) => [k, v.length])));
