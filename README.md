# Letter Archive

#### Video Demo:

#### Description:

Letter Archive is a private web app for keeping handwritten family letters. You photograph or scan a letter, upload its pages, type out what it says beside each scan, and later find any letter by searching for a word in it. It is built for one family's collection, so everything is private by default: you only ever see your own letters, and the only way anyone else sees one is a link you choose to make.

**What you can do**

- **Keep letters.** Register, log in, and add a letter with a sender, a recipient and a date, which can be partial or unknown. Upload its pages as images or a PDF. The pages stay in order.
- **Transcribe beside the scan.** Each page shows its image next to a text box. Typing saves by itself, and a letter is marked draft or reviewed. The status saves as soon as you change it.
- **Upload from a phone.** The upload page shows a QR code. Scan it, take photos of the pages, and the letter appears on the computer. The phone needs no login, because the one-time code in the link is the credential. It expires after about ten minutes.
- **Get a first draft from Claude.** A "Generate draft" button sends one page image to Claude and fills the text box with a first reading. It keeps the original spelling and line breaks, and marks `[illegible]`, `[word?]` and crossed-out text. It never overwrites text you have already written or reviewed, and it says clearly when a call fails. On five pages of my own handwriting, the model I chose (Sonnet) had a mean word error of 7.7%, against 41.0% for the smaller Haiku, so Sonnet is the default. The comparison is in `eval/RESULTS.md`.
- **Check the uncertain words.** Words Claude was unsure of are underlined, and a "Words to check" list with Next and Mark checked buttons walks you through them.
- **Search.** Full-text search over every transcription, with matching words highlighted. Search uses Postgres's built-in full-text indexes.
- **Share with relatives.** One private link per letter lets anyone read it without an account. They see the scans beside the transcriptions, can add a note under a name they type, and can change nothing else. The owner can turn a link off or replace it.

**Why it is built the way it is**

- **Share links are never stored.** A link is the letter id, a generation number and an HMAC signature made with the app's secret key. The database only records whether sharing is on and the current generation, so a copy of the database alone cannot reveal a working link. Turning a link off, or making a new one, kills the old address. Every kind of bad link shows the same page, so nobody can tell whether a letter exists.
- **It runs on Vercel, which has no permanent disk.** Scans go to a private Vercel Blob store and are read back through the app, so only a letter's owner (or someone holding its share link) can see an image. The laptop uploads straight from the browser to Blob, which gets around the size limit on a serverless request. The database is Neon Postgres.
- **The rate limiter lives in the database.** Serverless functions share no memory, so a counter in the app would reset on every request. Counts are stored in a `rate_hits` table. It limits bad share-link guesses and notes from relatives.
- **CSRF protection, with deliberate exceptions.** Every form and every `fetch` call that changes data sends a token. The phone upload routes and the relatives' note post are exempt on purpose: neither has a session for another site to ride on, and a signed or one-time link is the credential instead.
- **Claude is only called from the server.** The API key is an environment variable and never reaches the browser. A draft call is capped at 50 seconds with one retry so the worst case fits inside the function's 120 second limit.
- **Everything was built test first.** The test suite has more than 600 Python tests and more than 50 JavaScript tests, and each feature has a written spec (`SPEC-*.md`) and a task plan (`tasks/`).

**Where things are**

| File or folder | What it does |
|---|---|
| `app.py` | The Flask app: routes for login, upload, details, search, autosave, drafts, phone pairing, share links and notes |
| `models.py`, `schema.py` | The database tables, and `init_db()`, the one place tables and indexes get created |
| `storage.py` | Saves, reads and deletes scans on local disk or Vercel Blob, so the rest of the app never touches paths |
| `drafting.py` | Builds the Claude request and keeps only the transcription from the reply |
| `search.py` | Full-text search and highlighting |
| `flags.py`, `static/flags.js` | The rule for finding uncertain words, shared by Python and JavaScript |
| `sharing.py`, `notes.py` | Signed share links, and checking and saving notes from relatives |
| `pairing.py` | One-time phone upload tokens, stored only as hashes |
| `ratelimit.py` | The database-backed rate limiter |
| `templates/`, `static/` | Pages, styles and the scripts for autosave, drafts, uploads, the QR flow and notes |
| `api/blob-token.ts` | The small function that lets the browser upload straight to Blob |
| `scripts/` | `init_db.py`, a script that loads sample pages into a demo account, and the model comparison |
| `tests/` | The Python test suite |

The sections below cover setup, versions, data, rules and deploying to Vercel. The live app is at https://letter-archive-six.vercel.app.

## Project notes

It is a CS50 final project. It works fully without AI, and Claude adds first drafts for the transcriber to review.

## Tech Stack


| Part           | Choice                                  |
| -------------- | --------------------------------------- |
| Backend        | Python with Flask                       |
| Database       | Postgres                                |
| Frontend       | HTML, CSS, JavaScript                   |
| AI (from v2.0) | Claude API, called only from the server |
| Demo data      | Sample letters only, no client material |

### Database setup (Postgres)

The app reads `DATABASE_URL` from the environment or from `.env` (the real environment wins), for example `postgresql://user@localhost:5432/letter_archive`. It will not start without it.

Set `SECRET_KEY` the same way. It signs the login cookie and every share link, and the app will not start without it. **Changing it logs everyone out and turns off every share link.** Make one with `python -c "import secrets; print(secrets.token_hex(32))"`. Create the tables (and upgrade an older database) with `python scripts/init_db.py`; it is safe to run again.

The tests wipe and recreate every table, so they use a separate database set in `TEST_DATABASE_URL`, for example `postgresql://user@localhost:5432/letter_archive_test`. pytest refuses to run if that variable is unset, is the same as `DATABASE_URL`, or names a database without `test` in its name.

```
TEST_DATABASE_URL=postgresql://user@localhost:5432/letter_archive_test .venv/bin/python -m pytest
```




## Versions

v1.0 is the minimum to submit. Each later version starts only when the one before it works.

### v1.0: Manual archive

- [x] Register, log in, log out
- [x] Add a letter with date, sender and recipient
- [x] Upload one or more page images, kept in order
- [x] Type a transcription beside each page image
- [x] Mark a letter as draft or reviewed
- [x] Browse by date and search by keyword

**Done when:** a new user can upload a two-page letter, transcribe it and find it by searching.
letter metadata 

```html
  <!-- <td>{{letter.transcribed_pages[:20]}}</td> -->
```

**documents** (one row per uploaded PDF)

- `id` (primary key)
- `user_id` (foreign key to `users.id`)
- `folder_name` (the subfolder under `uploads`)
- `original_filename`
- `sender`
- `recipient`
- `letter_date`
- `page_count`
- `uploaded_at`

**pages** (one row per page of a document, holds the transcription)

- `id` (primary key)
- `document_id` (foreign key to `documents.id`)
- `page_number`
- `transcription` (text, can start empty)
- `updated_at`
- a unique constraint on (`document_id`, `page_number`)

make a transcriptions table 

file type --> comes from file

sender --> form  
recipient --> form  
date --> form 

### v1.1: Easier transcribing and organizing

- [x] Zoom and pan on the scan
- [x] Autosave
- [x] Tag letters, then filter the home list by tag (free-text tags, no person/place/topic types)
- [x] Full-text search with highlighted matches (SQLite FTS5 at first, now Postgres full-text search)
- [x] Delete
- [x] Upload from a phone by scanning a QR code (see below)

**Done when:** you can transcribe a page without pressing save and filter letters by a person.

#### Phone upload via QR code

Photograph a letter with a phone and have it appear on the computer, the same way identity-verification sites pair a phone with a desktop session.

1. The upload page asks the server for a pairing session. The server creates a random token (`secrets.token_urlsafe`), stores it with the user's id and an expiry of about 10 minutes, and shows a QR code of `/m/<token>`.
2. The phone scans the code and opens a bare upload page with `<input type="file" accept="image/*" capture="environment">`, which opens the camera. The token is the credential, so no login is needed on the phone.
3. The phone POSTs one or more photos to the token. The server runs the same validation as the normal upload and attaches the pages to the token's user.
4. The desktop page polls `/pair/<token>/status` every couple of seconds and redirects to the new letter's details page when it is done.

Notes:

- The phone must be able to reach the server. `localhost` will not work: in development use `flask run --host 0.0.0.0` on the same wifi (or a tunnel).
- HTTPS is not needed for `capture` on a file input, only for the live-camera `getUserMedia` API, which this does not use.
- Tokens expire, can only upload for one user, and are locked once the desktop finishes.
- Uses the same file type and size limits as the normal upload.
- Adds one dependency for the QR code (the Python `qrcode` package, or a small JS library).

#### Share links

The owner can make one private link per letter and send it to family. Anyone with the link can read the letter, with no account. Open a letter, choose **Share link**, then **Create link**.

- **How a link works:** the link is `/s/<letter id>-<generation>-<signature>`. The signature is an HMAC made with `SECRET_KEY`, so **no link is stored anywhere**: the database only records whether a letter's link is on and which generation it is. Someone who gets a copy of the database alone cannot work out a live link.
- **Turning a link off** stops it at once. **Creating a link again** gives a new address and the old one stays dead, even if it was still on.
- **Changing `SECRET_KEY` turns off every share link** (and logs everyone out). Keep the same key unless you mean to.
- **Bad links are all alike.** A link that is unknown, turned off, replaced or mistyped shows the same page with the same wording and status, so nobody can tell whether a letter exists. A visitor who keeps trying bad links gets a 429 after 30 a minute (`BAD_LINK_LIMIT`).
- **What relatives see:** the heading, a line saying whether the words are checked, each page's scan beside its transcription, and unsure words underlined. They can't change anything. Shared pages are never indexed by search engines, send no referrer and are never cached.
- **Deploying:** the `share_links` table is made by `python scripts/init_db.py`, like the others.

#### Notes on a letter

Anyone with a share link can add a note under a name they type, with no account. The owner sees every note on the letter's details page, posts under their own username, and can remove any note. There is no editing.

- **Names are not checked.** A relative can type any name, including the owner's. Both screens say so. The name is remembered in the relative's own browser (`localStorage`) and nowhere else: the server sets no cookie for a relative.
- **Limits:** a note is 1 to 1,000 characters and a name 1 to 80, counted in characters. A letter holds 200 notes. A visitor can add 5 notes a minute (`NOTE_MINUTE_LIMIT`) and a link takes 20 an hour (`NOTE_HOUR_LIMIT`).
- **The public post skips CSRF on purpose.** A relative has no session, so there is nothing for another site to ride on. The signed link is the credential, and the post is rate-limited.
- **A bad or turned-off link at post time** shows the usual bad-link page, plus what the person typed in a copyable block so they don't lose it. That text is not stored.
- **Notes outlive the link.** Turning a link off keeps its notes. Deleting the letter deletes them.
- **Deploying:** the `notes` table is made by `python scripts/init_db.py`, like the others. Run it from the code you are deploying, since it only creates tables for models it knows about.

### v2.0: Claude drafts

- [x] "Generate draft" button for each page
- [x] Keep original spelling and line breaks
- [x] Mark unreadable words `[illegible]`, uncertain ones `[word?]` and crossed-out text `~~text~~`
- [x] Never overwrite reviewed text
- [x] Show a clear message if the call fails
- [x] Compare Haiku and Sonnet on five sample pages against manual transcriptions

**Done when:** a draft appears for review and there are error results for both models.

#### Setting up Claude drafts

1. Copy `.env.example` to `.env` and put your key in `ANTHROPIC_API_KEY`. `.env` is gitignored. Without a key the Generate draft button is hidden.
2. Optional: set `CLAUDE_DRAFT_MODEL` to change the model. The default is `claude-sonnet-5-5`.
3. Run the app and open a letter. Click **Generate draft** under a page. It only fills an empty page in a letter that is still a draft, and a note says "Draft from Claude, please check" until you edit it. The note is not remembered after a reload.

The model gets one page image and these rules: keep the original spelling and line breaks, write `[illegible]` for unreadable words, `[word?]` for uncertain ones and `~~text~~` for crossed-out text. The reply must sit inside `<transcription>` tags and only that part is kept, so any commentary from the model is dropped.

#### Haiku vs Sonnet

Five pages of my own handwritten notes, scored against my manual transcriptions (`eval/RESULTS.md`). Lower is better.

| Model | Mean character error | Mean word error |
|---|---|---|
| Haiku (`claude-haiku-5-5`) | 37.7% | 41.0% |
| Sonnet (`claude-sonnet-5-5`) | 9.2% | 7.7% |

Sonnet was better or equal on every page, so it is the default. Haiku was close on three pages but did badly on two. On one of those it transcribed clipped text from the edge of the neighbouring page that Sonnet ignored. Five pages is a small sample, and the sample pages and transcriptions are not in the repository because they are personal notes.

To rerun: put page images in `eval/pages/` and transcriptions in `eval/truth/` (same file name, `.txt`), then run `.venv/bin/python scripts/compare_models.py --models claude-haiku-5-5 claude-sonnet-5-5`.

### v2.1: Stretch

- [ ] Timeline view
- [ ] Semantic search



## Data


| Table       | Holds                                          | Added in |
| ----------- | ---------------------------------------------- | -------- |
| Users       | Username, password hash                        | v1.0     |
| Letters     | Owner, date, sender, recipient, status         | v1.0     |
| Pages       | Letter, page number, image file, transcription | v1.0     |
| Tags        | Letter and tag name (one row per tag per letter) | v1.1   |

Tags use one table with a one-to-many link: each row belongs to a single letter, and deleting a letter deletes its tags. This is simpler than separate tag and letter-tag tables. It has no tag types (person, place, topic), and renaming a tag means updating every row that uses it. Tag matching is case-sensitive.




## Rules

- Users see and change only their own letters and images.
- Uploads are limited by file type and size.
- Letter dates can be partial or unknown.
- Passwords are stored only as hashes.
- The API key stays in a server environment variable, never in JavaScript or GitHub.


## Deploying to Vercel

The app runs on Vercel as one Python function (`vercel.json` sets a 120 s limit for slow drafts), plus one small TypeScript function, `api/blob-token.ts`, that hands the browser a short-lived upload token. Sessions are signed cookies, so no server keeps state. Data lives in Neon Postgres, scans in a private Vercel Blob store.

### Environment variables

Set these for every environment you deploy (`npx vercel@latest env add NAME production`, or `preview`). Never reuse a `SECRET_KEY` between environments.

| Variable | Value |
|---|---|
| `DATABASE_URL` | Neon connection string for that environment, pooled (`-pooler` in the host). It must start with `postgresql://`. |
| `SECRET_KEY` | A long random string that signs the login cookie and the share links. Changing it logs everyone out and turns off every share link. |
| `BAD_LINK_LIMIT` | Optional. How many bad share-link requests one visitor may make a minute before getting a 429. Default 30. |
| `NOTE_MINUTE_LIMIT` | Optional. Notes one visitor may add a minute to a shared letter. Default 5. |
| `NOTE_HOUR_LIMIT` | Optional. Notes a shared letter's link may take an hour, from everyone. Default 20. |
| `ANTHROPIC_API_KEY` | Your Claude API key. |
| `STORAGE_BACKEND` | `blob`. Leave it unset locally to keep scans on disk. |
| `BLOB_READ_WRITE_TOKEN` | The token for the Blob store. Connecting the store to the project in the Vercel dashboard is not enough: copy the token, for example from a Preview variable, and add it for each environment. |

### Steps

1. `npx vercel@latest login`, then `npx vercel@latest link` once.
2. Set the variables above.
3. Create or update the tables, against that environment's database: `DATABASE_URL=<that database> python scripts/init_db.py`.
4. `npx vercel@latest deploy` makes a preview (the project's very first deploy goes to production). Check `/healthz`. `npx vercel@latest deploy --prod` publishes to production.
5. Optional, once: put the five sample pages from `eval/pages` into a demo account, with no transcriptions:
   `DATABASE_URL=<that database> STORAGE_BACKEND=blob BLOB_READ_WRITE_TOKEN=<token> IMPORT_PASSWORD=<password> python scripts/import_eval_pages.py --username demo`
   Add `--dry-run` first to see the plan. It is safe to run twice.

Set secrets in your own terminal, not in files you commit. Read them into the shell with `read -rs NAME` so they stay out of your history.

### Local development

Use a Neon dev branch or a local Postgres for `DATABASE_URL`, and a separate database whose name contains `test` for `TEST_DATABASE_URL`. Scans go to `uploads/` on disk. `python app.py` or `flask run` as usual.

### Free-tier limits

- Vercel Hobby: functions run at most 300 s (this app asks for 120 s). Uploads go straight from the browser to Blob, so the 4.5 MB request limit does not apply to scans.
- Neon Free: 1 GB per project. Writes fail past that instead of charging.
- Vercel Blob Hobby: 1 GB stored, 10 GB transfer, 10,000 simple and 2,000 advanced operations a month. Going over blocks access instead of charging.

### Known limits

- There is no CSRF protection on the forms. Fine for a demo, worth adding before real users rely on it.
- The page layout loads Bootstrap from the jsDelivr CDN. A browser or network that blocks it shows the pages unstyled.
- The Claude call has a 50 s timeout and one retry, so the worst case (100 s) fits the 120 s limit.
