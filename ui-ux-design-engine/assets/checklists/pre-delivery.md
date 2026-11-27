# Pre-delivery checklist (every UI task)

Mirror of the quality gates in `SKILL.md`, as a copyable list. Mark N/A explicitly.

## Product fit
- [ ] Users, primary task and success criteria stated
- [ ] Content priority per screen matches the visual hierarchy (squint test on screenshots)
- [ ] Copy is specific; no generic marketing phrases; no invented data, quotes or logos

## Direction and system
- [ ] Art direction (or existing system) named, with reasons
- [ ] Colours, type, spacing, radii, shadows, motion come from tokens
- [ ] `validate_tokens.py` passes (if tokens changed); `audit_design.py` shows no new drift
- [ ] Anti-generic review done; any "generic" technique is justified

## Rendered review
- [ ] App launched; screenshots at 375, 768, 1280, 1440 (+320, 1920 for public sites)
- [ ] Light and dark (if themed); RTL (if localised)
- [ ] Screenshots actually inspected - or the limitation is stated
- [ ] No console/page errors during capture

## Deterministic checks (no unresolved critical/major)
- [ ] `check_responsive.js`
- [ ] `check_accessibility.js`
- [ ] `check_interactions.js` (+ scenario for key flows)
- [ ] `check_rtl.js` (RTL only)

## States
- [ ] Empty (first use, no results), loading, error, success
- [ ] Disabled (with reason), long content, many items, no permission, offline (if relevant)

## Regression
- [ ] Existing tests pass; key flows exercised
- [ ] Before/after compared with `visual_regression.js` (redesigns)

## Summary to user
- [ ] Verified by tools / by visual inspection / not verified (screen readers, devices, browsers)
- [ ] Placeholders and open decisions listed
