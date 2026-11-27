# Wireframe kit

Low-fidelity, greyscale structure before visual design (`references/layout-patterns.md` §2).

- `wireframe-kit.css` - boxes, image placeholders, text lines, buttons, inputs, tables, notes
  and priority pills. Logical properties: set `<html dir="rtl">` for RTL wireframes.
- `example-saas-list.html` - an annotated list screen (primary task, priorities, states,
  mobile behaviour).
- `templates.md` - text/ASCII wireframes for common screens, for quick agreement in chat.

Render and share:
```bash
node scripts/capture_screenshots.js assets/wireframes/example-saas-list.html --viewports 390,1280
```

Rules: real labels and realistic content lengths (not lorem ipsum), number the content
priority, annotate behaviour and states, no colour or brand styling at this stage.
