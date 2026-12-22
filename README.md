# Nova Landing Page

A modern, responsive landing page built with plain HTML/CSS/JS — no build step required.

## Live site
Served via GitHub Pages: `https://anniyanvr-ai.github.io/<repo-name>/`

## Local preview
```bash
cd landing-page
python3 -m http.server 8080
# open http://localhost:8080
```

## Customization
All content lives in `index.html`:
- Brand name / logo letter: search for "Nova" and the `logo-mark` span
- Colors: edit the CSS `:root` variables (`--accent-1`, `--accent-2`, etc.)
- Sections: hero, features, stats, testimonials, pricing, CTA, footer