---
name: Atomic state transition for starting expensive async jobs
description: Why check-then-act on a status column duplicates background jobs under concurrency
---

# Start expensive jobs with an atomic UPDATE, not check-then-act

Reading a status column ("is it already processing?") and then writing it in a
separate statement lets two near-simultaneous requests both observe
"not processing", both flip it, and both enqueue the same costly background job
(duplicate work + last-writer-wins races on the result).

**Rule:** make the start a single conditional UPDATE and act on `rowcount`:
`UPDATE ... SET status='processing' WHERE id=? AND status != 'processing'` →
only schedule the background task when `rowcount > 0`.

**Why:** SQLite (and most DBs) serialize the write, so exactly one request wins
the transition. Flagged in code review on this repo's video-generation start.

**How to apply:** any "kick off async job once" endpoint — gate the
BackgroundTask behind the atomic transition's boolean result. Allow a fresh
start from terminal states (e.g. `completed`/`failed`) so retries still work.
