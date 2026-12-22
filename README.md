# Base Camp

A static study site for one Grade 7 IGCSE student. It has 45 interactive topic pages across eight subjects, more
than 150 printable test papers and mark schemes, and a hub that tracks progress across all of them.

| Subject | Topic pages | Printed papers |
|---|---|---|
| Maths | 10 (Units 1–4, 7, 9–12, 14.3–14.5) | A–D + scheme per page; two 80-mark mocks (Units 1–12, and Units 9, 11, 14); a cumulative paper |
| Physics | 7 | A–D + scheme per page |
| Chemistry | 4 | A–D + scheme per page |
| Biology | 5 | A–D for musculoskeletal system and gas exchange; two 80-mark biology mocks for the rest |
| Computing | 5 | A–D + scheme per page |
| English | 1 reading page, plus a story-writing reference sheet | A–D reading papers (25 marks) |
| Hindi | 5 | none yet |
| Olympiad (IOQM) | 8 | none yet |

There is also a two-minute drill (`firstmove.html`) that sits outside the topics. `docs/STATE.md` lists every page.

**Working on this with an AI assistant?**
- Claude Code: start at [CLAUDE.md](CLAUDE.md).
- Any other assistant: start at [docs/HANDOVER.md](docs/HANDOVER.md).

## Run it locally

```
python3 -m http.server 8000     # then open http://localhost:8000
```

## Check it before committing

```
npm install
node tools/smoke.js .
```

This loads every page in a real DOM, runs its scripts, and reports any uncaught errors plus what rendered. Every page
must print `ok`. A syntax check is not enough on its own; `CLAUDE.md` explains why.

Some pages also have their own checkers that recompute every number on the page, in `tools/legacy/maths_u9_u14/` and
`tools/legacy/ioqm/`. Run them after changing any number on those pages.

## Rebuild the test papers

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python tools/papers/maths_sequences.py     # rebuild one topic's papers
```

The generators need DejaVu fonts (`tools/paper_lib.py` says where it looks). Rebuild only the papers you changed:
re-running every generator rewrites every PDF and clutters the diff.

## Deploy

GitHub Pages, deploy from branch, root directory. `.nojekyll` is committed and must stay. Do not add Jekyll.
