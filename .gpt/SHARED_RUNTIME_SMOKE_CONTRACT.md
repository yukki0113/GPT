# Shared runtime router synthetic smoke contract

Purpose: Phase 3-A3 unattended Issue Router / repository_dispatch / Actions / artifact transport verification. This is Actions-native solely because the run and artifact chain are the test. No RaceNote, JRDB, BOATRACE, PWA, Drive, paid data, production job, publication, dependency promotion, or secret is involved. No checkout or repository writes are needed by the target.

## Request

- Owner: yukki0113 only.
- Title: [SHARED_RUNTIME_SMOKE] REQUEST_ID (exactly one space).
- REQUEST_ID: unique 1–80 characters matching ^[A-Za-z0-9._-]{1,80}$.
- Body: raw JSON (no Markdown fences), exactly these three keys; schema_version is integer 1.

    {"schema_version":1,"request_id":"REQUEST_ID","mode":"synthetic_only"}

Replace REQUEST_ID with the same new value in both places. Do not add input paths, versions, URLs or arbitrary commands. No upstream data is required. Preflight against latest main, issue router registry and target workflow; create exactly one Issue after validation. No manual dispatch, schedule, push or pull_request trigger is provided: this test specifically exercises the Router.

## Result

- The existing Router resolves the prefix and posts ISSUE_ROUTER_RESULT (status=dispatched, dispatch_status=accepted).
- The target validates the router payload and current Issue identity, then checks the strict request body.
- The target runs a pinned isolated Python 3.13 runtime with DuckDB 2.0.1 / PyArrow 25.0.1 / NumPy 2.2.4, writes a local synthetic Parquet and reads it with DuckDB (values 11, 23, 37; count 3; sum 71).
- Artifact: shared-runtime-smoke-RUN_ID, exactly synthetic.parquet and receipt.json, retained 7 days. Receipt identifies the Issue, request, router run, target run, source commit, versions, count, sum, file SHA-256 and byte size.
- Target posts SHARED_RUNTIME_SMOKE_RESULT, including artifact ID and run URL on success, and closes the request completed only after upload and result comment succeed.
- An identity mismatch stops without writing to an Issue. A verified request with invalid body reports failure and closes not_planned; runtime/artifact failures report failure and leave the Issue for investigation. No automatic retries. Do not rerun the same run/request; inspect evidence and close obsolete failed Issues according to repository policy.

## Acceptance

An independent dot task creates the Issue without a human approval action, verifies owner, correlates the router and target runs using request ID/Issue number, waits for completion, obtains the RESULT and downloads the artifact via an authorized tool, then independently verifies its SHA-256, byte size and Parquet values/count/sum against the receipt. Verify final Issue closure and report approval-card activity. Successful upload alone is not artifact download verification.

Failure or unavailable access is reported as such; do not bypass approval, substitute an unrelated artifact, rerun, or start a production workflow.
