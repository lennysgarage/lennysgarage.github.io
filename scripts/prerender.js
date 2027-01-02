#!/usr/bin/env node
/**
 * Writes the homepage and every note into build/ as finished HTML, so they show up
 * before any JavaScript runs. React then takes over the same page.
 *
 * Runs after `npm run build` (wired into postbuild).
 */
const fs = require('fs');
const path = require('path');
const esbuild = require('esbuild');

const ROOT = path.join(__dirname, '..');
const BUILD = path.join(ROOT, 'build');

function bundle(entry, options) {
  const { outputFiles } = esbuild.buildSync({
    entryPoints: [path.join(ROOT, 'src', entry)],
    bundle: true,
    write: false,
    jsx: 'automatic',
    loader: { '.js': 'jsx', '.css': 'empty' },
    define: { 'process.env.PUBLIC_URL': '""', 'process.env.NODE_ENV': '"production"' },
    ...options,
  });
  return outputFiles[0].text;
}

function loadApp() {
  const app = { exports: {} };
  const code = bundle('prerender.js', { platform: 'node', format: 'cjs' });
  new Function('module', 'exports', 'require', code)(app, app.exports, require);
  return app.exports;
}

// Fails the build if the template stops matching, rather than shipping a broken page.
function replaceOnce(html, pattern, replacement) {
  if (!pattern.test(html)) throw new Error(`build/index.html has nothing matching ${pattern}`);
  return html.replace(pattern, () => replacement);
}

const readJson = (file) => JSON.parse(fs.readFileSync(path.join(BUILD, 'blog', file), 'utf8'));

async function main() {
  const { render, noteUrl } = loadApp();
  // The garage reads the address bar. firstPaint.js picks the real scene in the browser.
  global.window = { location: { search: '' } };

  const posts = readJson('blog-manifest.json');
  const pages = [
    { url: '/', file: 'index.html' },
    { url: '/blog', file: 'blog.html', data: { posts } },
    ...posts.map((post) => ({
      url: noteUrl(post),
      file: `${noteUrl(post).slice(1)}.html`,
      data: { post: readJson(post.filename) },
    })),
  ];

  const firstPaint = bundle('firstPaint.js', { minify: true, target: 'es2018' }).trim();
  let template = fs.readFileSync(path.join(BUILD, 'index.html'), 'utf8');
  const stylesheet = /<link href="(\/static\/css\/main\.[^"]+\.css)" rel="stylesheet">/;
  const [, cssFile] = template.match(stylesheet) ?? [];
  if (!cssFile) throw new Error('build/index.html has no main stylesheet');
  const css = fs.readFileSync(path.join(BUILD, cssFile), 'utf8').replace(/\/\*# sourceMappingURL.*?\*\//, '').trim();
  template = replaceOnce(template, stylesheet, `<style>${css}</style>`);

  for (const { url, file, data } of pages) {
    // Without a src the browser can't start on a scene that is out of season.
    const body = (await render(url, data)).replace(/(<img class="(?:day|night)") src="[^"]*"/g, '$1');
    const json = data
      ? `<script id="page-data" type="application/json">${JSON.stringify(data).replace(/</g, '\\u003c')}</script>`
      : '';
    const html = replaceOnce(template, /<div id="root"><\/div>/,
      `<div id="root" data-path="${url}">${body}</div><script>${firstPaint}</script>${json}`);
    fs.mkdirSync(path.dirname(path.join(BUILD, file)), { recursive: true });
    fs.writeFileSync(path.join(BUILD, file), html);
    console.log(`Prerendered ${url} (${(html.length / 1024).toFixed(1)} kB)`);
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
