# d3 subset

`d3.min.js` at the repo root is a subset of d3 v7 with only what the page uses:
d3-selection 3.0.1, d3-zoom 3.0.1 (with d3-transition 3.0.2) and d3-polygon 3.0.2.
About 55 KB instead of 280 KB for full d3. If it fails to load, the page falls back to full d3 7.9.0 from cdnjs.

Rebuild:

```bash
cd tools/d3
npm i --no-save d3-selection@3.0.1 d3-zoom@3.0.1 d3-polygon@3.0.2 d3-transition@3.0.2 esbuild@0.24
npx esbuild entry.js --bundle --minify --format=iife --global-name=d3 --legal-comments=none \
  --banner:js="/*! d3 subset: d3-selection, d3-zoom, d3-transition, d3-polygon. https://d3js.org. ISC License. Copyright 2010-2023 Mike Bostock. Permission to use, copy, modify, and/or distribute this software for any purpose with or without fee is hereby granted, provided that the above copyright notice and this permission notice appear in all copies. */" \
  --outfile=../../d3.min.js
```

If the page starts calling another d3 function, add its export to `entry.js` and rebuild.
