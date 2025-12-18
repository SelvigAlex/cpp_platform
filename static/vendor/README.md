Code editor vendor files (offline setup)

Place CodeMirror distribution files here to enable the full-featured offline editor.

Expected layout under `static/vendor/codemirror/`:

- lib/
  - codemirror.css            (or top-level codemirror.css)
- codemirror.js              (or lib/codemirror.js)
- mode/
  - clike/
    - clike.js
- theme/
  - monokai.css

Minimal files required for C++ editing:
- codemirror.js
- lib/codemirror.css  (or codemirror.css at root)
- mode/clike/clike.js
- theme/monokai.css

How to obtain
- Download CodeMirror 5 from https://codemirror.net/ (get the distribution) and copy the files into `static/vendor/codemirror/`.

Alternative: Use Ace editor
- If you prefer Ace, place the Ace build under `static/vendor/ace/` and update the template to reference `static/vendor/ace/ace.js`.

After placing files
- Restart the Django dev server and open a task detail page. The template will try to load CodeMirror from `static/vendor/codemirror/` and fall back to Prism if files are missing.
