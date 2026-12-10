# AI log: other uses of AI

Besides generating the code (see `v1.md` and `v2.md`), we used AI for the
plug-in contract, the criteria, planning and, later, parts of the report.
Each of us logs their own sessions below. Prompts are verbatim this time
(in Assignment 1 we only summarised them).

## The extension requests were visible from the start

Our repository was created from the starter template on 7 Dec 2026, after
the extension requests had been added to it (30 Nov). So
`docs/extension-requests.md` and `tests/er/` were in our repository before
we wrote the contract. Both of us had read them.

What we did about it: we decided not to prepare the contract for them (the
same policy as in Assignment 1). `docs/contract.md` defines only what
`docs/cli.md` needs. The coding agent that wrote the contract was told not to
open `docs/extension-requests.md` or `tests/er/` (prompt of session C2), and
its draft contains no mechanism for them. We can't prove that our own
reading did not shape the contract. The report discusses this.

## Contract (`docs/contract.md`), Bobi

### Session C1: planning, `CLAUDE.md`, prompt for the contract

| Field | Value |
|---|---|
| Tool | Claude app (claude.ai), a chat in our "Software Architecture" project, with read and write access to the local repository folder through the desktop app |
| Model and version | Claude Opus 5.5 (`claude-opus-5-5`) |
| Date(s) | 2026-12-08, 2026-12-10 |
| Who drove | Bozhidar Chobanov (Bobi) |
| Input given | The repository at commit `e82bb2c` (all markdown files, tests, bench scripts, Makefile, git log); the course slides (Architectural Styles, Workshop Microkernel, Workshop Patterns, Evolutionary Architecture, Modularity and Data Decomposition, Granularity and Netflix, Functions as a Service); the assignment text from Moodle (attached as a .txt file); our Assignment 1 repository (criteria, report, findings, AI log). |
| Output | An analysis of the repository and the course material, a plan for splitting the work, `CLAUDE.md` (local and gitignored; the version given to the agent is in [`claude-md-at-contract-v1.md`](claude-md-at-contract-v1.md)), and the prompt for session C2. |

Prompts:

```text
Before writing any code or drafting anything - We are working on Assignment 2 now (completely seperate repo and assignment from 1). I need you to read the entire project, analyse it, go through CLAUDE.md, AGENTS.md and all relevant files in the repository - especially focus on all markdowns and documents.
For this assignment, make sure that you also thoroughly study the documents in the "C:\uni\Stage 3\Semester 1\Software Architecture\Presentations".
I need you to analyse the current state of the "Project" folder as well and analyse all material taught in the class.
Go over what Karlis has pushed and what still needs doing - draft a full plan of how me and him could split up the work to complete this project for a high grade.

At the end after we decide together how to do it and all details are straightened out -> draft in the end the perfect prompt that Claude Code could work off of, after we are ready. 
If you hit any walls or you need more context, always come back to me and ask me.

---
Assignment 2 information on Moodle: .txt file
```

```text
Let's try to finish as much as possible today.
You can write the CLAUDE.md for us judging on what can help us from the presentations and docs from class (study them) and gathering some helpful intel from last class. Also perhaps if you think is better draft then the perfect prompt for Claude Code to handle my part of the tasks (starting with the contract.md, Karlis is writing the criteria.md right now).
```

What came from the AI and what we decided:

- The AI found that the extension requests were already in the template and
  proposed two options: a minimal contract that does not prepare for them, or
  a contract with a context object and a result channel from the start (the
  microkernel slides list both). It recommended the minimal one. We decided
  on the minimal contract.
- The AI proposed the split "Bobi: specification and build, Karlis: criteria
  and verification", so that the person who reviews the code is not the one
  who generated it. We took it.
- The design decisions in the prompt for C2 (a plug-in is one module with
  `API_VERSION`, `NAME`, `DESCRIPTION` and `process(text) -> str`, loading
  with `importlib` without `sys.path`, the order of checks, catching
  `SystemExit`, stdout redirected, `API_VERSION` as an integer) were drafted
  by the AI from the slides and the tests. Bobi went through them and accepted
  them.
- The AI found traps in the tests that we wrote into `CLAUDE.md`: the
  conformance check matches plug-in names as whole words (so `os.replace`
  would match a plug-in called `replace`), and text-mode I/O on Windows breaks
  the byte-identical copy.

### Session C2: the contract

| Field | Value |
|---|---|
| Tool | Claude Code (desktop app, Code tab) |
| Model and version | Claude Opus 5.5 (`claude-opus-5-5`) |
| Date | 2026-12-10 |
| Who drove | Bozhidar Chobanov (Bobi) |
| Input given | commit `e82bb2c5455b695cfdc9ad47188fa18fd86a7499` (HEAD, "Personal Setup"): `CLAUDE.md`, `AGENTS.md`, `README.md`, `docs/assignment.md`, `docs/cli.md`, `docs/contract.md` (template), `fixtures/README.md`, `tests/textwerk.py`, `tests/acceptance/*.py`, `tests/conformance/test_core.py`. Not given / not opened: `docs/extension-requests.md`, `tests/er/`. |
| Output | `docs/contract.md` (whole file), plus a self-check, a list of decisions the agent took, and a critique, in the chat |

Prompt:

````text
Task: write our plug-in contract in docs/contract.md. Nothing else: no code in core/ or plugins/, no fixtures, no commits, no tags.

Read first: CLAUDE.md, AGENTS.md, README.md, docs/assignment.md, docs/cli.md, docs/contract.md (the template), fixtures/README.md, tests/textwerk.py, tests/acceptance/*.py, tests/conformance/test_core.py. Do NOT open docs/extension-requests.md or tests/er/ (see "Policy" in CLAUDE.md).

What the contract is for: (1) it is the spec a coding agent generates the core from, so every gap is a guess the agent will make; (2) it is the only document an intern or the agency gets to write a plug-in without reading the core; (3) it is graded on "precise enough to generate code from: interface, discovery, life cycle and error behaviour explicit and justified, responsibilities of the core minimal and clearly delimited". Fill every section of the template, keep its headings and the two tables at the end, delete the quoted guidance. Group: F. Members: Bozhidar Chobanov, Karlis Kalnakarklis.

Our design decisions (write them down precisely, with a one-line "why" each, and where it matters the alternative we rejected and its cost; use the vocabulary from the lectures in CLAUDE.md):

1. Responsibilities of the core: CLI parsing and exit codes (as in docs/cli.md), finding/loading/validating plug-ins, running the chain, reading IN and writing OUT, reporting errors and warnings to the user. Explicitly NOT: any text processing, plug-in configuration, plug-in ordering beyond the --plugin order, caching, logging to files. Make this list short; every item is code that future changes may touch.

2. What a plug-in is: exactly one Python file `<something>.py` directly in the plug-in directory, standard library only, no import of core and no import of other plug-ins. It defines at module level:
   - API_VERSION: int, currently 1
   - NAME: str, matching ^[a-z][a-z0-9-]{2,}$ (cli.md rule), unique
   - DESCRIPTION: str, one line, not empty after strip
   - process(text: str) -> str: a pure function: receives the whole text as str, returns the new text as str.
   Show this as a typing.Protocol in the contract (documentation only; the plug-in does not import it), plus one complete minimal example plug-in (use an invented name that is NOT one of: swiss-spelling, ascii-fold, number-lines) and a short "checklist for plug-in authors".
   Why a module with a function and not a subclass of a base class from core: a plug-in has zero dependency on the core, can be written and tested from this document alone (Head of Development: interns and agency), and can't reach core internals through an import (Data Protection Officer). Name the cost too (no type checking by inheritance, so the core has to validate at load time).

3. Discovery and registration (write it as numbered steps the core follows):
   - Directory = $TEXTWERK_PLUGINS if set, otherwise plugins/ in the repo root. Missing or empty directory = no plug-ins, not an error.
   - Candidates = regular files ending in .py directly in that directory (no recursion), sorted by file name. Files starting with "_" or "." and everything else are ignored silently (so plugins/README.md and __init__.py don't produce warnings).
   - Each candidate is loaded in isolation with importlib.util.spec_from_file_location under a private module name; the directory is NOT added to sys.path, so plug-ins can't import each other (plug-in independence).
   - Validation after loading, in this order: import succeeded; API_VERSION is an int the core supports; NAME is a str matching the pattern; DESCRIPTION is a non-empty one-line str; process is callable. Any failure = the file is skipped with one warning on stderr naming the file and the reason; the tool continues.
   - Two valid files with the same NAME: both are skipped, with a warning naming both files (no silent "first one wins").
   - Registry = dict NAME -> plug-in. `list` prints it sorted by NAME as "<NAME>\t<DESCRIPTION>".
   - Every invocation (list and run) loads every plug-in file once. Note the trade-off: start-up time grows with the number of plug-ins, and a run loads plug-ins it doesn't use (simple and needed to validate --plugin names; we measure it).

4. Life cycle: discovery → loading (import + validation, once per process) → execution (process() called once per occurrence in the --plugin chain, in order; the same plug-in may appear several times) → end of process. No initialise or shutdown hooks in this version: plug-ins are pure functions and hold no resources; justify it and say what would need a hook (e.g. a plug-in that opens a dictionary file). Plug-ins must not rely on state between calls (module-level state is not forbidden technically but the contract gives no guarantee).

5. Errors, as tables with exit code and the exact user message format (prefix "textwerk: "; plug-in names and file names in single quotes; never a traceback):
   - The order the core checks things in for `run`: arguments (exit 2) → read IN as bytes and decode UTF-8 strictly (missing, unreadable or invalid UTF-8: exit 2) → load plug-ins (load warnings are printed, not fatal) → every --plugin name must be in the registry, checked BEFORE any plug-in runs (first unknown name: exit 3, message contains the name) → run the chain in memory → encode UTF-8 and write OUT as bytes only now (cannot write OUT: exit 2).
   - A plug-in fails while processing = process() raises any Exception, OR calls sys.exit() (SystemExit is caught for plug-in code), OR returns something that is not a str. → exit 4, message contains the NAME and a short reason (exception type and message, one line), OUT neither created nor changed. KeyboardInterrupt is not a plug-in error: the core ends with exit 130 and a one-line message.
   - A plug-in that cannot be loaded never stops the tool: warning + skip (see 3). If a skipped plug-in is then named with --plugin, that is exit 3 (it is not available).
   - Output written by plug-ins to stdout during import or process() is redirected to stderr by the core, so `list` output stays clean. Plug-ins must not print, but the core does not trust that.
   - Bytes: without --plugin the output is byte-identical to the input (decode/encode round trip keeps it identical, a BOM included). The core never opens files in text mode.

6. What a plug-in may and may not do: may use pure computation and the standard library; receives the text and nothing else (no file names, no paths, no environment, no core objects). Must not read or write files, use the network, start processes, read environment variables, print, import the core or other plug-ins, or change global interpreter state. Be honest about enforcement: in one Python process this is a CONVENTION plus code review. The core enforces only: isolated loading (no sys.path), type checks on the metadata and the return value, catching exceptions/SystemExit, redirecting stdout. Say clearly what it would take to really enforce it (a separate process or sandbox per plug-in) and what that would cost. That is the honest answer to the Data Protection Officer.

7. Versioning: API_VERSION is the major version of this contract. The core supports a fixed set of versions (now {1}); a plug-in with an unsupported version is skipped with a warning naming the plug-in's version and the supported versions. Rules for future changes: an additive change (a new OPTIONAL module attribute with a default behaviour when it's missing) keeps API_VERSION, and existing plug-ins keep working unchanged; a breaking change (changing process's signature or meaning, making something required) bumps API_VERSION, and the core keeps supporting the old version for at least one release, or says why not. Every change goes in the table at the end with date, cause, and whether existing plug-ins changed.

8. Leave "Decisions taken by the agent" with a one-line note that it is filled by the coding agent during generation, and "Changes after contract-v1" with only the table header.

Constraints for the text itself:
- Follow the style section of CLAUDE.md: plain student English, short sentences, no filler. Precise beats long, but don't drop any rule above. Aim for roughly 3 to 5 printed pages.
- Every rule must be testable or checkable: write "the core prints X and exits with N", not "the core handles errors gracefully".
- Do not contradict docs/cli.md. If something above contradicts it or a test, stop and tell me instead of choosing.
- Don't mention parameters, options, reports or any feature that docs/cli.md doesn't have.
- Write the patterns into the text where they fit (microkernel style, registry, pipes and filters for the chain, strategy for a plug-in), with the force that justifies each, not as a name-drop list.

When you are done, reply with:
(a) a self-check table: every section of the template, and for each acceptance test in tests/acceptance/ and tests/conformance/, which rule of the contract makes it pass;
(b) every decision you had to take that is not in this prompt (also listed for me to review, not written into the contract);
(c) anything in the contract you think is weak, ambiguous, or that a code-generating agent could misread — be critical, this is graded;
(d) a draft entry for ai-log/other.md for this session (tool, model, date, who drove: Bobi, input: commit hash of HEAD, this prompt verbatim, and a placeholder for my manual changes). Don't write it into the file, show it to me.
````

**Decisions the agent took** (its list (b) in the session). We kept all of
them; they are written into the contract as rules. The ones that matter
most: stdout and stderr reconfigured to UTF-8 (otherwise `list` can crash on
a Windows console), `re.fullmatch` for `NAME` (`^…$` lets `"abc\n"`
through), `type(v) is int` for `API_VERSION` (rejects `True`), a returned
text that cannot be encoded as UTF-8 counts as a plug-in failure, the step
number in E5, the exact message strings E1–E7 and W1–W3, an empty
`TEXTWERK_PLUGINS` counts as not set, and a partial `OUT` after a failed
write is accepted and documented (§6.5) instead of a temporary file and a
rename.

**The agent's own critique** (its list (c)), and what we did with it: the
length (about 4,500 words) we kept, because the exact rules are what a
code-generating agent needs; invalid UTF-8, exit 2 for `OUT` and exit 130
we justified in the text (session C3); the partial `OUT` and the fact that
`import plugins.x` still works with `python -m core` we kept as documented
limits (§6.5, §7); the points about what a code-generating agent may misread
went into the prompt for v1, not into the contract.

### Session C3: review of the contract before `contract-v1`

| Field | Value |
|---|---|
| Tool | Claude app (claude.ai), same chat as C1 |
| Model and version | Claude Opus 5.5 (`claude-opus-5-5`) |
| Date | 2026-12-10 |
| Who drove | Bozhidar Chobanov (Bobi) |
| Input given | The agent's report from C2 (attached as a .txt file) and `docs/contract.md` as C2 left it (read from disk) |
| Output | 11 small edits in `docs/contract.md` (below), the rename of a planned plug-in in `CLAUDE.md`, this log entry, and the prompt for v1 |

Prompts:

```text
Claude Code's report
```

(with the agent's report from C2 attached as a .txt file)

```text
I agree with Claude Code's draft I read through it and I also agree with your parts. Run a check one more time, if you used actually things which were taught in the presentations or from the classes. After that, please do that part for me, and then just give me the steps that I need to take to add, commit and push to github myself, this part of the project.

Do everything we need to do (or give a prompt for Claude Code), all the way until I have to do the add, commit and push to github -> those you leave to me, but still give me the exact commands and steps.
```

(with a quoted line of the previous answer attached: "Before committing,
paste Claude Code's draft (d) into ai-log/other.md and fill in the two TODOs
like this:")

**Manual changes** to `docs/contract.md` after C2, all made in C3 by the AI
and accepted by Bobi, all in the commit tagged `contract-v1`:

1. §2, §3.2: two invisible characters (a byte order mark and `U+2028`) written
   as escapes (`"\ufeff"`, `\u2028`).
2. R1: `-h`/`--help` named as intended `argparse` behaviour.
3. R2: one sentence why invalid UTF-8 gives exit 2.
4. E6, E7: marked as "not in `cli.md`, our addition".
5. V3: says honestly that an older core silently ignores a newer optional
   attribute, and that version 1 has no minor version.
6. §3.1: the interface named in the three parts from the microkernel workshop
   (metadata, life cycle, functional).
7. §3.4: synchronous vs. asynchronous made explicit, with the reason.
8. §4: the registry is a plain value passed on, not a global or a singleton
   (Patterns workshop: a singleton hides dependencies and is hard to test).
9. §5: the last life-cycle phase is called "Shutdown", as in the microkernel
   workshop.
10. §6.4: why "isolate and continue" applies to loading but a failure while
    processing stops the run.
11. In `CLAUDE.md` (not submitted), the planned plug-in `ascii-fold` was
    renamed to `umlaut-fold`, because it does not fold everything to ASCII.

## Criteria (`docs/criteria.md`), Karlis

_Karlis logs his sessions here._
