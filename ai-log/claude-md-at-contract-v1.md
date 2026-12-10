<!-- Snapshot of our local CLAUDE.md (gitignored) as it was given to the agent for the contract session C2 (ai-log/other.md), plus the rename ascii-fold -> umlaut-fold from session C3. -->

# CLAUDE.md

Local notes for Claude Code in this repo (group F, SDA2 Assignment 2, BFH).
Read this together with `AGENTS.md`. Where the two disagree, `AGENTS.md` wins.
This file is gitignored and is not part of the submission, but we mention it in
`ai-log/` as input we gave the agent.

## Who we are and who does what

- Group F: Bozhidar (Bobi) Chobanov and Karlis Kalnakarklis.
- **Bobi: specification and build.** `docs/contract.md`, the coding-agent
  sessions for v1 (core, three plug-ins, fixtures) and for ER1–ER3, the
  contract change table, `ai-log/v1.md`, `ai-log/v2.md`.
- **Karlis: criteria and verification.** `docs/criteria.md`, the measurement
  scripts in `bench/`, the independent code review against the contract
  (`ai-log/findings.md`), the results in `bench/results/`.
- Report: Bobi leads §3, §5, §8. Karlis leads §2, §4, §7. Together: §1, §6.
- Every one of us must be able to explain every line. Write code and docs so
  they can be explained in a Q&A.

## Rules for you, the agent

- **You never commit, tag or push** unless a human asks you to in this
  session. Tags are graded evidence of our timeline.
- Only touch the files the task names. Never change `tests/`, `shared/`,
  `docs/cli.md`, `docs/extension-requests.md`, `Makefile`.
- If the contract leaves something open or contradicts `docs/cli.md`, **stop
  and ask**. If you cannot ask, decide, and write the decision under
  "Decisions taken by the agent" in `docs/contract.md`. In Assignment 1 the
  agent filled gaps silently even though `AGENTS.md` told it to ask. Don't.
- Don't shape code to make the numbers look better. In Assignment 1 the agent
  kept a code block's indentation "so that fewer lines change in
  `make impact`", which left the code in the wrong order. Write the right
  code. If the diff is big, it's big.
- Never write code that detects the test environment.
- At the end of every task, list: what you changed (files), what you decided
  yourself, and anything risky or doubtful. We copy the real problems into
  `ai-log/findings.md`.

## Order of work and tags (the order is graded)

1. `docs/contract.md` → tag `contract-v1`. `docs/criteria.md` → tag
   `criteria-v1`. **Both tags must be older than the first commit that
   touches `core/` or `plugins/`** (apart from their README files).
2. v1: core + three plug-ins + `fixtures/broken-load/` and
   `fixtures/broken-run/` (`boom`). `make test` and `make conformance` pass,
   reviewed, measured → tag `v1`.
3. ER1, ER2, ER3 **one after the other**, tag `er1`, `er2`, `er3` after each.
   Try a plug-in alone first. Any change to the core or the contract goes in
   the table at the end of `docs/contract.md` (date, change, cause, existing
   plug-ins changed?).
4. `make test-v2`, `make conformance`, `make impact`, `make bench LEVEL=v2`
   → tag `v2`. Report → tag `a2-submission`. Deadline Sun 20 Dec 2026, 23:59.

## Policy: the extension requests are already in the repo

The template was copied after the requests were published, so
`docs/extension-requests.md` and `tests/er/` are already here. The assignment
assumes we design the contract without knowing them. Our decision (same as in
Assignment 1): **we don't prepare for them.**

- While working on the contract or on v1, **do not open
  `docs/extension-requests.md` or `tests/er/`**, and don't add mechanisms that
  `docs/cli.md` does not need "just in case".
- The contract must still be built to grow (versioning, how additive changes
  work). That is good design, not preparation for specific requests.
- The report says openly that the requests were visible from the start and
  how we dealt with it.

## What the lectures say (use this vocabulary in docs and in the report)

**Microkernel workshop (23.11.)**
- Two parts: a minimal, stable core and independent plug-ins. The core does
  not know which plug-ins exist; it only gives them the infrastructure.
- Principle 1, minimal core: "what would make this system stop being itself?"
  Everything else is a candidate for a plug-in.
- Principle 2, clear contract: what plug-ins must implement, what they may
  access, how they register and communicate.
- Principle 3, plug-in independence: plug-ins don't depend on each other.
- Principle 4, the core manages the life cycle: discovery → loading →
  execution → shutdown. A failed plug-in does not crash the core ("isolate and
  continue": log it, disable it, the others keep working).
- Interface: metadata (name, version, description), life cycle (initialise,
  shutdown), functional (execute/process).
- Communication: direct method call (simple and synchronous, tighter coupling),
  events/pub-sub (loose coupling, harder to trace), passing a context object
  (flexible, needs careful state handling). Sync vs async is a decision based
  on the use case, and async does not make code faster.
- Data core → plug-in: input, context/config, core services. Plug-in → core:
  result, status/errors, requests for services.
- Trade-offs: flexibility, extensibility and independent development vs
  performance overhead, interface complexity and dependency management.
  Not worth it for small apps with stable requirements or a small team that
  builds everything itself.

**Evolutionary architecture (fitness functions)**
- Guided change, incremental change, multiple dimensions.
- A fitness function is an automated, objective check of an architectural
  characteristic: atomic (one aspect, e.g. `make conformance`) or holistic
  (several together). Our criteria should be fitness functions: scripts that
  anyone can rerun.
- Connascence and the architecture quantum: the whole tool is one quantum (one
  process, one deployment).

**Modularity, granularity, FaaS**
- Modular ≠ distributed: you can be modular inside one deployment unit
  (modular monolith).
- Disintegrators (reasons to split): scope/function, code volatility,
  scalability, fault tolerance, security, extensibility. Integrators (reasons
  to keep together): transactions, workflow/choreography, shared code, data
  relationships. A split needs at least one disintegrator.
- FaaS: one function per unit of deployment, scaled on its own. A plug-in is
  a natural candidate for that if it ever had to be deployed or scaled on its
  own (report §6).

**Patterns workshop (7.12.)**
- A pattern = context, problem, forces, solution, consequences. The forces
  and consequences carry the reasoning.
- Levels: architectural style (microkernel) > architecture pattern >
  design pattern. Our design uses: microkernel (style), registry, pipes and
  filters (the chain of plug-ins), strategy (each plug-in is one
  interchangeable step).
- Anti-pattern = a pattern applied out of context. "Patterns and AI code
  generation": the agent does not know the context, so the architect states
  the forces and checks the consequences. That's our method here.

## Technical traps found in the tests

1. **Conformance matches plug-in names as whole words, and hyphens count as
   part of a word.** Plug-in names added later can be ordinary words, so the
   core should not use common verbs/nouns as identifiers or call methods like
   `os.replace(...)`, `str.replace(...)`, `Path.replace(...)` (these match the
   word with a `.` before it). Write everything in memory, then write the output
   file once at the end; don't rename temp files.
2. **"Without `--plugin`, OUT is a byte-identical copy of IN."** On Windows,
   text-mode I/O turns `\n` into `\r\n`. Read and write **bytes**, decode and
   encode UTF-8 yourself. Never open files in text mode in the core.
3. **`list` must warn about a plug-in that cannot be loaded** and still exit 0.
   So the core really imports and validates every plug-in file at start-up.
4. **On any error the output file is neither created nor changed.** Run the
   whole chain in memory first, write only after everything succeeded.
5. **Messages are for users: no traceback on stderr, ever.** Exit 2 = usage or
   unreadable input, 3 = unknown plug-in (message has the name), 4 = a plug-in
   failed while processing (message has its name).
6. At least three of our plug-ins must run on `shared/sample.txt` alone and in
   a chain, without any extra arguments.
7. A plug-in may print to stdout, call `sys.exit()`, return something that
   isn't text, or reuse another plug-in's name. The contract must say what
   happens in each case.

## Planned v1 plug-ins (proposal, Bobi may change)

Distinctive names, clearly different steps, all without parameters:
- `swiss-spelling`: ß → ss (Swiss German spelling).
- `umlaut-fold`: ä/ö/ü/Ä/Ö/Ü → ae/oe/ue/Ae/Oe/Ue and other accents removed
  (é → e), for shelf-label printers without umlauts. Leaves ß alone (that's
  `swiss-spelling`).
- `number-lines`: puts `1 `, `2 `, … in front of every line.

## Environment (we're on Windows)

- Python 3.10+, standard library only. On Windows use `python`, not
  `python3`. Without make:
  - `python -m unittest discover -s tests/acceptance -v` (`make test`)
  - `python -m unittest discover -s tests/er -v` (the v2 part of `make test-v2`)
  - `python -m unittest discover -s tests/conformance -v` (`make conformance`)
  - `python bench/measure.py v1`, `python bench/change_impact.py`
  - With make: `make PY=python test`
- Line endings: git shows many files as "modified" that differ only by CRLF/LF.
  Don't commit line-ending-only changes.
- Start command of the tool: `python -m core` from the repo root
  (`core/__main__.py`).

## How we write docs (contract, criteria, report, ai-log)

- Plain, direct English, the way two students write: short sentences, concrete
  nouns, no marketing words, no filler ("robust", "seamless", "leverage",
  "it is worth noting"). Same tone as our Assignment 1 docs.
- Every decision gets a one-line "why", and where it matters the alternative
  we didn't pick and what it would have cost.
- Every claim in the report is backed by a number, a test run, a log excerpt or
  a link to code (`[core/loader.py](../core/loader.py)`).
- Delete the quoted template guidance when a section is filled in.
- `ai-log/`: tool, model, dates, who drove, input (commit hash), **prompts
  verbatim** this time (in A1 we only summarised them), manual changes with
  commit hashes. AI used for the contract, criteria or report goes into
  `ai-log/other.md`.

## Assignment 1 facts (for report §6, "compare with Assignment 1")

Same Frischwerk scenario. We split the PoS monolith two ways and recommended
variant B (by capability: till, purchasing, customers, reporting).
- Checkout survives outages: containers whose stop breaks checkout. Baseline
  1 of 1, A 8 of 8, B 4 of 8.
- Checkout p95 latency: baseline 6.6 ms (0 hops), A 36.7 ms (7 hops),
  B 19.8 ms (3 hops) at v1.
- Change requests: 4 services changed in both; A 200 lines, B 311 lines.
- Lesson for §6: distribution bought fault isolation per container but cost
  latency, data copies and coordination (outbox, undo receipts). Here we
  isolate faults inside one process instead, for almost nothing. The question
  is which disintegrator would ever force plug-ins out of the process.
