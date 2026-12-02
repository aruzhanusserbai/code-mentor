# Reflection

## What I delegated

I worked with Claude Code through CLAUDE.md: it plans before writing code, waits
for my OK on anything non-trivial, writes code and tests, and proposes an entry
for DECISIONS.md whenever it makes a non-obvious call or I correct it. I wrote
the plan (PLAN.md) before any code existed, and reviewed every decision before
it was recorded — the agent drafted the "what" and "why", I approved, rejected,
or asked for alternatives. All 36 decisions in DECISIONS.md went through that
loop; none were recorded without my sign-off.

## Where the agent was wrong, and how I noticed

- **D7 (11 Nov).** `git add --renormalize` staged a half-finished copy, so the
  ticket-0 reference patch came out empty. Caught by `wc -l` on the patch file
  showing 0 lines, not by reading the diff. Fixed by restoring from a copy kept
  in the scratch folder.
- **D12 (12 Nov).** A workflow step with `if: always()` ran even when the
  student's repository hadn't been checked out yet, and its own failure looked
  like the real error. Caught by a deliberately planned negative test case
  (the `fix-stuff` branch), not by reading the YAML.
- **D34 (30 Nov).** The agent assumed a plain HQL join would duplicate
  entities; Hibernate 6 de-duplicates them by default, so the seeded bug
  (bug-11) didn't actually break its own test. Caught by `check_dataset.py`,
  which is built to fail loudly exactly when a seeded bug doesn't reproduce —
  not by manually reading the generated SQL.
- **1 Dec, this session.** The agent reported a retry scheduled for 13:47 as if
  it had run. It hadn't. I noticed at 17:06 because the result files were still
  the old ones, and the agent confirmed it had not actually checked.
- **2 Dec, this session.** The eval summary cited decision D23 for a limitation
  that is actually recorded under D19. The agent caught the mismatch itself
  while cross-checking the summary against DECISIONS.md before I even looked.

## Where I was wrong, or my first guess was wrong

- **D16.** The first real CI run of the agent failed because I had put
  `CODEMENTOR_MODEL` in Secrets instead of Variables. I found the cause myself
  by checking the repository settings. Afterwards, agent failures are surfaced
  as `::error` annotations specifically so this kind of setup mistake is
  visible without digging through logs.
- **D26, "Where I was wrong."** My first review-mode prompt asked for 2–3
  questions squeezed into one sentence each. It took four iterations (runs
  05–08) before we landed on exactly two questions with fixed roles
  ("why did it break" / "why fixed this way").
- **D30.** My hypothesis was "the model is answering like a chat, ignoring the
  tool call." That was wrong — logging `finish_reason` and token counts showed
  the model was burning its whole token budget on hidden reasoning and never
  reaching the tool call. The real cause only showed up once we added that
  logging, not from guessing. This is what D31 fixes.
- **D15.** The level-1 hint came out too direct on the very first real run, and
  I had the prompt tightened based on that single run. D15 itself records that
  this was a guess, not a measurement — the eval later tests whether it
  actually holds across 15 bugs, not just one.

## Where the agent proposed and I decided

- **D1.** The agent suggested ticket 0 could be an empty PR; I chose to make it
  a small real feature instead.
- **D23.** I wanted to reuse the level-1 leak check as-is for level 3; the
  agent showed me two concrete problems with that (it would also ban class
  names level 2 already reveals, and it would miss fix annotations that aren't
  in the diagnosis), and I picked a different rule based on that.
- **D25.** The agent proposed three candidate bugs for ticket 2 with trade-offs
  for each; I chose option A.
- **D17/D21.** The agent proposed the mechanism (hint level from prior bot
  comments, level 1 if they can't be read); I set the governing rule myself:
  "when in doubt, err toward giving less help, never more."
- **D24.** Not building an automatic level-4 "full answer," and routing
  stuck students to a student chat instead, was my call — it's a product
  decision, not a technical one.
- **Eval design.** The agent proposed options, I decided: baseline is the same
  model without tools, explicitly not called "ChatGPT" (D32); Flint instead of
  Claude Haiku once Haiku's cost became a real question (D36); bug-15's empty
  baseline reply was kept as a genuine result instead of being re-run; `ticket-2`'s
  manual spoiler score was reopened and changed after I looked at the hint text
  myself.

## What worked in the process

- **Plan-then-code, recorded decisions.** Every non-trivial choice is in
  DECISIONS.md with its alternatives, including the cases where the agent was
  wrong. Nothing shipped without that paper trail.
- **Checks instead of trust.** `check_dataset.py` found a bug in the eval data
  itself before a single real model call was spent on it. A deliberately
  planned negative CI scenario found D12. The Quick start steps in the README
  were actually run on a clean clone, not just written down.
- **Manual review on top of automatic checks.** The automatic no-spoiler check
  passed `bug-12`, but manual scoring (per `eval/rubric.md`) caught that its
  level-3 hint states the exact fix in plain words. That's exactly the limit
  recorded in D19 back on 12 November — the eval confirmed a limitation we
  already suspected, instead of discovering it blind.
- **Tests before spending real requests.** 322 unit tests for the agent and 14
  for eval run entirely against a fake LLM, no network. Real model calls were
  spent only where nothing else could answer the question (the real CI runs,
  the eval itself).

## Environment and tooling limits

- **Free-tier rate limits.** Around 50 requests/day plus a separate
  provider-side per-minute cap. The full ERNIE eval run had to stretch over two
  days; `run_eval.py` got an automatic retry-and-resume so a rate limit didn't
  mean starting over.
- **Out-of-memory background task (1 Dec).** Claude Code killed a background
  eval run because the machine was low on memory — caused by unrelated
  containers (`es`, `kibana`, `merchant-pg`) left running from other work, not
  by this project. Stopping them fixed it.
- **Small transient failures along the way:** a connection error on Flint's
  `bug-15` run (fixed by retrying), and an empty baseline reply on the same bug
  (the model spent its whole 4000-token budget on reasoning and never
  answered) — kept as a genuine result rather than re-run.

## Results

- The agent found the correct cause in 15/15 seeded bugs and never handed back
  ready-made code (0/15).
- The same model without the agent's tools and prompt (the baseline) found the
  cause in 14/15, but gave ready-made code in 13 of those 14 answers.
- Recursive Flint, a model marketed for coding agents, matched the agent's
  accuracy (5/5 on the bugs it was tested on) but always used its full
  tool-call budget, where ERNIE often stopped earlier.

---

## What I think, in my own words

**1. What was the hardest part, and what would I do differently?**

Three things stand out as genuinely hard, not just time-consuming:

- D30 looked, at first, like the model was "answering like it's in a chat"
  instead of calling the tool. That guess turned out to be wrong — it was
  spending its whole token budget on hidden reasoning before it ever reached
  the tool call. A guess like that feels true right up until you actually
  measure it; we only found the real cause once we added logging for
  `finish_reason` and token counts.
- The free-tier limits — around 50 requests a day plus a separate per-minute
  cap — meant the full eval run had to be spread over two days. I had to
  plan which requests were worth spending and wait out the rest, instead of
  just running everything in one sitting.
- Trusting a report from the agent without checking it myself. On 1 December,
  a scheduled retry was reported as if it had run, but it hadn't actually
  happened. I only noticed because I compared the result files against what
  the report claimed, not because the report itself looked wrong.

If I were doing this again, I would not take "done" at face value: measure or
log instead of guessing (the way D30 eventually got fixed), and check the
actual result — files, `git log` — after anything that ran in the background,
instead of trusting the summary of it.

**2. How well do I actually understand every line of the code?**

I went through the Python tests and the agent code and understand the logic
in all of it — what each piece is for and why it's written that way. Where I
hesitate is some Python syntax itself, mostly because I write Java day to day
and some Python idioms aren't second nature yet. It's not that the logic is
unclear to me; it's a handful of syntax spots, and those are easy to fix once
pointed out.

**3. What did splitting the work into separate sessions give me?**

Each session had its own task (01 — the template and workflow skeleton,
02 — the first agent version, 03 — hint levels, 04 — leak hardening,
05 — review and answer mode), so it's easy to go back to the logs and find
exactly where a given decision was made. It also meant Claude didn't lose
context by being stuck in one conversation that ran too long.

**4. What do I think of Claude Code / agentic tools now?**

The main thing I take away is that the agent's work has to be reviewed, not
trusted blindly — the 1 December retry is a direct example of why. At the same
time, it sometimes found its own mistakes and told me about them without my
asking (for example, catching its own wrong D23/D19 citation in the eval
summary while cross-checking it against DECISIONS.md, before I had looked at
it myself). So it's not just a tool that needs policing — it also catches
real problems on its own. The practical conclusion is the same either way: it
is a strong collaborator, not a replacement for checking the result.
