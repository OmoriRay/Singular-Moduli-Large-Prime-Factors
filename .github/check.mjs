import assert from 'node:assert/strict';
import { closeSync, openSync, readdirSync, readFileSync, unlinkSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { inflateSync } from 'node:zlib';
import { execFileSync, spawnSync } from 'node:child_process';

process.chdir(fileURLToPath(new URL('../', import.meta.url)));
const read = path => readFileSync(path, 'latin1');
const title = 'Distinct Large Prime Divisors of Hilbert Class Polynomial Values';
const version = '4.0.0';
const date = 'December 31, 2026';
const isoDate = '2026-12-31';
const revision = '25d68c071b4859f800ddbe07a3d51f37830104d2';
const author = 'omoriray';

function checkTree(dir) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    if (dir === '.' && entry.name === '.git') continue;
    const path = join(dir, entry.name);
    assert.match(entry.name, /^[\x20-\x7e]+$/, path);
    if (entry.isDirectory()) checkTree(path);
    else {
      assert(entry.isFile(), 'Unexpected filesystem entry ' + path);
      assert.doesNotMatch(read(path), /[^\t\n\r\x20-\x7e]/,
        path + ' contains non-ASCII or control bytes. After Tectonic run node scripts/ascii-pdf.mjs');
    }
  }
}

// Compare the page drawing commands, ignoring timestamps and compression.
function pages(pdf, byline) {
  assert.doesNotMatch(pdf, /[^\t\n\r\x20-\x7e]/);
  assert(pdf.startsWith('%PDF-1.5\n%ASCII\n') && pdf.endsWith('%%EOF\n'));
  const streams = [...pdf.matchAll(/\nstream\n([\da-f\n]+)>\nendstream/g)]
    .map(m => inflateSync(Buffer.from(m[1].replaceAll('\n', ''), 'hex')).toString('latin1'));
  const hex = value => Buffer.from('\ufeff' + value, 'utf16le').swap16().toString('hex');
  assert(streams.some(s => s.includes('/Title<' + hex(title) + '>/Author<' + hex(byline) + '>')),
    'PDF title or author mismatch');
  const content = streams.filter(s => s.includes(' BT '));
  assert(content.length, 'Missing PDF pages');
  return content;
}

const shallowParameters = [
  ['Use $k=7$ in the graph', 'Use $k=3$ in the graph'],
  ['moment order nine', 'moment order seven'],
  ['2m-1\\ge3m/4', '2m-1\\ge3m']
];

function checkShallow(proof) {
  for (const [term] of shallowParameters) assert(proof.includes(term), 'Missing ' + term);
}

function checkPaper(path) {
  const src = read(path);
  assert.doesNotMatch(src, /check\s*\.\s*mjs|\.github\b/i, 'Infrastructure in ' + path);
  const tex = src.replaceAll('\r\n', '\n').replace(/(?<!\\)%.*/g, '');
  assert.doesNotMatch(tex, /\\tag\b|\\numberwithin\{equation\}|\\setcounter\{equation\}/);
  const matches = pattern => Array.from(tex.matchAll(pattern), m => m[1]);
  const labels = matches(/\\label\{([^}]+)\}/g);
  const refs = matches(/\\(?:ref|eqref|pageref|autoref|nameref)\*?\{([^}]+)\}/g);
  const keys = matches(/\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}/g);
  const cites = matches(/\\cite(?:\[[^\]]*\])?\{([^}]+)\}/g)
    .flatMap(group => group.split(',').map(key => key.trim()));
  assert(labels.length && keys.length, path);
  assert.equal(new Set(labels).size, labels.length, 'Duplicate label in ' + path);
  assert.equal(new Set(keys).size, keys.length, 'Duplicate bibliography key in ' + path);
  assert.deepEqual(refs.filter(k => !labels.includes(k)), [], 'Undefined references in ' + path);
  assert.deepEqual(cites.filter(k => !keys.includes(k)), [], 'Missing citations in ' + path);
  assert.deepEqual(keys.filter(k => !cites.includes(k)), [], 'Uncited entries in ' + path);
  assert.equal(matches(/\\begin\{(theorem)\}/g).length, 4);
  assert.deepEqual(matches(/\\begin\{theorem\}\\label\{([A-Z])\}/g), ['A', 'B', 'C', 'D']);
  for (const label of ['assignment', 'aggregate', 'defect', 'ordinary', 'layers', 'comm',
    'forms', 'branch', 'filtration', 'load', 'two', 'budget', 'moment', 'weight', 'balance',
    'lines', 'different', 'split', 'sieve', 'angles', 'ordinarycount', 'chance', 'global',
    'shallow', 'scalar', 'cubicsplit', 'ordinarystrong', 'strongloss', 'sharpangles', 'sharpcount',
    'ordinarythree', 'vthreeloss']) {
    assert(labels.includes(label), 'Missing result ' + label + ' in ' + path);
  }
  for (const key of ['sep', 'avg', 'Elk', 'GS', 'HMS', 'Hab', 'BHK', 'Ser', 'Th', 'TZ', 'Hall', 'CT', 'FSW', 'OASym', 'OADed']) {
    assert(cites.includes(key), 'Missing reference ' + key + ' in ' + path);
  }
  assert.match(tex, /\\subjclass\[2020\]\{Primary 11G15,/);
  assert.match(tex, /\\keywords\{Singular moduli, Hilbert class polynomials,/);
  assert.match(tex, /\\subsection\{Software Verification\}[\s\S]*\\texttt\{scripts\/verify\\_certificates\.py\}/);
  const body = tex.slice(tex.indexOf('\\section{Size of the numerator'), tex.indexOf('\\begin{thebibliography}'));
  assert(body.includes('\\label{budget}') && body.includes('\\label{chance}'));
  assert.doesNotMatch(body, /\\cite(?:\[[^\]]*\])?\{[^}]*(?:sep|avg)\b/);
  assert.match(tex, /X\^\{9\/10\}L\^\\eps/);
  assert.match(tex, /p\^\{2m-1\}\\mid\\nrd\[x,y\]/);
  assert.match(tex, /X\/L\^\{1-\\eps\}\+\\pi\(Y\)/);
  assert.match(tex, /H_0\(X\)=XL\^\{8\/5\}J\^\{6\/5\}/);
  const shallow = tex.split('\\label{shallow}')[1].split('\\end{proof}')[0];
  checkShallow(shallow);
  for (const [term, mutant] of shallowParameters) {
    assert.throws(() => checkShallow(shallow.replace(term, mutant)), {message: 'Missing ' + term});
  }
  const sharp = tex.split('\\label{sharpangles}')[1].split('\\end{proof}')[0];
  const identity = '$L_m(u)=L(\\operatorname{Sym}^m E,u+m/2)$';
  const checkShift = proof => assert(proof.includes(identity), 'Incorrect symmetric-power shift');
  checkShift(sharp);
  assert.throws(() => checkShift(sharp.replace('E,u+m/2', 'E,u-m/2')),
    {message: 'Incorrect symmetric-power shift'});
  const endpoint = [
    ['H(X)=XL^{5/2},', 'H(X)=XL^{5/2}/J^3,'],
    ['u=s-m/2', 'u=s+m/2'],
    ['W\\eta^3/L+W^{3/4}', 'W\\eta^2/L+W^{3/4}'],
    ['X^{3/4}L^{15/8}=o(X/L)', 'X^{3/4}L^{5/2}=o(X/L)'],
    ['\\frac{p_D\\log\\log|D|}{|D|(\\log|D|)^{5/2}}', 'p_D/|D|'],
    ['\\max\\{\\sqrt{Y_j H_j},H_j/\\sqrt{J_j}\\}=o(H_j)', '\\sqrt{Y_j H_j}=o(H_j)'],
    ['Y=H(X)$ the bound gives only $O_\\alpha(X)$', 'Y=H(X)$ the bound gives $o(X)$']
  ];
  for (const [term, mutant] of endpoint) {
    const verify = source => assert(source.includes(term), 'Missing ' + term);
    verify(tex);
    assert.throws(() => verify(tex.replace(term, mutant)), {message: 'Missing ' + term});
  }
  assert.equal(tex.split(revision).length, 3);
  const statements = ['H_3(X)=XL^{5/2}/J^3', 'X/J^{2/5}',
    '\\cite[Theorems 1.3 and 11.17]{OASym}', '\\cite[Theorem 1.1]{OADed}',
    '\\cite[Theorem 1.3]{Th}', 'For $m=0$ the function is $\\zeta(u)$',
    String.raw`P(Y)+O_\alpha(XJ/L^{9/8})`,
    String.raw`X/L^{2\eps/5}`, String.raw`p_D(\log\log|D|)^4`,
    String.raw`q\le3L^{5/4}`, String.raw`W^{31/32}L`, String.raw`W/(Lq^3)`,
    String.raw`V=U^{3/10}`, String.raw`\frac{\kappa\sqrt L}{J}`,
    String.raw`\cite[Theorem 1.1]{CT}`, String.raw`\cite[Theorem 1.1]{FSW}`,
    String.raw`\cite[(1.3)]{TZ}`, String.raw`\cite[Proposition 2.1]{Th}`];
  for (const statement of statements) assert(tex.includes(statement), 'Missing ' + statement);
  for (const [loss, count, formula] of [
    ['strongloss', 'ordinarystrong', 'X/L+XR^{2/5}/L.'],
    ['vthreeloss', 'ordinarythree', 'X/L+XR^{2/5}/L+XRJ^3/L^{5/2}.']
  ]) {
    for (const label of [loss, count]) {
      const equation = tex.split('\\label{' + label + '}')[1].split('\\end{equation}')[0];
      assert(equation.trim().endsWith('\\ll_\\alpha ' + formula), 'Incorrect bound in ' + label);
    }
  }
  assert.match(tex, /Y=XL\^\{8\/5\}J/);
  assert.match(tex, /V=U\^\{3\/8\}J\^\{-1\/4\}/);
  assert.match(tex, /\\usepackage\[[^\]]*\bhypertexnames=false\b[^\]]*\]\{hyperref\}/);
  assert.deepEqual(matches(/pdftitle=\{([^}]*)\}/g), [title]);
  const titles = matches(/\\title(?:\[[^\]]*\])?\{([^}]*)\}/g);
  assert.deepEqual(titles, [title]);
  assert.deepEqual(matches(/\\date\{([^}]*)\}/g), [date + ' (v' + version + ')']);
  assert.deepEqual(matches(/pdfauthor=\{([^}]*)\}/g), [author]);
  assert.deepEqual(matches(/\\author\{([^}]*)\}/g), [author]);
  const pdf = path.replace(/\.tex$/, '.pdf');
  const log = read(path.replace(/\.tex$/, '.log'));
  assert.doesNotMatch(log, /(^!|warning:|error:|overfull|underfull|undefined (references|citations)|missing character)/im, path);
  const rebuilt = pages(read(pdf), author);
  const count = /Output written on [^\n]*\((\d+) pages/.exec(log);
  assert(count && Number(count[1]) === rebuilt.length, 'TeX and PDF page counts differ');
  if (process.argv.includes('--compare-head')) {
    // Restricted Windows runners may disallow anonymous child-process pipes.
    const snapshot = pdf + '.' + process.pid + '.head.log';
    const fd = openSync(snapshot, 'wx');
    try {
      execFileSync('git', ['cat-file', 'blob', 'HEAD:' + pdf], { stdio: ['ignore', fd, 'inherit'] });
      assert.deepEqual(rebuilt, pages(read(snapshot), author), 'Stale pages in ' + pdf);
    } finally {
      closeSync(fd);
      unlinkSync(snapshot);
    }
  }

  const heading = '\\subsection{Methodology and AI Assistance Disclosure}';
  assert.equal(src.split(heading).length, 2);
  assert.deepEqual(src.match(/^% (?:BEGIN|END)_DISCLOSURE$/gm),
    ['% BEGIN_DISCLOSURE', '% END_DISCLOSURE']);
  const block = /% BEGIN_DISCLOSURE\r?\n([\s\S]+?)\r?\n% END_DISCLOSURE/.exec(src);
  assert(block && block[1].includes('OpenAI') && block[1].includes('Codex'));
  assert.doesNotMatch(block[1], /\\(?:begin|end|section|subsection|bibitem|label)\b/);
  const sections = [...src.matchAll(/^\\subsection\*?\{.*\}$/gm)];
  assert.equal(sections[0][0], heading);
  assert.equal(sections[1][0], '\\subsection{Notation and strategy}');
  assert.equal(src.slice(sections[0].index, sections[1].index).replaceAll('\r\n', '\n'),
    heading + '\n' + block[0].replaceAll('\r\n', '\n') + '\n\n');
  assert(block[1].includes(author + ' directed the project and is solely responsible'));
  console.log(path + ' has ' + labels.length + ' labels and ' + keys.length + ' cited entries, ' + rebuilt.length + ' pages');
  return { rendered: rebuilt, source: src };
}

checkTree('.');
const main = checkPaper('paper/main.tex');
const journal = checkPaper('paper/tlms-submission.tex');
assert.deepEqual(journal.rendered, main.rendered, 'Different PDF page commands');
assert.equal(journal.source, main.source, 'Manuscript sources must be byte-identical');
const metadata = JSON.parse(read('.zenodo.json'));
assert.equal(metadata.title, title);
assert.equal(metadata.version, version);
assert.equal(metadata.publication_date, isoDate);
assert.deepEqual(metadata.creators, [{ name: author }]);
assert(metadata.keywords.includes('Hilbert class polynomials'));
const readme = read('README.md').split(/\r?\n/);
assert.equal(readme[0], '# ' + title);
assert(readme[2].includes('https://doi.org/10.5281/zenodo.25656611'));
assert(readme[2].includes('https://doi.org/10.5281/zenodo.25683084'));
assert(readme.some(line => line.includes('OpenAI Codex')));
for (const statement of ['2610.00200v2', '2610.18491v2', 'Dedekind GRH',
  revision, 'H(X)=XL^{5/2}', 'W\\eta^3/L+W^{3/4}', 'X^{3/4}L^{15/8}',
  'H_3(X)=XL^{5/2}/J^3', 'H_0(X)=XL^{8/5}J^{6/5}', 'XR^{2/5}/L+XRJ^3/L^{5/2}']) {
  assert(main.source.includes(statement) && readme.some(line => line.includes(statement)),
    'Check manuscript and README for ' + statement);
}
assert.equal(readme[4], 'Version ' + version + ', ' + date + '.');
assert.equal(readme[6], '**Sole responsible author** ' + author);
assert(readme[8].includes('previous release was v3.0.0'));
assert(readme[8].includes('https://doi.org/10.5281/zenodo.25741736'));
const cff = read('CITATION.cff').replaceAll('\r\n', '\n');
assert.deepEqual(cff.match(/^ *title:.*$/gm), ['title: "' + title + '"', '  title: "' + title + '"']);
assert.deepEqual(cff.match(/^ *version:.*$/gm), ['version: "' + version + '"']);
assert.deepEqual(cff.match(/^date-released:.*$/gm), ['date-released: "' + isoDate + '"']);
assert.deepEqual(cff.match(/^ *notes:.*$/gm), ['  notes: "Preprint v' + version + ', ' + date + '."']);
assert.deepEqual(cff.match(/^ *authors:\n(?: +- .*\n)+/gm),
  ['authors:\n  - family-names: "' + author + '"\n', '  authors:\n    - family-names: "' + author + '"\n']);
const abstract = /^abstract: "(.+)"$/m.exec(cff)[1];
assert(metadata.description.startsWith(abstract));
for (const term of ['X R^(2/5)/log X', 'p_D log log N/', 'December 19 and December 11',
  'Dedekind GRH', '8/5']) assert(abstract.includes(term), 'Missing metadata term ' + term);
console.log('ASCII, metadata and edition sync passed');

assert.match(metadata.description, /OpenAI Codex.*Section 1\.1/);
const file = 'verify_certificates.py';
const result = spawnSync('python', ['-B', 'scripts/' + file], { stdio: 'inherit' });
if (result.error) throw result.error;
assert.equal(result.status, 0, file + ' failed');
console.log(file + ' exit ' + result.status);
console.log('All checks passed.');
