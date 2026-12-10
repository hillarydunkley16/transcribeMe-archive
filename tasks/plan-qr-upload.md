# Plan: Phone upload via QR code

Spec: `SPEC-qr-upload.md` (approved). Old plan.md/todo.md are the finished multi-image work and are left alone.

## Order and dependencies

1. Editable metadata on details page (independent)
2. Shared upload helper (independent; pure refactor, guarded by tests/test_upload.py)
3. Pairing core: Pairing model + pairing.py (needs nothing from 1-2)
4. Routes + phone templates (needs 2 and 3)
5. Desktop UI: button, QR panel, polling (needs 4)
6. Real-device check by the user (needs 5)

## Risks

- Refactoring upload() could change desktop behaviour -> run tests/test_upload.py unchanged after step 2.
- Token race -> single atomic UPDATE, tested by claiming twice.
- Token leaking via Referer/cache -> standalone phone template, no-referrer, no-store, tested.
- 413 handler renders the wrong page for the phone route -> test.
