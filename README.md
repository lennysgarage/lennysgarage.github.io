# lennysgarage

My personal website: **[lennysgarage.com](https://www.lennysgarage.com/)**

<a href="https://www.lennysgarage.com/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/screenshots/home-night.png">
    <img src=".github/screenshots/home-desktop.png" alt="The lennysgarage homepage, with a photo of Jonathan beside a pixel art garage and three side projects below.">
  </picture>
</a>

It's a React app built with Create React App. The homepage has a pixel garage that changes
with the seasons, and [Notes](https://www.lennysgarage.com/blog) is a small blog written in Markdown.

## Run it locally

You need Node 24 or later.

```bash
npm install
npm start       # http://localhost:3000
npm test
npm run build   # writes the site to build/
```

The build also saves the homepage and every note as finished HTML, so they appear before
React loads. `scripts/prerender.js` does this, and `src/firstPaint.js` sets the garage
scene and night mode for each visitor.

## Checks

Every pull request, and every merge to `main`, runs `.github/workflows/ci.yml`:

- **Test and build** runs the tests and the full build. Lint warnings fail it.
- **Performance** loads the homepage, the notes list and a note in Lighthouse three times
  each, and fails if the middle result is over a limit in `lighthouserc.json`. The run's
  summary page has a table of the results, and the full reports are attached to it.

## Deploy

Merging to `main` deploys [lennysgarage.com](https://www.lennysgarage.com/) through
Cloudflare Pages. Pull requests get a preview link in a comment.

`npm run deploy` is separate. It publishes `build/` to the `gh-pages` branch, which only
updates the older copy at lennysgarage.github.io.

## The garage

| Winter | Spring | Summer | Fall |
|---|---|---|---|
| ![The garage under deep snow, with a snowman](public/art/seasons/february.webp) | ![The garage beside a cherry tree in bloom](public/art/seasons/blossom.webp) | ![The garage with sunflowers in the garden](public/art/seasons/august.webp) | ![The garage with red and gold trees and pumpkins](public/art/seasons/october.webp) |

The homepage garage follows the calendar in Toronto. `src/utils/garageSeason.js`
lists each scene with the date it starts on, and the special scenes for Valentine's Day,
Canada Day, Halloween, Christmas and New Year's. To preview any day, add it to the URL as
`?garage=MM-DD`, for example [`/?garage=02-14`](https://www.lennysgarage.com/?garage=02-14).

June is the original drawing, `public/art/garage.png` with `garage-night.png` for dark
mode. The other scenes in `public/art/seasons/` are painted from those two files by a
script, which saves them as lossless WebP. Run it again after changing either drawing:

```bash
python3 scripts/build-garage-seasons.py   # needs Pillow and numpy
```

## Notes

To add a post, create `content/blog/<slug>.md`:

```markdown
---
title: "Post Title"
date: "2026-07-14"
topic: "Optional topic"
excerpt: "Optional one-line summary."
---

Body in Markdown...
```

The post appears at `/blog/YYYY/MM/DD/<slug>`, using the date above. The slug is the
filename unless you set `slug`, and the excerpt comes from the opening paragraph unless
you set `excerpt`.

`npm start` and `npm run build` first run `scripts/build-blog-manifest.js`, which
generates these files in `public/blog/`:

- `blog-manifest.json`: the list of posts
- `<slug>.json`: the content of each post
- `index.xml`: the RSS feed

### Links to individual pages

The site is a single-page app, so there is no file on the server for a path like
`/blog/2026/01/18/my-first-post`. The server returns `public/404.html`, which redirects to
the homepage with the path in a `?p=` parameter. A script in `public/index.html` then
restores the original URL, and React Router shows the right page.

The first response is still a 404, so crawlers that don't run JavaScript won't see posts
at their own URLs.
