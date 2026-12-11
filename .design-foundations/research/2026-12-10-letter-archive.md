# Letter Archive: design brief

**Summary:** A web app for archiving letters and photographs with AI-generated transcriptions. It needs a calm, muted, bookish visual identity in place of the default styling it has now.

**Date:** 2026-12-10
**Status:** confirmed (2026-12-11)

## Open questions
- Visual identity / design DNA: none exists. Palette, type pairing and spacing scale are to be resolved in the plan's design DNA step.
- Page inventory (new screens: shared letter view, notes section, owner share-link controls; the name prompt lives inside the note form): which screens exist and which the redesign covers (capture, library/browse, letter detail with transcription editor, search, share/read view). Confirm against the current app.
- Flag form beyond color (underline style, tint) and how it clears once the word is confirmed. Color alone won't be enough for colorblind readers, so pair red with a non-color cue.

- Whether names and places get a stronger flag than other uncertain words.
- Whether the owner can post notes under their own name.
- Typography (serif/sans), colors to avoid, paper-textured vs flat background. Listed under Taste signals as unstated.
- Whether the phone capture screen shares tokens (type, color) with the rest of the app.
- Accessibility targets (contrast, text size for the reading view) and what data the app has for flagging (per-word confidence).

## Decisions
- **Scope goes beyond visuals.** The share/read view, the notes UI, and the name-entry prompt are new screens that need design and spec, not just restyling. The existing letter detail layout stays. (Decided 2026-12-10.)
- **Relatives open the share link on phone or laptop.** The link is sent by text or email, so the shared view must be designed for both. The owner's capture (phone) and editing (laptop) flows are unchanged. (Decided 2026-12-10.)
- **Flag density is unknown.** It depends on the transcription model. Design the red flag to hold up from a few flags to many per letter.
- **Sharing (v1): read-only via link, with notes.** Relatives can read letters and leave a note on a letter. They cannot edit transcriptions. Only the owner edits. (Decided in grill, 2026-12-10.)
- **Uncertain-word flag: a slightly bright red**, the one loud color in an otherwise muted palette, used to catch possible mistakes. (Decided in grill, 2026-12-10.) Exact hue is for the design DNA step; keep it distinct from muted brick/rust tones.
- **Red is reserved for uncertain words only.** Destructive actions (e.g. delete) stay muted and use a confirmation step, not a warning color. (Decided in grill, 2026-12-10.)
- **Notes are visible to everyone with the link**, shown quietly in a margin or below the transcription. (Decided in grill, 2026-12-10.)
- **Note attribution: visitors type their name once, remembered by the browser.** No accounts or passwords. A note shows name and date in small type, like a pencil note in a margin. Names are unverified, which is accepted for a family archive. (Decided in grill, 2026-12-10.)

- **Link scope: one link per letter.** No whole-archive link in v1, so no letter-list screen for relatives. (Decided 2026-12-11.)
- **Owner link controls are a fourth new screen:** create, copy and turn off a letter's share link. (Decided 2026-12-11.)
- **Relatives see the red uncertain-word flags**, with the same non-color cue as the owner. It gives notes a job (e.g. "that's Aunt Marge, not Margaret"). (Decided 2026-12-11.)
- **Shared view shows one quiet status line** in plain text: "Transcribed by software; not yet checked" or "Checked by the owner". No badge. (Decided 2026-12-11.)
- **Notes sit in one section after the last page, not a margin.** Muted graphite italic body, name and date beneath, thin left rule, no cards or red. Owner can remove (not edit) a note via an inline "Remove / Keep" confirm, no modal, no warning color. Name field appears only inside the note form, remembered in the browser with a "Not you?" reset. (From the share-view spec by session cs50-final-ae, 2026-12-11; accepted.)

## Dependencies found in the code
- Transcription is plain text today. There is no per-word confidence data, so the red flag can't render until the app stores it. This is a build decision outside the design brief, but design depends on it.
- Images are login-only. The shared view needs its own token-scoped image route.
- No CSRF protection exists, and delete has no confirmation. Public note posting needs abuse protection.

## What it is
An archive for letters and photographs. Each item has a scanned image and an AI-generated transcription, with search, editable letter details, and phone upload by QR code. It started from a past client project on AI-assisted transcription.

## Who
- **Primary:** the uploader, who is also the one who browses and edits later. This is the owner and the person doing the work.
- **Secondary:** family the archive is shared with by link. They read and can leave notes, but not edit transcriptions. This is a new direction. The app was originally single-user.
- A relative opening the shared view for the first time should understand it without instruction.

## Job to be done
Sit with a physical box of letters, capture each one as it comes. Later, read the letters, correct the AI's transcriptions, and find things again. Before this, the letters stayed in the box, unreadable and unsearchable.

## Devices and contexts
- **Relatives (shared view): phone and laptop.** Link arrives by text or email.
- **Phone: capture.** Used while handling paper, often one-handed. The screen must be fast, obvious and plain.
- **Laptop: reading, editing transcriptions, browsing.** This is where the visual identity matters most.

## Core screen
The letter detail view has the page image and the transcription side by side. This layout exists and stays. The redesign is visual and doesn't rearrange it. Words the AI was unsure about are flagged in red, with a non-color cue as well, so the owner can scan for what needs checking. Names and places are the highest-risk errors.

## Feel
- **Heirloom, read as an old, well-kept book.** Restrained, not sentimental. Not a scrapbook.
- Calm and quiet. The letters are the focus and the interface stays out of their way.
- The heirloom feel lives in browsing and reading. The phone capture screen stays plain and functional.

## References
- Liked: the [Seward Family Digital Archive](https://urprojects.lib.rochester.edu/s/seward/page/project) and [Transkribus Sites](https://www.transkribus.org/de/sites). What mattered: **the calm layout and the muted colors.**
- Seen and not singled out: the [Veterans History Project](https://blogs.loc.gov/folklife/2022/03/vhps-new-online-exhibit-transcribed-correspondence-collections/) exhibit and the [Newberry Transcribing Project](https://nt.newberry.org/about).

## Taste signals
- Muted palette. The only exception is the red uncertain-word flag (see Decisions); no other saturated or bright accents.
- Calm layout with generous space and a clear hierarchy.
- Not yet stated: serif or sans preference, any colors to avoid, paper-textured vs flat backgrounds.

## Constraints
- Existing web app with default styling. The side-by-side transcription layout is kept.
- Phone capture and laptop editing are both first-class.
- Brand: none. Logo, name treatment and fonts are all open.
