# Development Plan — Pallet Flipping Listing Automation App (eBay)

## Objectives
- Prove the **core workflow** works reliably: **photos → background removal → eBay price research → draft listing payload → user edits → post to eBay**.
- Build a V1 web app (mobile-friendly) around the proven core.
- **Authentication is part of V1 stability (not deferred):** Google login via Emergent Auth must work reliably because it gates all protected routes and eBay linkage.
- Ensure the app is **deployable and healthy in Emergent Kubernetes**:
  - Must pass platform health checks (`GET /health`) within the deployment window
  - Avoid slow boots / OOM by keeping backend dependencies lean and avoiding local ML inference
- Establish baseline observability + automated tests so regressions (like backend compile failures, missing health endpoints, or slow startup) are caught immediately.

---

## Phase 1 — Core Workflow POC (Isolation)
Focus: validate external integrations + data flow end-to-end using minimal Python scripts.

### Status
- **Auth hotfix complete:** backend compile/start crash that caused 520s is fixed and validated.
- **Background removal deployment fix complete:** replaced local ML background removal (`rembg`) with **OpenAI `gpt-image-1`** (cloud-based) to avoid non-deployable ML dependencies.
- **Deployment hotfix complete (Health + startup):**
  - Added root **`GET /health`** endpoint required by Emergent deployment health checks
  - Lazy-loaded the OpenAI client to reduce import-time overhead
- **Deployment hotfix complete (Dependency bloat):**
  - Stripped backend `requirements.txt` from **~122 packages → ~34 packages** by removing **unused `emergentintegrations`** and massive transitive deps (e.g., `litellm`, `boto3`, `google-genai`, `grpcio`, `stripe`, etc.) plus dev tools (`black`, `mypy`, `pytest`, etc.)
  - Backend startup now **~2 seconds locally**, expected to pass K8s health checks reliably
- POC workflow scripts may exist, but remaining Phase 1 success criteria (esp. **real eBay listing creation**) should be re-validated after stable production deployment.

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
   - Background removal approach tradeoffs (OpenAI image generation/edit vs remove.bg/PhotoRoom/Clipdrop)
2. **Config + secrets**
   - Add/confirm env vars for eBay client id/secret, redirect URI, scopes, sandbox/prod toggle
   - Add/confirm env vars for OpenAI key + model(s)
3. **POC Script A: Background removal**
   - Input: local jpg/png
   - Output: background-removed image(s) + timing metrics
   - Verify: quality acceptable; latency within target
   - **No local ML**: ensure it uses OpenAI `gpt-image-1` (or alternative cloud API)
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
- Re-run scripts in `/app/backend/poc/` with real credentials where applicable.
- Confirm pricing + image processing quality on multiple product types.
- Confirm publish flow against eBay **sandbox/production decision**.

### Success criteria (Phase 1)
- Background removal returns usable images for 3 sample photos.
- eBay pricing script returns a numeric recommendation + confidence/range.
- Listing creation script successfully creates a listing in sandbox (or production) with at least 1 photo.

---

## Phase 2 — V1 App Development (Core UX + Google Auth)
Build the web app around the proven core; keep data storage temporary where possible.

### Status
- **Google Auth backend crash fixed** (compile/startup issue causing 520s).
- Auth endpoints behave correctly for invalid sessions (return 401, no crashes).
- Cookie hardened for HTTPS: session cookie set with **`secure=True`**.
- **Deployment readiness improved substantially**:
  - Added **`GET /health`** required by Emergent health checks
  - OpenAI client **lazy-loaded**
  - Removed unused dependency trees; backend deps reduced to **~34 essential packages**
  - Backend startup now **~2s locally**, expected to pass deployment checks
- Ready for production deployment testing.

### User stories (V1)
1. As a user, I can sign in with Google and reach the dashboard.
2. As a user, I can take/upload 2–6 photos on mobile and see previews instantly.
3. As a user, I can choose condition and add notes, then click **Analyze** and see progress.
4. As a user, I can compare original vs background-removed photos and choose which to use.
5. As a user, I can review/edit title, description, condition, and price before posting.
6. As a user, I can connect my eBay account and post the listing in one click.

### Implementation steps
1. **Authentication (Google via Emergent Auth) — stabilize + harden**
   - Confirm end-to-end: Landing → Emergent Auth → `/auth/callback#session_id=...` → `POST /api/auth/session` → cookie set → `/dashboard`.
   - Cookie settings:
     - Production: `secure=True`, `SameSite=Lax` (current)
     - Validate cross-site behavior if future flows require `SameSite=None; Secure`.
   - Add a **startup/CI compile check** for backend to prevent syntax-error deploys:
     - e.g., `python -m py_compile server.py` in a test step.
   - Add a **startup/CI smoke check**:
     - ensure `GET /health` returns 200 quickly.

2. **Backend (FastAPI)**
   - Current endpoints (as implemented):
     - `GET /health` (deployment health)
     - `POST /api/auth/session`, `GET /api/auth/me`, `POST /api/auth/logout`
     - `POST /api/listing/upload` (validate 2–6)
     - `POST /api/listing/analyze` (**background removal via OpenAI `gpt-image-1`**, plus OpenAI + eBay Browse search comps)
     - `GET /api/listing/image/{job_id}/{image_type}/{index}`
     - `GET/PUT /api/listing/draft/{job_id}`
     - `GET /api/ebay/auth/start`, `GET /api/ebay/callback`, `GET /api/ebay/status`
     - `POST /api/listing/publish/{job_id}` (**currently mock response**)
   - Deployment resilience:
     - Keep OpenAI client **lazy-loaded** so import-time overhead is minimal.
     - Keep `requirements.txt` minimal; avoid unused libs and dev-only tools in production.
   - Fix known technical debt:
     - Replace bare `except:` used for JSON parsing fallback with `except Exception` and log parse failures.
     - Remove/consume unused `access_token` variable in publish (or implement real publish).
   - Temporary storage strategy: local disk `/app/backend/temp_jobs/{job_id}` with cleanup job.

3. **Frontend (React, mobile-first)**
   - Screens:
     - Landing (Google sign-in)
     - AuthCallback (session exchange)
     - Dashboard
     - Create listing (upload → details → analyze → review/edit)
     - Settings (eBay connect status)
   - Error handling:
     - Auth errors: redirect to landing without loops.
     - Analyze errors: show actionable message + retry.

4. **eBay token handling (MVP)**
   - Store tokens server-side (Mongo) keyed by user.
   - Implement refresh token flow (currently TODO in `get_ebay_user_token`).

5. **Publish to eBay (move from mock → real)**
   - Replace mock `POST /api/listing/publish/{job_id}` with real Sell API flow:
     - inventory item creation, offer creation, publish
     - image hosting/upload strategy
   - Ensure environment toggle for sandbox vs production.

6. **Cleanup + observability**
   - Background cleanup for temp folders older than N hours.
   - Structured logs for analyze/publish steps.
   - Keep `GET /health` as a lightweight endpoint (no DB dependency) so health checks don’t flap.
   - Add optional readiness endpoint (e.g., `/ready`) if you want to validate Mongo connectivity separately.

### Next actions (Phase 2)
- Deploy to production and confirm Emergent health checks pass (`GET /health`).
- Manual user test: perform real Google login and confirm you land on `/dashboard`.
- Run one full listing flow after login: upload → analyze → review → (mock) publish.
- Decide eBay sandbox vs production for real publish implementation.
- Run end-to-end testing again after publish becomes real.

### Success criteria (Phase 2)
- Deployment succeeds; backend passes `GET /health` within the health check window.
- User can sign in with Google reliably (no 520s, no loops).
- User can complete the full flow in web UI: upload → analyze → review/edit → publish (mock acceptable temporarily).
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
- Add deployment guards:
  - backend import/compile checks
  - smoke test `GET /health`
  - optional readiness test for DB
  - dependency audit to prevent unused heavy deps re-entering requirements

### Success criteria (Phase 3)
- Drafts/history reliable; analysis faster and more stable.
- No regressions in posting flow.

---

## Phase 4 — Authentication (Apple/Facebook) + Accounts

### Status
- Google sign-in is implemented via Emergent Auth and must remain stable.

### User stories (Auth)
1. As a user, I can sign in with Google. ✅ (implemented; confirmed in preview)
2. As a user, I can sign in with Apple.
3. As a user, I can sign in with Facebook.
4. As a user, my eBay connection is tied to my account.
5. As a user, I can log out and my data stays private.

### Implementation steps
- Keep Google auth as baseline.
- Add OAuth login (Apple/Facebook) only after publish is real and core flow is stable.
- Migrate/confirm token storage to per-user records.
- Add account settings (disconnect eBay, revoke sessions).
- Final end-to-end testing.

### Success criteria (Phase 4)
- Social login works; eBay linkage persists; core flow unchanged.

---

## Future (Phase 5+) — Facebook Marketplace
- Add FB Marketplace posting once API/automation approach is finalized (policy constraints likely).
