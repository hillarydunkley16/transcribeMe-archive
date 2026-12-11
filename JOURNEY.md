# JOURNEY: Letter Archive

Status: Phase 6 (Words) done: final copy is in the page specs. Phase 2 (Job, Journey, IA, Flows, Page specs). Phase 2 edited three Phase 1 lines to remove contradictions: the revoked-link next step (Journey edge case), the layout wrapper footer (IA), and a pointer under Open items.
Companion to DESIGN.md (not yet created; Phase 3).

**Basis and owner (to avoid journey-map theater):** written from the confirmed brief (2026-12-11) and a read of the current templates and routes. It is not from user research. The owner of this doc is the app's owner. Revisit it after Phase 2 and after the first real relative opens a link.

**JTBD school:** Moesta (job stories with push, pull, anxiety, habit). One school only.

---

## Job

### Owner (the person doing the work)

Context: sits with a physical box of letters, then later reads, corrects and finds things again. Phone for capture, laptop for the rest.

**Capture.** When I have a letter in my hands and a box of more to go, I want to get its pages into the archive in a few taps without fussing, so I can move on to the next one and the box actually gets finished.
- Push: letters sit unreadable and unsearchable in a box.
- Pull: photograph on the phone, the pages appear on the laptop.
- Anxiety: a bad photo or a lost page, and not knowing it went through.
- Habit: keeping letters in the box and putting it off.

**Correct.** When the software has transcribed a letter, I want to see the page and the words side by side and spot the words it was unsure of, so I can fix mistakes (above all names and places) and mark the letter as checked.
- Anxiety: a wrong name stays wrong because I could not tell where to look.

**Share.** When a relative would enjoy a letter, I want to send them one link and turn it off later, so they can read it and add what they know without making an account and without being able to change anything.
- Anxiety: the link spreading further than intended; relatives being unable to open it.
- Habit: texting a photo of the page instead.

**Find.** When I remember a name or a date but not which letter, I want to search and open the right letter, so I do not have to reread the box.

### Relative (arrives from a link)

Context: gets a text or email from the owner, on a phone or a laptop, with no account and no explanation beyond the message.

**Read.** When a family member sends me a link to a letter, I want to open it and read the letter right away in plain type, so I can enjoy it and know what I am looking at (a software transcription, checked or not).
- Anxiety: a link to a stranger's site, a sign-up wall, or being unsure the letter is real or finished.
- Habit: opening texts on a phone, on the go, with one hand.

**Leave a note.** When I notice something the transcription got wrong, or I know who a person was, I want to add a short note under my name, so the owner and the family can see it, without signing up for anything.
- Anxiety: not knowing who sees my note; losing what I typed; being asked for an account.

---

## Journey

Models: the owner's is a loop (capture, correct, share, then back to capture or find), not a funnel (McKinsey loyalty loop 2009). The relative's is a short single pass with a quiet exit; there is no return path the product needs to engineer.

Feeling is marked: + comfortable, = neutral, - friction or doubt.

### Owner journey

| Phase | Phone | Laptop | Feel | Opportunity |
|---|---|---|---|---|
| Arrive (first touch) | Rarely starts here. Opens the phone page only by scanning the QR from the laptop (`/m/<token>`). | Opens the site, lands on login or index. First use: Register, then Log In. | = | Index is the hub; login success returns here. |
| Capture | Scan QR, take one photo per page, see "N photos ready", Send. Sees a "Sent" message. | Alternative: Upload page, choose files or PDF, add sender, recipient, date. Shows QR for the phone. | + when "Sent"; - if the token expired or a photo is too large | Expired link and too-large file need a clear way forward. |
| Wait and review | (Done; phone is put down.) | Letter appears with pages and transcription. Owner reads page and words side by side. Letters with no transcription yet show an empty state. | = | Empty transcription must read as "not yet", not as an error. |
| Correct | Laptop-first. On a phone the details page is for reading and checking; the text boxes still work, with a one-line advisory that editing is easier on a laptop (Page specs, screen 2). | Edits words (transcription boxes autosave), finds red-flagged uncertain words, optionally generates a draft, edits sender, recipient, date and status (saved with the Update details button), sets status draft or reviewed. | - for letters with many pages or many flags | Flags must hold up from a few to dozens. Long letters need a way to move between pages. |
| Share | Owner may copy the link on a phone and text it. | From details, opens share-link controls: create, copy, turn off. | = (anxiety: who can see it) | Plain statement of what the link allows; easy to turn off. |
| Return and find | Opens details on a phone to check something. | Index: search, filter by date or tag, open a letter. On the letter's details screen, below the last page, sees notes left by relatives and removes one via the inline "Yes, remove" / Keep confirm if needed. | + | Notes need a home on the owner's detail screen. Delete needs a confirmation that is not a browser dialog. |
| Leave | Closes the tab. | Logs out, or leaves it open. | + | Log out returns to login. |

Failure paths: wrong login or register error lands on the apology screen (a dead end that needs a way back); bad upload lands back on upload with an error.

### Relative journey

Entry is always an inbound link in a text or email. No prior context, no login.

| Phase | Phone | Laptop | Feel | Opportunity |
|---|---|---|---|---|
| First touch | Taps the link in a text. Opens in an in-app or default browser. Narrow screen, one hand, may be on mobile data. | Clicks the link in an email. Roomy screen. | = (unsure what it is) | First screen must explain itself in a line without instruction. |
| Orient | Sees the letter and one plain status line (transcribed by software, checked or not). No nav, no login prompt, no footer. | Same, with the page image beside the transcription (the side-by-side layout stays). | + | Status line tells them how far to trust the words. |
| Read | Scrolls pages; image and transcription stack on phone (layout decision in Phase 2). Taps an image to open it larger (no hover or magnifier on phone). Red flags are visible with a non-color cue. | Reads side by side; can use the magnifier. | + | Letters with many pages need a way to see how far along they are and to get to the end. |
| Notice | Spots a flagged word, or knows a name. | Same. | = | Flags give notes a job. |
| Leave a note | After the last page: reads existing notes (or sees a quiet empty line), types a note. First time: asked for a name inside the note form only; browser remembers it; "Not you?" resets. Keyboard opens on phone. | Same. | - if the form hides, loses text, or seems to need an account | No account, no sign-up step. Say who will see the note. |
| Finish | Sees their note appear under their name and date. Closes the tab. | Same. | + | Confirmation that the note was saved. |
| Return (optional) | Reopens the same link from the text. Name is remembered. | Same. | + | Link keeps working until the owner turns it off. |

Edge cases:
- **Mistyped link:** the relative lands on the bad-link page. It must not say whether a letter exists.
- **Revoked link:** the same bad-link page, same wording as mistyped, so the two cannot be told apart. The relative's next step is to ask the person who sent the link for a new one. The page says so in plain text and has no link to follow (no login, no account route, nothing that confirms a letter exists).
- **Phone:** all screens above work with one hand; tap targets and inputs sized for touch (specified in Phase 2); the image opens on tap instead of using the magnifier.
- **Letter with no transcription yet (owner):** index and details show an empty state (specified in screens 1 and 2). For a relative, a shared letter that has no transcription yet shows the images with a plain note that there is no transcription (owner may choose not to share one yet).
- **Letter with many pages:** owner and relative both need an orientation cue (which page, how many) and a quick route to the last page, where notes live.
- **Letter with no flags and with dozens of flags:** both must read as normal.

---

## IA

Structure: hub-and-spoke for the owner (the index is the hub; details, upload and share controls are spokes). The relative sees a single sequential page (letter, then notes) with no navigation, and one terminal error state (bad link). Organization is by task and chronology: letters are listed in a table that is searched and filtered by date and tag; pages within a letter are in page order (Rosenfeld/Morville). Few options at each decision point (Hick 1952).

### Navigation model

- **Owner global nav (layout wrapper, logged in):** brand (to index), Upload, Log Out.
- **Logged out (layout wrapper):** brand, Register, Log In.
- **Contextual (owner):** index row links to details; details links to share-link controls and back to the index (a back link is added; today only the brand does this).
- **Relative:** no global nav. Single bare layout. Links are in-page anchors, plus tapping a page image to open it full size in a new tab and a same-page "Reload this page" on the server-error page. No outbound or site links. No outbound or site links.
- **Phone capture:** no nav, own page outside the wrapper.

### Screen inventory

Reachability key: every screen has at least one entry point listed below. "Inbound" means outside the app (text, email, QR, bookmark).

#### Existing (8)

| # | Screen (template) | Route | Who | Entry points | Leads to |
|---|---|---|---|---|---|
| 1 | Index / library (`index.html`) | `/` | Owner, laptop and phone | Brand link; redirect after login, register, submit, delete; bookmark | Details (filename link), Upload (nav), search results (self), Log Out |
| 2 | Letter details (`details.html`) | `/details?id=` | Owner | Index row link (with search carried in); direct URL | Share-link controls (new link), index (back link, brand), Update details (saves, then returns to index) |
| 3 | Upload (`upload.html`) | `/upload` | Owner | Nav "Upload"; empty index prompt ("Click upload") | Transcription review for the new letter (inline on the same page), Submit transcriptions (to index), phone QR panel |
| 4 | Login (`login.html`) | `/login` | Owner | Nav "Log In" when logged out; any login-required route redirects here; redirect after logout | Index on success; Apology on error; Register |
| 5 | Register (`register.html`) | `/register` | Owner (first use) | Nav "Register"; link from login (added; today the nav only) | Index on success; Apology on error |
| 6 | Apology (`apology.html`) | error responses from login, register, submit | Owner | Server error responses only; not linked | Needs a way back to the previous screen (browser back today) |
| 7 | Phone upload (`phone_upload.html`) | `/m/<token>` | Owner on phone, no login | Inbound only: QR scan or typed link from the Upload page's phone panel | Phone message ("Sent" or error) |
| 8 | Phone message (`phone_message.html`) | `/m/<token>` responses | Owner on phone | After phone upload send; expired or used link; error returned within phone upload | Dead end by design (owner returns to laptop; an expired state should tell them how to get a new code) |

#### New (4)

| # | Screen | Route (proposed) | Who | Entry points | Leads to |
|---|---|---|---|---|---|
| 9 | Shared letter view | `/s/<token>` | Relative, phone and laptop | Inbound only: text or email link. Revisit from the same link. | Notes section (same page, below last page); bad-link page if token is wrong or revoked |
| 10 | Notes section with name prompt | Section of the shared view (and of details for the owner) | Relative; owner | Below the last page on shared view; on details below the last page. The name field appears only inside the note form. | Saved note appears in place; owner-only Remove, with the inline "Yes, remove" / Keep confirm; "Not you?" resets the name |
| 11 | Owner share-link controls | `/details?id=` > Share (proposed `/share/<letter_id>`) | Owner | "Share" control on details | Create link, copy link, turn off link; back to details |
| 12 | Bad-link page | any shared-view response with a bad token | Relative | Inbound: mistyped or revoked link; same page for both | No account route. Tells the relative to ask the person who sent it. Does not reveal whether a letter exists. |

#### Shared layout wrapper

| Item | Where it applies | Behavior |
|---|---|---|
| Layout wrapper (`layout.html`) | Screens 1 to 6 and 11 (owner, logged in or out) | Nav (brand, Upload, Log Out; or Register, Log In), flash alert area, main. The footer is removed in Phase 2 (it only held a validator badge). |
| Bare layout (new) | Shared view, notes section, bad-link page | No nav, no footer, no flash alerts. One column of content. |
| Phone layout (existing, standalone) | Screens 7 and 8 | Own head, no nav. Shares tokens with the wrapper but stays plainer. |

### Reachability check (DW-1.3)

- 1 Index: from login, brand, redirects. Reachable.
- 2 Details: from index rows. Reachable (requires at least one letter; empty state points to Upload).
- 3 Upload: from nav, and from the index empty state. Reachable.
- 4 Login: from nav, from any protected route. Reachable.
- 5 Register: from nav (and a link from login). Reachable.
- 6 Apology: from failed login, register or submit. Reachable by error only; has no outbound link today (gap, Phase 2: add a way back).
- 7 Phone upload: from the QR panel on Upload. Reachable.
- 8 Phone message: from phone upload send or an expired link. Reachable.
- 9 Shared view: from a share link. Reachable only after the owner creates one in screen 11; screen 11 is reachable from details. No orphan.
- 10 Notes: part of 9 and 2. Reachable.
- 11 Share controls: from details. Reachable.
- 12 Bad link: from any bad token on `/s/<token>`. Reachable.

No screen is unreachable.

### Open items passed to Phase 2

(All seven are resolved in Page specs; see the resolution table at the end of that section.)

1. Back links: details to index, apology to previous screen, register link on login.
2. Owner's notes: confirm placement in details (below the last page) and own-name posting.
3. Many-page letters: orientation cue and quick route to the last page (both devices).
4. Phone layout of the side-by-side image and transcription (stacked, with tap-to-open image).
5. Phone message expired state: what to do next.
6. Shared letter with no transcription yet: state and wording of the plain note.
7. Index and details delete: an inline confirmation (the "Yes, <verb>" / Keep pattern) in place of the browser dialog (the brief calls for confirmation; style is Phase 5).

Build dependency carried forward (not a design item): red flags, the flag count and the Next uncertain word button need per-word confidence data that the app does not store today. Page specs 2 and 9 define the state when that data is missing (see "No confidence data available").

---

## Flows

Notation: each step is an action; `[?]` is a decision; `END:` is an end state. Every branch ends. Principles: Hick 1952 (few options per decision), Fitts 1954 (primary action large and near), Nielsen #5 error prevention and #9 error recovery (1994).

### F1. Share-link creation (owner)

1. Owner is on Letter details and selects Share. Screen 11 opens.
2. `[?]` Is the letter already shared?
   - Yes: screen 11 opens in the Shared state. Go to step 6.
   - No: screen 11 opens in the Not-shared state with a plain statement of what a link allows.
3. Owner selects Create link. Button shows "Creating" and is disabled (blocks double press).
4. `[?]` Did it save?
   - No: inline error above the button, state stays Not-shared. Owner retries (back to 3) or leaves. END: no link exists.
   - Yes: go to 5.
5. Screen shows the link, Copy link, and (where the device supports it) Share.
6. Owner selects Copy link (or Share).
   - `[?]` Copy worked? Yes: button reads "Copied" for a few seconds, status announced. No: the link field is selected and a line says to copy it by hand.
7. Owner pastes the link into a text or email outside the app. END: link is live and sent.

Branch from step 6, owner later returns and selects Turn off link: inline confirm: "Turn off this link? Anyone who has it won't be able to open the letter. Notes are kept." with "Yes, turn off" and Keep.
- Keep: the confirm closes. END: link still live.
- Yes, turn off: the link stops working at once; notes stay. Screen shows the Turned-off state with Create a new link (a new address; the old one stays dead). END: link off.
- Turn off fails: inline error, link stays live and the screen says so. END: link still live.

### F2. Relative leaves a note (no account, no sign-up)

1. Relative taps or clicks the link in a text or email.
2. `[?]` Is the link good?
   - No (mistyped, turned off, malformed): screen 12. It says to ask the sender for a link. END: relative cannot read; has one clear next step.
   - Yes: screen 9 loads: heading, one-line explanation, status line, pages.
3. Relative reads. `[?]` Leave a note?
   - No: closes the tab. END: read only.
   - Yes: selects Jump to notes (or scrolls). Notes section (screen 10) is in view.
4. Relative reads existing notes or the quiet empty line.
5. `[?]` Does this browser remember a name?
   - Yes: form shows "Posting as <name>. Not you?" and the note box only. If Not you? is selected, the name is cleared and the name field appears.
   - No: name field and note box both appear. No other field, no password, no email.
6. Relative types the note (and name the first time). Selects Add note. Button reads "Adding" and is disabled.
7. `[?]` Result?
   - Name or note empty or too long: inline message beside the field, focus moves to the field, nothing typed is lost. Back to 6; if the relative stops instead, END: no note saved, nothing lost to them (the text is still on screen until they close the tab).
   - Save failed on a valid link (a server or network problem): inline error above the button, typed text and name kept. Retry goes to 6; giving up is END: no note saved, nothing lost silently.
   - Link turned off or unknown (one rule for every request, see screen 12): the response is the bad-link page (screen 12), same wording and status code. For a note post it also shows what the person typed (name and note) in a read-only, copyable block, "Your note, in case you want to keep it", which is not stored. There is no Retry and no Add note loop. END: note not saved; relative has the one next step (ask the sender) and can copy their text.
   - Saved: page returns to the notes section with the new note at the end, "Note added" announced, box cleared, name remembered. END: note visible to everyone with the link.
8. Later visit: same link, name already remembered, back to 3.

No step asks for an account, password, email, or verification.

### F3. Owner removes a note

1. Owner opens Letter details, selects Jump to notes (or scrolls past the last page).
2. Owner finds the note and selects Remove on it. The note's row is replaced in place by "Remove this note? It will disappear for everyone with the link and can't be undone." with "Yes, remove" and Keep. Focus lands on Keep.
3. `[?]` Choice?
   - Keep: row returns, focus goes back to that note's Remove. END: note unchanged.
   - Yes, remove: request sent; buttons disabled while it runs.
4. `[?]` Result?
   - Removed: row disappears, "Note removed" announced, focus moves to the notes heading. END: note gone for everyone with the link.
   - Failed: row returns with an inline error "Couldn't remove this note. It's still there. Try again." The note is still present. Owner retries (back to 2), or leaves. END: note still present.

Owners cannot edit a note; there is no Edit control anywhere.

### F4. Owner posts a note under their own name

1. Owner opens Letter details and selects Jump to notes (or scrolls past the last page).
2. Notes section shows "Posting as <username>"; there is no name field and no Not you?.
3. Owner types the note and selects Add note. Button reads "Adding" and is disabled.
4. `[?]` Result?
   - Note empty or too long: inline message by the box, focus moves to it, text kept. Back to 3, or END: no note saved.
   - Save failed: inline error above the button, text kept. Retry goes to 3, or END: no note saved.
   - Saved: page returns to the notes section with the note at the end, "Note added" announced, box cleared. END: note visible on this screen and to everyone with the link, if the letter is shared.

### Heuristic check: shared view (9) and notes (10)

Evaluated against Nielsen's heuristics (1994); findings use the 0 to 4 severity scale. This is a spec-level check, not user testing; it finds likely problems only.

| Heuristic | How the spec meets it | Severity if missing |
|---|---|---|
| #1 Visibility of system status | Status line under the heading says whether the words are checked. Every page is labelled "Page n of N". Add note shows "Adding", then "Note added" in a role=status line. A saved name shows as "Posting as X". Link state on screen 11 is always stated in words. | 3 |
| #2 Match with the real world | Wording is a letter and a note under a name, not "submit", "comment thread", "token" or "session". Notes sit after the last page like a note on the back. Underlined words are explained once in a plain key: "software was unsure". Status uses "Checked by the owner", not "reviewed". | 3 |
| #5 Error prevention | One link, one letter, read-only: relatives cannot change a transcription. Add note disables while sending. Remove, Turn off and Delete need an inline Keep choice, with Keep focused. A typed note is never discarded on error. Image taps open a new tab so a half-typed note stays. Enter in the note box adds a line, never submits. Note says who sees it before the relative types. | 4 |
| #3 User control and freedom | Not you? resets the name. Keep cancels each confirm. Revoke at any time. | 2 |
| #6 Recognition over recall | Name shown as "Posting as X" rather than asked again. Page labels instead of "remember where you were". | 2 |
| #9 Error recovery | Plain-text errors say what happened and what is kept. Bad link says what to do next. | 3 |

Result: no unmet item for the shared view or notes on the main paths. Two accepted limits. Names are unverified (decided in the brief); the notes block says so. A link turned off while the page is open cannot be told apart from an unknown link without leaking whether a letter exists, so every such request, including a note post, gets the same bad-link page (screen 12) with the next step (ask the sender); a note post also echoes the typed text in a copyable block so it is not lost. The specific reason is not given; recovery is by the sender, not in the app.
No-account check: F2 contains no account, password, email, or sign-up step. PASS.

---

## Page specs

### Conventions (apply to every spec)

- **Layouts.** Phone is the base (single column). Laptop adds columns at a content-driven width, about 720px, where an image and a 60-character text column can sit side by side; Phase 5 sets the exact value. Nothing is removed on phone, only stacked, reordered or turned into a link (responsive.md).
- **Touch.** Every interactive element is at least 44px by 44px on touch devices. Inputs and text areas use at least 16px text on phone so the browser does not zoom. No feature needs hover (hover only adds the magnifier on laptop).
- **Red.** Used only for uncertain words in the transcription. No red on errors, Delete, Remove or Turn off. Errors use a plain text label and a heavier rule (styling in Phase 5). Every flagged word also carries a wavy underline.
- **Confirms.** Delete (letter), Remove (note) and Turn off (link) use one pattern: the control is replaced in place by a question that names the consequence, a secondary button "Yes, <verb>" ("Yes, delete", "Yes, remove", "Yes, turn off") and a filled primary button "Keep". No modal, no browser dialog, no red on either button, no second confirmation. Focus lands on Keep. "Keep" is the only decline wording. These pairs need JavaScript, like the rest of the owner tools.
- **Status words.** Owner statuses Draft and Reviewed map to the relative's line: Draft is "Transcribed by software; not yet checked", Reviewed is "Checked by the owner".
- **States.** Each spec lists empty, error, and where relevant loading, saving or success. N/A rows carry the reason.
- **Copy (final, Phase 6).** Every quoted string in screens 9 to 12 and in the confirms is final text. Voice: plain, calm, second person, short sentences, sentence case, no exclamation marks, no "oops" or "sorry", no urgency, countdowns or guilt. Dates read "Dec 12, 2026". Errors follow one shape: a plain label ("Not saved", "Not created", "Not turned off", "Not removed"), what happened, what is kept, the next step; never red. Costs and visibility are stated beside the control, not after it. Text in `{braces}` is filled in by the app (name, date, count); it is not a placeholder.

### Layout wrapper (`layout.html`)

- **Purpose:** frame every owner screen (1 to 6) with navigation, messages and a reading column.
- **Entry:** wraps screens 1 to 6, 11. Not used by screens 7 to 10 and 12.
- **Blocks:** nav (brand to the index; logged in: Upload, Log Out; logged out: Register, Log In); flash area (only when messages exist); main; no footer.
- **States:**

| State | Spec |
|---|---|
| Logged in / logged out | Nav items differ as above. Current page is marked in words or weight, not color alone. |
| Flash empty | Flash area is absent, taking no space. |
| Flash present | Plain message line above main, role=status; error messages role=alert. Dismisses on the next navigation. |
| Loading | N/A: server-rendered. |
| Error | N/A: errors render in the page (flash or inline) or on the apology screen. |

- **Phone:** nav stays on one row (brand plus at most 3 short items fit at 390px); no collapse toggle, so nothing is hidden and no JavaScript is needed. Each nav link is a 44px target.
- **Bare shared layout (screens 9, 10 as shown to relatives, and 12):** a separate wrapper, not this one: no nav, no footer, no flash alerts, no login prompt, one reading column, a phone-first single column that adds side-by-side pages from 768px up. Messages appear inline in the page (note status, errors), never as flashes.
- **Laptop:** same nav, content in a left-aligned reading column; wide screens cap line length (about 65 characters for text, wider for the index table).
- **Exit:** every nav item.

### 1. Index / library (`/`)

- **Purpose:** find a letter and open it.
- **Entry:** brand, redirects after login, register, submit, delete.
- **Blocks:** heading; search row (text search, Search button, date, tag filter, Reset); count line when searched ("N letters match ..."); the letter list (filename link, date, sender, recipient, status, tags, snippet, Delete); a "Shared" word after the status for shared letters.
- **States:**

| State | Spec |
|---|---|
| Empty (no letters) | One sentence and a real Upload button, not a bare line of text. |
| Empty (search or filter finds nothing) | Count line plus "Clear the search" and Reset. Same for a tag or date filter. |
| Populated | List as above; match snippet highlights the search term (a bold or marked word, not red). |
| Letter with no transcription yet | The snippet cell reads "Not transcribed yet" (plain text, not an error), and the row still opens. |
| Delete confirm | Row's Delete becomes "Delete this letter, its pages and its notes? It can't be undone." (shared letter adds: "Its link will stop working.") with "Yes, delete" and Keep; Keep focused. On delete: redirect here, flash "Letter deleted". If it fails: inline role=alert line "Not deleted. Couldn't delete this letter. It's still here. Try again." |
| Error | `error_message` as an inline line above the list, role=alert. |
| Loading | N/A: server-rendered; tag and date filtering is instant in the page. |

- **Phone:** each letter is one stacked entry (filename link first, then sender to recipient and date, status, tags, snippet, then Delete). Search row stacks, Search button full width. This replaces the 8-column table.
- **Laptop:** table with the same fields.
- **Primary action:** open a letter (the filename link). **Exit:** details, Upload, Log Out, search.

### 2. Letter details (`/details?id=`)

- **Purpose:** read page and words side by side, correct them, set details, share, and read notes.
- **Entry:** index row link (search term carried in), after phone upload completes.
- **Blocks, in order:**
  1. "All letters" back link.
  2. Heading (filename); "Shared" or "Not shared" with a Share link to screen 11.
  3. Details fields: sender, recipient, date, status (Draft or Reviewed), tags, with the Update details button directly beside them and a status line next to it ("Saving" while it runs; on failure "Not saved. Your changes are still here. Try again."; on success the page returns to the index, so the success message is the index flash "Letter updated"). This is the only save for these fields and is separate from the per-page autosave. Update details saves and returns to the index with "Letter updated".
  4. Orientation line: "N pages. M uncertain words." with Jump to notes (shown at 2 or more pages, as on the shared view) and, when M > 0, a Next uncertain word button.
  5. For each page: label "Page n of N"; page image (left) beside transcription (right); search matches for this page when searching; save status line; Generate draft when enabled.
  6. Notes section (screen 10, owner variant) after the last page.
  7. No second save button: the Update details button stays with the fields at the top (Fitts: the working area is the fields, and a long letter would otherwise need a scroll past every page). Transcriptions are saved by their own autosave.
- **Flags (build dependency):** flags need per-word confidence data that the app does not store today. Flagged words appear in the transcription with the red wavy underline. A plain text box cannot style single words, so the edit surface must show flags inline (an editor that supports it) or, only if inline flags are not possible, fall back to a "Words to check" list above the box where tapping a word selects it in the box; for a letter with dozens of flags the list shows the first 10 with "Show all N". Open decision for the owner: the default is inline flags plus the count and Next uncertain word button; the list is a fallback for the build, not a second feature. This is a build dependency noted in the plan (per-word confidence is not stored today).
- **States:**

| State | Spec |
|---|---|
| Empty: letter with no pages | "This letter has no pages" with a link to Upload (today the screen is blank). |
| Empty: page with no transcription | Box shows "Not transcribed yet" placeholder; Generate draft offered if enabled. Reads as "not yet", not an error. |
| No flags | Orientation line omits the count and the Next button. The transcription looks normal. |
| Dozens of flags | Same underline on every flagged word, no banner, no standalone list; the count and Next uncertain word button (44px) let the owner step through. (The "Words to check" list appears only if the editor cannot show flags inline; see Flags.) |
| Autosave: saving | Under the page's box: "Saving". |
| Autosave: saved | "Saved". After about 4 seconds it steps to a softer tone and the word stays (no fade; see DESIGN.md). |
| Autosave: failed | Stays visible: "Not saved. Your text is still here. Keep typing, or press Update details to try again." role=alert. |
| Details fields | Not autosaved. Sender, recipient, date, status and tags are saved only by Update details (block 3); its saving and failed states show beside the button, and success returns to the index. Autosave applies to the transcription boxes only. |
| No confidence data available | The app stores no per-word confidence today, and can fail to have it for any letter. No flags are drawn, the orientation line omits the count and the Next uncertain word button, no key or "Words to check" list is shown, and the status line stays. Nothing breaks; the letter reads as a letter with no flags. |
| Drafting (Generate draft) | Button disabled with "Drafting", then the draft note "Draft from Claude, please check." Existing messages stay. |
| Error | `error_message` inline above the form, role=alert. |
| Loading | N/A for the page: server-rendered. Images may load slowly, so each image reserves its space to avoid jumping. |

- **Phone:** one column. Fields stacked. Each page: image first (tap opens the full image in a new tab; there is no magnifier), transcription below at reading size (17 to 18px). PDF pages show an "Open page n (PDF)" link instead of the embedded frame (an embedded frame traps scrolling on touch). An advisory line at the top says editing is easier on a laptop; the boxes still work and autosave. Update details is full width, beside the fields at the top.
- **Laptop:** the existing side-by-side layout stays: image left, transcription right, per page. Fields in a row. Hover magnifier on images; PDF pages stay embedded. With no JavaScript, the image is still a link to the full-size image.
- **Primary action:** Update details. **Exit:** All letters, Share, Update details (returns to the index), Jump to notes.

### 3. Upload (`/upload`)

- **Purpose:** add a letter from files, or start a phone capture, then check the transcription.
- **Entry:** nav Upload; index empty state.
- **Blocks:** heading; file field (PDF, PNG, JPG, several allowed); sender, recipient, date; Upload button; "Upload from phone" button with its panel (QR code, link, status line); after upload, a review form (status, tags, each page image beside its transcription, Submit transcriptions). The demo tag options (Apple, Banana) are replaced by real tags.
- **States:**

| State | Spec |
|---|---|
| Empty | No file chosen: the field says so; sending with no file shows "Choose at least one file" inline. |
| Loading (upload and transcription running) | Upload button disabled and reads "Uploading", with a role=status line "This can take a minute. Keep this page open." Fields stay filled. |
| Success | `success_message` above the review form; the review form appears. |
| Error | `error_message` inline above the form, role=alert; wrong file type and too-large files are named. Entered sender, recipient and date are kept. |
| Phone panel: idle | Button "Upload from phone". |
| Phone panel: waiting | QR, link, "Waiting for photos". |
| Phone panel: done | "Photos received. Opening your letter" then opens details. |
| Phone panel: expired | "This code has expired." and button "Make a new code". |
| Phone panel: localhost | Existing note about using the computer's Wi-Fi address stays, shown only when needed. |
| Phone panel: poll fails | Silent retry; if it keeps failing, "Can't check for photos. Make a new code." |

- **Phone:** form fields stacked and full width; the file field offers the camera. Phone panel sits below the form.
- **Laptop:** form in a narrow column; review form uses the same side-by-side page layout as details.
- **Primary action:** Upload (then Submit transcriptions). **Exit:** index, details of the new letter.

### 4. Login (`/login`)

- **Purpose:** let the owner in.
- **Entry:** nav Log In; any protected route; after logout.
- **Blocks:** heading; username; password; Log In button; "New here? Register" link.
- **States:**

| State | Spec |
|---|---|
| Empty | Fields empty, labels visible (a label, not only a placeholder). |
| Error | The server answers with the apology screen (6), which links back here. Inline errors would be better but need a code change, so they are noted for later, not specified. |
| Loading | N/A: one request, instant for one user. |

- **Phone:** single column, inputs 16px or more, labels above fields; correct autocomplete hints so a password manager can fill.
- **Laptop:** the same narrow column, left-aligned.
- **Primary action:** Log In. **Exit:** index; apology on error; Register.

### 5. Register (`/register`)

- **Purpose:** create the owner account (first use).
- **Entry:** nav Register; link from login.
- **Blocks:** heading; username; password; confirm password; Register button; "Already registered? Log in" link.
- **States:**

| State | Spec |
|---|---|
| Empty | Fields empty, labels visible. |
| Error | Missing field, mismatch and already-registered answer with the apology screen, which links back here. |
| Loading | N/A: one instant request. |

- **Phone / Laptop:** as screen 4.
- **Primary action:** Register. **Exit:** index; apology; Log In.

### 6. Apology (error response)

- **Purpose:** say what went wrong and give a way back.
- **Entry:** failed login, register, or submit.
- **Blocks:** short heading; the error message as text (today it appears only inside a meme image from an outside service, so it is not readable text and breaks offline); a "Go back" link to the screen that failed (previous page, else index).
- **States:**

| State | Spec |
|---|---|
| Populated | Message shown. |
| Empty (no message) | Falls back to a generic line plus the back link. |
| Error | N/A: this screen is the error state. |
| Loading | N/A: static response. |

- **Phone / Laptop:** same single narrow column; Go back is a 44px target.
- **Primary action:** Go back. **Exit:** previous screen. The meme image is dropped; it conflicts with the calm identity (a design call for the owner to confirm).

### 7. Phone upload (`/m/<token>`)

- **Purpose:** take photos of each page and send them fast, one-handed.
- **Entry:** QR scan or typed link only. Standalone page, no nav, no login.
- **Blocks:** heading; one instruction line; error line when present; camera button (large); count line; Send; Start over.
- **States:**

| State | Spec |
|---|---|
| Empty (no photos) | Count line says "No photos yet." Send disabled. |
| Photos ready | "N photos ready. Take the next page, or tap Send." Send enabled. |
| Loading (sending) | Send disabled and reads "Sending N photos". A role=status line says to keep the page open. Large photos on mobile data may take time. |
| Success | Moves to screen 8 ("Sent"). |
| Error | Plain line above the form, role=alert: the photos were not sent and must be taken again (the browser cannot keep them). |
| Start over | Clears all photos so a bad shot can be dropped. Count returns to "No photos yet." |

- **Phone:** single column, camera button and Send each full width and at least 44px tall, Send near the bottom of the screen.
- **Laptop:** not a target device, but the page must not break: the same narrow column, centered.
- **Primary action:** Send. **Exit:** screen 8. No nav, by design.

### 8. Phone message (`/m/<token>` responses)

- **Purpose:** tell the phone user what happened and what to do next.
- **Entry:** after Send, or an expired or used link.
- **Blocks:** heading; one message paragraph; no controls (the code is used up).
- **States:**

| State | Spec |
|---|---|
| Success ("Sent") | "Your photos are on their way. Check your computer." Adds: to send another letter, make a new code on the computer. |
| Expired or used link | Says the link has expired and what to do: on the computer, open Upload and make a new code. |
| Send failed | Names the problem (too large, wrong type) and says to go back and try again; links to the capture page only if the code still works. |
| Empty | N/A: the page always carries a message. |
| Loading | N/A: static response. |

- **Phone / Laptop:** same single narrow column.
- **Primary action:** none (read and put the phone down). **Exit:** dead end by design, and the message names the next step on the computer.

### 9. Shared letter view (`/s/<token>`)

- **Purpose:** let a relative read a letter and know how far to trust the words. Bare layout: no nav, no footer, no flash alerts, no login prompt.
- **Entry:** inbound link only (text, email, or the same link again). Page asks search engines not to index it, and sends no referrer.
- **Blocks, in order:**
  1. Heading: "{sender} to {recipient}, {date}". A missing part is dropped with its joining word; with all three missing the heading is "A shared letter". Browser tab title: the same text.
  2. One explanatory line: "Someone shared this letter with you. You can read it and add a note."
  3. Status line (plain text, no badge): "Transcribed by software; not yet checked" or "Checked by the owner" (or "Not transcribed yet" when there is no transcription).
  4. When the letter has 2 or more pages: "{N} pages" (for example "3 pages") and a link "Jump to notes" (an in-page anchor).
  5. When the letter has any flags: a one-line key, once: "Underlined words are ones the software wasn't sure of."
  6. For each page: label "Page {n} of {N}"; page image beside the transcription; the image is a link that opens the full image in a new tab (the only link on the page besides in-page anchors). Image alt text: "Page {n} of {N}, opens full size in a new tab". PDF pages: link "Open page {n} (PDF)".
  7. Notes section (screen 10).
- **States:**

| State | Spec |
|---|---|
| Populated | As above. |
| Empty: letter with no pages | Heading, status line and notes section still render; the body where the pages would be says "This letter has no pages yet." No page labels, no key, no Jump to notes. The status line reads "Not transcribed yet". This also covers pages removed after a link was shared. |
| Empty: letter with no transcription yet | Images shown; the text side says "No transcription yet for this page."; the status line reads "Not transcribed yet". Notes still available. |
| No flags | Key and flag styling absent; the page reads as normal. |
| Dozens of flags | Same treatment on every flagged word and the same one-line key; no count, no summary, no banner for relatives. |
| Error: an image fails to load | An image cannot display a page, so the fallback is text. The alt text carries the next step: "Page image unavailable. This link may have been turned off. Ask the person who sent it for a new link." A visible text line with the same words sits under the failed image. The transcription stays readable. A direct visit to a turned-off image address returns the bad-link page (screen 12). The wording is identical for a turned-off and an unknown link, so it does not reveal whether a letter exists. |
| No confidence data available | The app stores no per-word confidence today. No flags are drawn, no key is shown, the status line stays, and nothing breaks. (Flags are a build dependency.) |
| Error: server error | A plain page, tab title "Something went wrong": "Something went wrong. Try again in a moment." with a "Reload this page" button (a same-page action, an allowed in-page exception to the no-links rule). Not the bad-link page and never reveals anything about the letter. |
| Bad or turned-off link | Screen 12 ("This link isn't working"). |
| Loading | N/A for the text (server-rendered), so no copy. Images reserve their height so the page does not jump while loading. |

- **Phone:** single column. Each page: image first, then transcription at reading size (17 to 18px, at least 1.5 line height). Tapping an image opens it full size in a new tab for pinch-zoom (no magnifier, no hover). PDF pages show "Open page n (PDF)" instead of an embedded frame. Jump to notes sits under the status line.
- **Laptop:** the same shared view; from 768px up image sits beside transcription per page (the existing layout). PDF pages show "Open page n (PDF)" as on phone (relatives get no embedded frame). Hover magnifier on images; with no JavaScript the image is still a link to the full-size image. Reading column capped for comfortable line length.
- **Primary action:** read, then Jump to notes. **Exit:** none (the relative closes the tab); no outbound or site links. Allowed in-page exceptions: Jump to notes, tapping an image to open it, and Reload this page.

### 10. Notes section with name prompt (on screens 9 and 2)

- **Purpose:** show what family have added and let the reader add one under their name.
- **Entry:** after the last page on 9 and on 2.
- **Blocks, in order:**
  1. Heading "Notes" (in-page anchor target).
  2. One line saying who sees notes: relative view "Everyone with this link can see notes. Names aren't checked."; owner view "Notes are visible to anyone who has this letter's link. Names aren't checked."
  3. Notes list, oldest first. Each note: the text in a quiet muted italic with a thin left rule; name and date beneath in small type (attribution 13px; note text 15px, which meets the plan's 14px and 13px minimums). No cards, no red. Owner view adds a Remove control per note.
  4. Add-a-note form: note box (label "Add a note"), and the name field (label "Your name", helper "Shown beside your note. It isn't checked, and everyone with this link can see it.") only when the browser has no remembered name. When JavaScript is available the helper adds: "This browser will remember it, so you only type it once." If a name is remembered: "Posting as {name}." followed by a button "Not you?" instead. Button "Add note". Each note reads "{name}, {date}" beneath its text. Owner view: "Posting as {username}." with no "Not you?".
- **Name memory:** the name is typed once and kept in the browser on this device. Not you? clears it and shows the field. Clearing browser data forgets it. With no JavaScript the field shows every time. The name field is only ever inside this form.
- **Owner variant (details):** no name field; "Posting as <username>". Remove on each note, with the inline confirm. No Edit anywhere.
- **States:**

| State | Spec |
|---|---|
| Empty (no notes) | Relative: "No notes yet. If you know something about this letter, such as who is in it or where it was written, you can add it below." Owner: "No notes yet. Notes from people with the link appear here." |
| Populated | List as above. With more than 5 notes a link "Skip to add a note" appears above the list. No paging. |
| Name remembered | "Posting as {name}." and "Not you?" and the note box only. Activating Not you?: the name is cleared, the name field appears and takes focus, role=status "Name cleared." |
| Name not known | Name field (label and helper above) plus note box. |
| Validation: note empty | Inline message by the box: "Write a note to add it." Focus moves to the box. |
| Validation: name empty | Inline message by the name field: "Add your name so people know who wrote this." Focus moves to the field. |
| Validation: too long | From 900 characters a counter reads "{n} of 1,000". Over the limit, an inline message: "This note is {n} characters. The limit is 1,000, so {over} need to go." Text is kept. |
| Saving | Add note disabled and reads "Adding" (role=status). Pressing Enter in the note box adds a line, never submits. Pressing Enter in the name field moves focus to the note box and does not submit. |
| Success | Page returns to this section (anchor) with the new note at the end; role=status "Note added"; box cleared; name kept (shown as "Posting as {name}."). The server answers the post with a redirect back to this section (redirect after POST), so a refresh does not post it twice. |
| Error: save failed (valid link) | Inline message directly above Add note, role=alert: "Not saved. Your note didn't go through. What you typed is still here. Try again in a moment." No flash (the bare layout has none) and no red. |
| Link turned off or unknown at post time | Not an inline variant: the response is the bad-link page (screen 12), exactly as for any request with such a token. It also shows the typed name and note in a read-only, copyable block (copy as in screen 12), not stored. No retry loop. Ends the flow at F2 step 7. |
| Owner: remove confirm | Note row becomes "Remove this note? It will disappear for everyone with the link and can't be undone." with "Yes, remove" (secondary button) and Keep (secondary button), Keep focused. |
| Owner: removed | Row disappears; "Note removed" announced (role=status); focus moves to the heading. |
| Owner: remove failed | Row returns with an inline role=alert line: "Not removed. Couldn't remove this note. It's still there. Try again." |

- **Phone:** note box full width at 16px or more (note text stays 15px; the box itself is 16px or more); name field full width; Add note full width, 44px or taller. The page scrolls so the field stays visible above the keyboard. Remove control is a 44px target.
- **Laptop:** list and form in the same reading column as the letter text, not wider.
- **Primary action:** Add note. **Exit:** none for the relative; owner continues on details.

### 11. Owner share-link controls (`/share/<letter_id>`)

- **Purpose:** create, copy and turn off one letter's link, and say plainly what it allows.
- **Entry:** Share link on Letter details.
- **Blocks:** back link "Back to letter"; heading "Share this letter"; plain statement: "Anyone with the link can read this letter and its notes, and can add notes. They can't change anything. Anyone you send the link to can also pass it on. You can turn the link off whenever you like."; notice if the letter is Draft: "They'll see: transcribed by software; not yet checked."; notice if it has no transcription: "They'll see page images only."; link area (state below); note count ("No notes yet.", "1 note", "{n} notes"). Browser tab title: "Share this letter".
- **States:**

| State | Spec |
|---|---|
| Not shared (empty) | "This letter isn't shared." Button "Create link". |
| Letter has no pages | Create link is disabled with one line of reason: "Add at least one page before sharing." If pages are removed after a link exists, the link keeps working and this screen tells the owner: "This letter has no pages now. The link still works, and people who open it see 'This letter has no pages yet.'" |
| Creating (saving) | Button disabled, reads "Creating" (role=status). When done, role=status "Link created." |
| Shared | Label "Link to this letter"; link in a read-only field (selects all on focus); buttons "Copy link" and "Share" (where the device supports it; the share sheet carries the title "A letter shared with you" and the link); "Created {date}."; button "Turn off link". |
| Copied | Button text changes to "Copied" for about 4 seconds, then returns to "Copy link"; role=status "Link copied." |
| Copy failed | The field is selected and a role=status line says: "Couldn't copy automatically. The link is selected, so you can copy it by hand." |
| Turn off confirm | "Turn off this link? Anyone who has it won't be able to open the letter. Notes are kept." with "Yes, turn off" (secondary) and Keep (filled primary); Keep focused. Keep closes the confirm and nothing changes. |
| Turned off | role=status "Link turned off." then the standing text "The link is turned off. Nobody can open the letter with it. Notes are kept." plus button "Create a new link" and the helper "A new link has a new address. The old one stays off." |
| Error | Inline role=alert line above the button. Create: "Not created. Couldn't create the link, so nothing is shared. Try again." Turn off: "Not turned off. Couldn't turn off the link, so it still works. Try again." The state shown is the true state, reloaded. |
| Loading | N/A for the page (server-rendered), so no copy; only the buttons show pending states ("Creating"). |

- **Phone:** one column; the link field and each button are full width and 44px or taller; Share opens the phone's share sheet so the link can go straight into a text.
- **Laptop:** link field and Copy link on one row; Turn off link set apart below.
- **Primary action:** Create link, then Copy link. **Exit:** Back to letter; nav.

### 12. Bad-link page (any bad token on `/s/<token>`)

- **Purpose:** tell a relative the link isn't working and what to do, without revealing whether a letter exists. Bare layout.
- **Entry:** a mistyped, malformed or turned-off link. One rule for every request that carries a turned-off or unknown token (page load, note post, image request): the same bad-link page, same wording, same status code (404), no timing difference. The only addition: for a note post, a read-only, copyable block "Your note, in case you want to keep it" shows the name and note the person typed. It is echoed back from their own request and is not stored, so it reveals nothing about any letter. An image request returns this page when visited directly; inside an open page a failed image shows the text fallback in screen 9.
- **Blocks:** browser tab title "Link not working"; heading "This link isn't working"; one paragraph, final text: "It may have been typed wrong, or it may have been turned off. Ask the person who sent it to you for a new link." The same text serves a mistyped, malformed, unknown and turned-off link. No link, no login, no account route, no letter title, no owner name, no date. Note-post variant adds, below the paragraph: heading "Your note, in case you want to keep it", one line "It wasn't saved. Select the text below to copy it.", then a read-only block showing "Name: {name}" (line omitted if blank) and "Note: {note}", printed as plain escaped text from the person's own request.
- **States:**

| State | Spec |
|---|---|
| Default | As above. This page is the single error state. HTTP 404 for every case. |
| Empty | N/A: the page has fixed content, so no variable copy. |
| Error | N/A: this page is the error state for screen 9. A server fault on `/s/<token>` shows screen 9's "Something went wrong" page, never this one. |
| Loading | N/A: static, no data lookup shown, so no copy. |

- **Phone / Laptop:** single narrow column with generous space above the heading; text only, so identical at both widths.
- **Primary action:** none; the next step is outside the app (message the sender). **Exit:** none, by design.

### Phase 1 open items: where each is resolved

| # | Open item | Resolved in |
|---|---|---|
| 1 | Back links, apology way back, register link on login | Screens 2 (All letters), 6 (Go back), 4 (Register link), 5 (Log in link) |
| 2 | Owner's notes placement and own-name posting | Screens 2 and 10 (owner variant) |
| 3 | Many pages: orientation and route to the last page | "Page n of N", Jump to notes, Next uncertain word (screens 2, 9) |
| 4 | Phone layout of image and transcription | Screens 2 and 9: stacked, image first, tap to open full size |
| 5 | Phone message expired state | Screen 8 |
| 6 | Shared letter with no transcription | Screen 9 empty state ("No transcription yet", status "Not transcribed yet") |
| 7 | Delete confirmation | Conventions and screen 1 (inline "Yes, delete" / Keep) |
| Review Major 1 | Relative's note failure state | Screen 10, "Error: save failed (valid link)"; a turned-off or unknown link goes to screen 12 |
| Review Major 2 | Bad-link next step | Screen 12; Journey edge case edited to match |
