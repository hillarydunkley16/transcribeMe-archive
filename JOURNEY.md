# JOURNEY: Letter Archive

Status: Phase 1 (Job, Journey, IA). Flows and Page specs are added in Phase 2.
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
| Correct | Possible but not designed for; laptop is the editing device. | Edits words, finds red-flagged uncertain words, optionally generates a draft, edits details (autosave), sets status draft or reviewed. | - for letters with many pages or many flags | Flags must hold up from a few to dozens. Long letters need a way to move between pages. |
| Share | Owner may copy the link on a phone and text it. | From details, opens share-link controls: create, copy, turn off. | = (anxiety: who can see it) | Plain statement of what the link allows; easy to turn off. |
| Return and find | Opens details on a phone to check something. | Index: search, filter by date or tag, open a letter. Sees notes left by relatives, removes one via inline Remove / Keep if needed. | + | Notes need a home on the owner's detail screen. Delete needs a confirmation that is not a browser dialog. |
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
- **Revoked link:** the same bad-link page, same wording as mistyped, so the two cannot be told apart. The relative's next step is to ask the owner for a new link; the page gives them somewhere to go that is not a login.
- **Phone:** all screens above work with one hand; tap targets and inputs sized for touch (specified in Phase 2); the image opens on tap instead of using the magnifier.
- **Letter with no transcription yet (owner):** index and details show an empty state. For a relative, a shared letter that has no transcription yet shows the images with a plain note that there is no transcription (owner may choose not to share one yet).
- **Letter with many pages:** owner and relative both need an orientation cue (which page, how many) and a quick route to the last page, where notes live.
- **Letter with no flags and with dozens of flags:** both must read as normal.

---

## IA

Structure: hub-and-spoke for the owner (the index is the hub; details, upload and share controls are spokes). The relative sees a single sequential page (letter, then notes) with no navigation, and one terminal error state (bad link). Organization is by task and chronology: letters are listed in a table that is searched and filtered by date and tag; pages within a letter are in page order (Rosenfeld/Morville). Few options at each decision point (Hick 1952).

### Navigation model

- **Owner global nav (layout wrapper, logged in):** brand (to index), Upload, Log Out.
- **Logged out (layout wrapper):** brand, Register, Log In.
- **Contextual (owner):** index row links to details; details links to share-link controls and back to the index (a back link is added; today only the brand does this).
- **Relative:** no global nav. Single bare layout. The only links are in-page.
- **Phone capture:** no nav, own page outside the wrapper.

### Screen inventory

Reachability key: every screen has at least one entry point listed below. "Inbound" means outside the app (text, email, QR, bookmark).

#### Existing (8)

| # | Screen (template) | Route | Who | Entry points | Leads to |
|---|---|---|---|---|---|
| 1 | Index / library (`index.html`) | `/` | Owner, laptop and phone | Brand link; redirect after login, register, submit, delete; bookmark | Details (filename link), Upload (nav), search results (self), Log Out |
| 2 | Letter details (`details.html`) | `/details?id=` | Owner | Index row link (with search carried in); direct URL | Share-link controls (new link), index (back link, brand), Submit (reloads to index) |
| 3 | Upload (`upload.html`) | `/upload` | Owner | Nav "Upload"; empty index prompt ("Click upload") | Transcription review for the new letter (inline on the same page), Submit (to index), phone QR panel |
| 4 | Login (`login.html`) | `/login` | Owner | Nav "Log In" when logged out; any login-required route redirects here; redirect after logout | Index on success; Apology on error; Register |
| 5 | Register (`register.html`) | `/register` | Owner (first use) | Nav "Register"; link from login (added; today the nav only) | Index on success; Apology on error |
| 6 | Apology (`apology.html`) | error responses from login, register, submit | Owner | Server error responses only; not linked | Needs a way back to the previous screen (browser back today) |
| 7 | Phone upload (`phone_upload.html`) | `/m/<token>` | Owner on phone, no login | Inbound only: QR scan or typed link from the Upload page's phone panel | Phone message ("Sent" or error) |
| 8 | Phone message (`phone_message.html`) | `/m/<token>` responses | Owner on phone | After phone upload send; expired or used link; error returned within phone upload | Dead end by design (owner returns to laptop; an expired state should tell them how to get a new code) |

#### New (4)

| # | Screen | Route (proposed) | Who | Entry points | Leads to |
|---|---|---|---|---|---|
| 9 | Shared letter view | `/s/<token>` | Relative, phone and laptop | Inbound only: text or email link. Revisit from the same link. | Notes section (same page, below last page); bad-link page if token is wrong or revoked |
| 10 | Notes section with name prompt | Section of the shared view (and of details for the owner) | Relative; owner | Below the last page on shared view; on details below the last page. The name field appears only inside the note form. | Saved note appears in place; owner-only "Remove / Keep" inline; "Not you?" resets the name |
| 11 | Owner share-link controls | `/details?id=` > Share (proposed `/share/<letter_id>`) | Owner | "Share" control on details | Create link, copy link, turn off link; back to details |
| 12 | Bad-link page | any shared-view response with a bad token | Relative | Inbound: mistyped or revoked link; same page for both | No account route. Tells the relative to ask the person who sent it. Does not reveal whether a letter exists. |

#### Shared layout wrapper

| Item | Where it applies | Behavior |
|---|---|---|
| Layout wrapper (`layout.html`) | Screens 1 to 6 (owner, logged in or out) | Nav (brand, Upload, Log Out; or Register, Log In), flash alert area, main, footer. |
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

1. Back links: details to index, apology to previous screen, register link on login.
2. Owner's notes: confirm placement in details (below the last page) and own-name posting.
3. Many-page letters: orientation cue and quick route to the last page (both devices).
4. Phone layout of the side-by-side image and transcription (stacked, with tap-to-open image).
5. Phone message expired state: what to do next.
6. Shared letter with no transcription yet: state and wording of the plain note.
7. Index and details delete: an inline confirmation (Remove / Keep style) in place of the browser dialog (the brief calls for confirmation; style is Phase 5).
