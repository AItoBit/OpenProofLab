# OpenProofLab · local preview

Independent implementation inspired by https://reaslab.io and https://atlas.reaslab.io/proposals.html. No upstream data or services included.

## Start with Python 3.12
Run from the repository root in a fresh virtual environment.

```bash
python -m pip install -r requirements.txt
python test_lab.py
export LAB_USERS=$(python -c 'import json,secrets; print(json.dumps({secrets.token_urlsafe(32):[n,r] for n,r in [("Ada","author"),("Ben","reviewer"),("Cam","reviewer"),("Dan","admin")]}))')
echo "$LAB_USERS" # local test only, keep these tokens private
python -m uvicorn app:app --host 127.0.0.1
```

Open http://127.0.0.1:8000 and use the token to the left of each name in separate browser profiles. Keep one anonymous window open for the public view. Use unique names and keys. Keep a single server worker. Data persists in atlas.sqlite.

1. Ada submits the sample or selects examples.json for immediate batch submission. For general statements supply a lean string in each object. Blank proofs support true natural number additions and products only.
2. Ben and Cam inspect the statement, source, subject and proof before approving with notes. Rejection closes a proposal. Resubmit corrections as new entries.
3. Dan publishes an accepted entry. Anyone can read released entries. Signed-in users can comment. Refresh to see changes.
4. See /docs for API calls. Send Authorization with Bearer followed by your token. GET /atlas returns published JSON for guests. POST /batch accepts up to 500 entries atomically.

## Proof checks and limitations
Publication records editorial approval only. The server never executes submitted Lean. Inspect trusted exported JSON before running python check.py export.json in a disposable isolated environment with elan installed. This checks compilation only. Review for axioms, placeholders and semantic correspondence separately. Core Lean only by default.

Prototype for local trials. No live coediting, project invitations, model agents, PDF extraction or general textbook translation yet. Before internet deployment add managed authentication, rate limiting, moderation and isolated verification. Never commit tokens or private submissions.
