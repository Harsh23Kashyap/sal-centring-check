# website

Vite and TypeScript site. `build/project_data.py` writes `public/data.json` from claims.json and the validation record; `build/check_projection.py` checks every shown value against claims.json; `tools/check_export.py <note.json>` checks an exported bench note.

```
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`). Publish `dist/` only. `node_modules/` stays out of every bundle.
