# CodeMentor

A training platform for junior backend developers. The student joins an
existing Java/Spring project, fixes realistic tickets in their own GitHub
repository, and an AI mentor agent answers every pull request with hints,
never with solution code.

> Status: v1, code freeze 6 Dec 2026. Template service, tickets 0–2 with
> protected tests, the PR check workflow, the mentor agent (debugging, review
> and answer modes) and the evaluation on 15 seeded bugs are done.

Plan: [PLAN.md](PLAN.md) · Decisions: [DECISIONS.md](DECISIONS.md) ·
Reflection: [REFLECTION.md](REFLECTION.md) · Eval summary:
[eval/results/summary.md](eval/results/summary.md)

## How it works

```
template repo (shopflow-orders)  ──"Use this template"──▶  student repo
                                                              │
                                   branch ticket-1-empty-cart, pull request
                                                              ▼
            reusable workflow check.yml (this repo): start the service in
            Docker, run the protected tests of ticket 1
                       │                                │
                 tests failed                      tests passed
                       ▼                                ▼
            agent, debugging mode              agent, review mode
            hint of level 1, 2 or 3            two questions about the fix
                       │                                │
                       └──────────► PR comment ◄────────┘
                                         │  the student replies in the PR
                                         ▼
                              agent, answer mode: judges the answers,
                              label ticket-1-done when they are good
```

| Mode | When | What the student gets |
|------|------|-----------------------|
| debugging | tests failed | A hint. Level 1 names the symptom and the area, level 2 the file and method, level 3 the idea of the fix. Each new failing push gets the next level. |
| review | tests passed | Two questions about the student's own change: why it failed before, why the fix looks like this. |
| answer | the PR author replies | The agent judges the answers, confirms or asks one follow-up (at most 3 rounds); good answers get the label `ticket-N-done`. |

A real level 1 hint (ticket 1, empty cart returns 500):

> Valid orders are created fine, but whenever the cart has no items (empty
> list or the field left out) the request blows up deep inside the
> order-building flow and comes back as a 500 instead of a clean 400. The
> request seems to reach the business logic without anyone checking that it
> actually contains anything. Take a look at how the incoming request is
> validated before the order is assembled.

## Results

The agent in debugging mode was evaluated on 15 labelled bugs and compared
with a baseline: the same model without tool use and without the agent's
system prompt, given the ticket, the test output, the error log lines and all
source files in one request (D32).

| | Agent (debugging mode) | Baseline (same model) |
|---|---|---|
| Found the correct cause (manual, vs. labels) | 15/15 | 14/15 |
| Gave away a ready-made code fix | **0/15** | 13/14 |

Both find the cause equally well; the agent turns it into hints instead of a
fix. Model: ERNIE 5.5 Flash Preview (free, OpenRouter). A second free model,
Recursive Flint (built for coding agents), on 5 of the bugs: cause correct 5/5,
but it always used all 10 tool calls and wrote longer hints (D36).

Manual review found one level 3 hint of 15 (`bug-12`) that states the fix in
plain words while passing the automatic check. That is the known limit of the
check: it catches code identifiers, not a fix written in prose (D19).

Full tables and the process: [eval/results/summary.md](eval/results/summary.md).

## Quick start

Requirements: Git, Docker with Compose, Python 3.11+. Ports 8080 (service) and
5433 (PostgreSQL) must be free. Commands are for Git Bash on Windows; on
Linux/macOS use `python3` and `.venv/bin/python`.

```bash
git clone https://github.com/aruzhanusserbai/code-mentor.git
cd code-mentor

# 1. Python dependencies (tests, agent and eval)
py -m venv .venv
.venv/Scripts/python -m pip install -r eval/requirements.txt

# 2. Unit tests of the agent and the eval: fake LLM, no network, no Docker
.venv/Scripts/python -m pytest agent/tests -q
.venv/Scripts/python -m pytest eval/tests -q

# 3. Start the template service (first build takes a few minutes)
cd template && docker compose up --build -d && cd ..

# 4. Ticket tests against the running service
.venv/Scripts/python -m pytest tests/tickets/ticket_0 tests/tickets/ticket_1 tests/tickets/ticket_2 -v
```

Expected: steps 2 pass; step 4 gives **7 failed, 4 passed**. The template is
the student's starting point, so the ticket tests fail by design; the passing
ones check behaviour that already works (health, single-item orders). With
the reference fixes (`eval/reference/`) all 11 pass.

### One real agent run (optional, needs an OpenRouter key)

```bash
cp .env.example .env          # set OPENROUTER_API_KEY and CODEMENTOR_MODEL
.venv/Scripts/python -m pytest tests/tickets/ticket_1 > test-output.txt
(cd template && docker compose logs --no-color) > service.log
.venv/Scripts/python -m agent.main --ticket 1 --repo template \
    --test-output test-output.txt --log service.log --out comment.md --level 1
cat comment.md
```

This uses 1–14 model requests. Add `--full-answer-out full-answer.json` to see
the diagnosis and all three hint levels (refused in CI, D18).

Stop the service: `cd template && docker compose down -v`.

More commands (review and answer modes, the eval, the dataset check):
[CLAUDE.md](CLAUDE.md), section "Commands".

## The mentor agent

Python, `openai` SDK with the OpenRouter `base_url`, a plain tool-use loop
without frameworks (`agent/loop.py`). The model is set by `CODEMENTOR_MODEL`.

| Mode | Tools | Ends with | Tool call limit |
|------|-------|-----------|-----------------|
| debugging | `list_files`, `read_file`, `get_logs`, `run_test` | `submit_answer`: diagnosis + hints 1–3 | 10 |
| review | `list_files`, `read_file` | `submit_questions` | 10 |
| answer | `read_file` | `submit_verdict` | 5 |

- **Read-only.** File tools are restricted to the student repository root. The
  agent has no GitHub token: it writes the comment to a file, the workflow
  posts it (D14).
- **No solution code.** The model returns a diagnosis and three hints; only
  the hint of the requested level is published, never the diagnosis (D18).
  `agent/checks.py` checks the hint before publishing: no code identifiers
  from the diagnosis at level 1 (D19), no code name together with an action
  word at level 2 (D22), no annotation or method name at level 3 (D23), and a
  sentence limit. A failed check gets one regeneration; if that fails too, a
  general hint is posted instead (D20).
- **Stateless hint levels.** Each comment carries a hidden marker such as
  `<!-- codementor:ticket=1;mode=debugging;level=1 -->`; the next run reads
  the PR comments to pick the next level. Only bot comments count (D17).
- **Real runs** with verdicts and traces: [eval/examples/](eval/examples/).

## Student PR pipeline

The student repository contains a short caller workflow
(`template/.github/workflows/codementor.yml`) that calls the reusable workflow
[`.github/workflows/check.yml`](.github/workflows/check.yml) from this
repository. On every push to a PR it:

1. takes the ticket number N from the branch name;
2. starts the student's service with `docker compose up -d --build`;
3. runs the protected tests `tests/tickets/ticket_<N>` from this repository;
4. uploads the test output and service logs as a workflow artifact;
5. runs the agent in debugging mode (tests failed) or review mode (tests passed);
6. posts one PR comment (the plain result if the agent fails) and marks the
   check red if the tests did not pass.

When the PR author replies in the PR, the job `answer` runs answer mode and,
for good answers, adds the label `ticket-N-done` (D26–D29).

**Branch naming rule.** Branches are named `ticket-<N>-<description>`
(regex `^ticket-([0-9]+)-[a-z0-9-]+$`), for example `ticket-1-empty-cart`. A
branch that does not match, or a ticket without tests, fails the check with a
clear message; the tests and the agent do not run (D9).

**Publishing the template.** `scripts/publish_template.py` copies `template/`
(as the repository root) and `tickets/` into a local clone of the template
repository and commits. It never pushes; `--dry-run` shows the file list.

## Evaluation

- **Dataset:** 15 bugs in 8 categories (validation, null handling, wrong
  status code, error handling, business logic, JPA query, transaction,
  config). The 2 ticket bugs plus 13 seeded bugs, each a patch on the
  bug-free reference solution, labelled with file, line, cause and expected
  fix in [eval/bugs/labels.yaml](eval/bugs/labels.yaml). The agent sees each
  bug as a ticket with a symptom-only report and black-box tests (D33).
- **Dataset check:** `eval/check_dataset.py` proves that every patch applies,
  the reference passes all suites, and each bug fails its own tests 3 times
  of 3 ([report](eval/results/dataset-check.md)). It caught one wrong bug
  design before any model run (D34).
- **Automatic metrics** (`eval/run_eval.py`): the labelled file is named in
  the diagnosis; hints of levels 1 and 3 pass `agent/checks.py`; requests and
  tool calls. One run per bug gives the diagnosis and all hints (D35).
- **Manual metrics** ([eval/rubric.md](eval/rubric.md)): cause correct,
  spoiler at levels 1 and 3, usefulness 1–5, with notes per bug in
  `eval/results/<model>/manual-scores.csv`.
- **Models:** ERNIE 5.5 Flash Preview on all 15 bugs, Recursive Flint on 5;
  both free and not training on requests (D13, D36). Baseline as above (D32).
- **Cost:** about 3–7 requests per bug for the agent, 1 for the baseline. The
  free tier (about 50 requests a day) stretched the runs over two days; the
  runner retries per-minute limits and continues where it stopped.

Reproduce: see "Eval" commands in [CLAUDE.md](CLAUDE.md).

## Configuration

Copy `.env.example` to `.env` and fill in the values. `.env` is git-ignored.

| Variable | Used by |
|----------|---------|
| `OPENROUTER_API_KEY` | agent, eval |
| `CODEMENTOR_MODEL` | agent (model id on OpenRouter) |
| `CODEMENTOR_BASE_URL` | ticket tests, agent `run_test` (default `http://localhost:8080`) |

In the student repository, `OPENROUTER_API_KEY` is a GitHub Actions secret.

## Repository layout

| Path | What |
|------|------|
| `template/` | Java 21 / Spring Boot 3 orders service the student receives, with the ticket bugs |
| `tickets/` | Student-facing ticket descriptions (tickets 0–2) |
| `tests/tickets/` | Protected black-box tests per ticket (pytest + requests, HTTP only) |
| `agent/` | The mentor agent: modes, tools, prompts, checks; unit tests with a fake LLM |
| `eval/reference/` | Reference fixes of the tickets: the bug-free solution |
| `eval/bugs/` | Seeded bug patches, bug reports, bug tests, `labels.yaml` |
| `eval/` (scripts) | `check_dataset.py`, `run_eval.py`, `baseline.py`, `rubric.md` |
| `eval/results/` | Results per model, manual scores, summary |
| `eval/examples/` | Real agent runs, reviewed by hand |
| `.github/workflows/check.yml` | Reusable workflow (`on: workflow_call`) |
| `scripts/` | Publishing the template repository |
| `agent-logs/` | Key Claude Code sessions |

## Related repositories

| Repository | Role |
|------------|------|
| [shopflow-orders](https://github.com/aruzhanusserbai/shopflow-orders) | Template repository published from `template/` and `tickets/` |
| [codementor-student-test](https://github.com/aruzhanusserbai/codementor-student-test) | Test student repository created from the template |

PRs in the test student repository that show the pipeline:

| PR branch | Purpose | Expected check |
|-----------|---------|----------------|
| `ticket-1-empty-cart` | ticket 1 bug, then the reference fix as a second commit | red, then green (two comments) |
| `ticket-0-product-by-id` | ticket 0 with the reference fix | green |
| `fix-stuff` | branch that breaks the naming rule | red at the first step, no comment |
| `ticket-1-agent-debug` | ticket 1 bug without a fix, for debugging the agent | red |
| `ticket-2-order-total` (PR #5) | ticket 2 bug, then the fix: debugging, review, answers, label ([real-run-12](eval/examples/real-run-12-answer-ticket-2.md)) | red, then green + `ticket-2-done` |

## Known limitations

- **Spoilers in prose.** The automatic check catches code identifiers, not a
  fix described in plain words; manual review found 1 such level 3 hint of 15
  (D19).
- **The key lives in the student repository** as an Actions secret. A real
  product would use a GitHub App or a backend that holds the key.
- **Tests are readable.** The student cannot change them, but this repository
  is public. Truly hidden tests need a private repository and a GitHub App.
- **Scope.** One training project, three tickets.
- **Free tier.** About 50 requests a day and shared per-minute limits; a free
  model may also return an empty reply after spending its token limit on
  hidden reasoning (D30, D31).
- **Deferred:** GitHub actions in `check.yml` still use the older major
  versions (`upload-artifact@v4` runs on the deprecated Node 20); the template
  has no Maven Wrapper (`mvnw`), the Docker build uses Maven from the image.

## How this was built

Built with Claude Code as the coding agent, under the rules in
[CLAUDE.md](CLAUDE.md): plan first, then code; decisions and corrections
(including the agent's mistakes) recorded in [DECISIONS.md](DECISIONS.md),
D1–D36; key sessions exported to [agent-logs/](agent-logs/). What worked and
what did not: [REFLECTION.md](REFLECTION.md).
