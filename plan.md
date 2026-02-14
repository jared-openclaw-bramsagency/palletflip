# Development Plan — Pallet Flipping Listing Automation App (eBay)

## Objectives
- Prove the **core workflow** works reliably: **photos → background removal → eBay price research → draft listing payload → user edits → post to eBay**.
- Build a V1 web app (mobile-friendly) around the proven core.
- Defer multi-provider user auth (Google/Apple/Facebook) until after core flow is stable (auth complicates testing).

---

## Phase 1 — Core Workflow POC (Isolation)
Focus: validate external integrations + data flow end-to-end using minimal Python scripts.

### User stories (POC)
1. As a user, I can upload 2–6 photos and see they are accepted/validated.
2. As a user, I can run background removal and receive a processed image quickly.
3. As a user, I can query eBay for sold/comps pricing and get a recommended price range.
4. As a user, I can generate a draft title/description from photos + my notes.
5. As a user, I can post a simple listing to eBay sandbox (or production if required) and see it created.

### Implementation steps
1. **Websearch playbooks** (best practices + latest endpoints)
   - eBay OAuth + Sell APIs flow (scopes, refresh tokens)
   - eBay Browse/Market insight endpoints for pricing comps
   - Best background removal API choice (Remove.bg / PhotoRoom / Clipdrop) and latency/quality tradeoffs
2. **Config + secrets**
   - Add env vars for eBay client id/secret, redirect URI, scopes, sandbox/prod toggle
   - Add env vars for background removal provider key
   - Add env vars for OpenAI key + model
3. **POC Script A: Background removal**
   - Input: local jpg/png
   - Output: new png + timing metrics
   - Verify: quality acceptable; average latency within target
4. **POC Script B: eBay pricing research**
   - Obtain token (OAuth) and call research endpoint(s)
   - Compute: suggested list price (median sold, with low/high band)
   - Verify: stable response parsing + handling empty/noisy results
5. **POC Script C: Listing creation (minimal)**
   - Create a draft listing payload (title, condition, price, shipping placeholders)
   - Upload image(s) to eBay (or supported image hosting path)
   - Publish listing (sandbox first)
   - Verify: listing appears and is editable
6. **POC Script D: OpenAI assistance (optional but useful)**
   - From user notes + optional vision on 1 image: propose title + bullet features
   - Verify: deterministic JSON output schema

### Next actions (Phase 1)
- Implement scripts in `/app/backend/poc/` and run them with real credentials.
- Do not proceed to app build until A+B+C succeed reliably.

### Success criteria (Phase 1)
- Background removal returns usable images for 3 sample photos.
- eBay pricing script returns a numeric recommendation + confidence/range.
- Listing creation script successfully creates a listing in sandbox (or production) with at least 1 photo.

---

## Phase 2 — V1 App Development (Core UX, No Social Login Yet)
Build the web app around the proven core; keep data storage temporary.

### User stories (V1)
1. As a user, I can take/upload 2–6 photos on mobile and see previews instantly.
2. As a user, I can choose condition and add notes, then click **Analyze** and see progress.
3. As a user, I can compare original vs background-removed photos and choose which to use.
4. As a user, I can review/edit title, description, condition, and price before posting.
5. As a user, I can connect my eBay account and post the listing in one click.

### Implementation steps
1. **Backend (FastAPI)**
   - Endpoints:
     - `POST /api/images/upload` (temp store, validate 2–6)
     - `POST /api/analyze` (runs: bg remove + eBay comps + OpenAI copy)
     - `POST /api/ebay/oauth/start` + `GET /api/ebay/oauth/callback`
     - `POST /api/listing/publish`
   - Temporary storage strategy: local disk `/tmp/uploads/{job_id}` with cleanup job.
   - Job model: `job_id`, image paths, processed paths, analysis result, timestamps.
2. **Frontend (React, mobile-first)**
   - Screens:
     - Upload step (2–6 images)
     - Details step (condition + notes)
     - Analyze/Results step (price rec + toggles for each image)
     - Review/Edit step (editable form)
     - Post confirmation (listing URL)
   - Handle states: loading, partial failures (bg removal fails for 1 image), retry.
3. **eBay token handling (MVP)**
   - Store tokens server-side (Mongo) keyed by user/session (temporary for V1).
   - Support refresh tokens.
4. **Cleanup + observability**
   - Background cleanup for temp folders older than N hours.
   - Structured logs for analyze/publish steps.

### Next actions (Phase 2)
- Implement backend + frontend in minimal passes.
- Wire V1 UI to real endpoints.
- One round of end-to-end testing with the testing agent.

### Success criteria (Phase 2)
- User can complete the full flow in web UI: upload → analyze → review/edit → post to eBay.
- UI works on mobile viewport and handles errors without dead ends.

---

## Phase 3 — Add Features + Hardening

### User stories (Hardening)
1. As a user, I can save drafts and return later.
2. As a user, I can see my recent listings and duplicate a prior listing.
3. As a user, I can set default shipping/returns profiles.
4. As a user, I can choose pricing strategy (quick-sell vs max-profit).
5. As a user, I can run bulk mode for multiple items.

### Implementation steps
- Persist drafts + listing history in Mongo.
- Improve pricing model (outlier removal, category-specific heuristics).
- Add async job queue (Celery/RQ) if analyze becomes slow.
- Add image compression + EXIF rotation fixes.
- Add comprehensive tests and rerun end-to-end testing.

### Success criteria (Phase 3)
- Drafts/history reliable; analysis faster and more stable.
- No regressions in posting flow.

---

## Phase 4 — Authentication (Google/Apple/Facebook) + Accounts

### User stories (Auth)
1. As a user, I can sign in with Google.
2. As a user, I can sign in with Apple.
3. As a user, I can sign in with Facebook.
4. As a user, my eBay connection is tied to my account.
5. As a user, I can log out and my data stays private.

### Implementation steps
- Add OAuth login (Google/Apple/Facebook) and user model.
- Migrate token storage to per-user records.
- Add account settings (disconnect eBay).
- Final end-to-end testing.

### Success criteria (Phase 4)
- Social login works; eBay linkage persists; core flow unchanged.

---

## Future (Phase 5+) — Facebook Marketplace
- Add FB Marketplace posting once API/automation approach is finalized (policy constraints likely).