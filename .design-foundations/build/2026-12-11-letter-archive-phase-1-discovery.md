# Discovery + Design: Phase 1 - Journey and IA

## Artifacts Found / Current State
- No JOURNEY.md, no DESIGN.md. Brief and plan present.
- 9 templates read (read-only): layout (wrapper), index, details, upload, login, register, apology, phone_upload, phone_message.
- Routes read in app.py: `/` (index, login required), `/details?id=`, `/upload` (GET/POST, renders upload.html with transcription forms inline), `/submit` (redirects to `/`), `/autosave`, `/draft`, `/login`, `/register`, `/logout`, `/delete/<id>` (redirects to `/`), `/pair` and `/m/<token>` (phone, no login), `/upload/<file>` (login-only images).
- Entry facts: layout nav shows Upload and Log Out only (brand links to `/`); register/login are nav links when logged out; details has no back link and no link from upload; index links filename to details; apology is reached only by error from login/register/submit; phone_message is reached from `/m/<token>` (expired link, sent).
- Phone upload: owner scans QR shown on upload.html ("Upload from phone"); phone page is outside the layout wrapper (own head, inline CSS).

## Gaps
- Details has no route back to the library except the brand link; upload has no link to the new letter's details after submit (submit redirects to index).
- Shared view needs a token-scoped route and image route (code dependency, outside design scope).
- Owner-side placement of notes (viewing, removing, posting as self) is not placed by the brief. Decision here: notes appear on the owner's details screen as the same notes section, so removal and own-name posting have a home. Flagged for Phase 2.
- Share controls entry point is not in the brief. Decision: a "Share" control on details, opening the share-link controls screen (own screen per decision log 2026-12-11).

## Gate Status
DESIGN.md absent (expected: Phase 3 creates it). JOURNEY.md absent (this phase creates it). Prerequisites for Discover stage met (research doc confirmed).

## DW Verification
| DW-ID | Done-When Item | Status | Evidence |
|-------|---------------|--------|----------|
| DW-1.1 | Job story for owner and relative | COVERED | `## Job` with owner stories (capture, correct, share, find) and relative stories (read, leave a note); artifact presence |
| DW-1.2 | Journeys for both people, both devices, first touch to leaving | COVERED | `## Journey` with phase tables per person, phone and laptop columns, edge cases; artifact presence |
| DW-1.3 | Every screen (8+4) with entry points, none unreachable | COVERED | `## IA` inventory table plus a reachability check; artifact presence |
**All items COVERED:** YES (3/3, matches prompt count)

## Design Decisions
- JTBD school: Moesta (job stories with four forces), one school only (journey doctrine).
- Journeys are phase/action/feeling tables, not funnels; the relative's is a short single-pass path, the owner's is a loop (capture, correct, share, return) - loyalty-loop spirit (McKinsey 2009) rather than AIDA.
- IA: hub-and-spoke for the owner (index is the hub); relative's is a single-page sequence (letter, then notes) with one exit state. Labels kept plain (Hick 1952: few options at each point).
- Theater caveat stated in the doc: owner is the author, basis is the research doc and code read, not user research; update when Phase 2 and any real relative opens a link.
- No layouts, visuals or copy specified (scope OUT).

## Recommendation
BUILD
