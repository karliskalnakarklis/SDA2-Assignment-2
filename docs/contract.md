# Plug-in contract

Group: F
Members: Bozhidar Chobanov, Karlis Kalnakarklis

Contract API version: **1**

This document has two readers. A coding agent generates the core from it,
and a plug-in author (an intern, the agency) writes a plug-in from it
without reading the core. "Must" is a rule that the core checks or that a
code review checks; §7 says which one. "The core" is all code in `core/`.
The external behaviour in [`cli.md`](cli.md) is binding; this contract adds
the inside.

## 1. Responsibilities of the core

Textwerk uses the **microkernel** style: a minimal core and independent
plug-ins. The force behind it: nobody knows which processing steps are
needed next year, one developer looks after the core, and interns and the
agency write the steps. So the core holds only what makes Textwerk itself
(read a file, apply steps in a given order, write a file) and every step
is a plug-in.

The core does exactly these five things:

1. Parses the command line and sets the exit code as in `cli.md` (§6).
2. Finds, loads and validates plug-ins and keeps them in a registry (§4).
3. Reads `IN` as bytes and decodes it, and encodes the result and writes
   `OUT` as bytes (§6).
4. Runs the chain of plug-ins named with `--plugin`, in the given order (§5).
5. Reports errors and warnings to the user on standard error (§6).

The core does **not**:

- change text itself. Every processing step is a plug-in, also a trivial one.
- configure plug-ins. There are no plug-in options and no configuration files.
- order, group or skip plug-ins. The order is exactly the `--plugin` order.
- cache anything between runs.
- write log files. Standard error is the only channel to the user.
- offer services to plug-ins (§3).

Why so short: every item on the list is code that a future change may have
to touch. An item that is not on the list cannot break when a plug-in is
added.

Rules for the core's own code:

- Python 3.10 or newer, standard library only. Started with `python -m core`
  from the repository root (`core/__main__.py`).
- No file in `core/` imports from `plugins` statically, and no file in
  `core/` contains the name of any plug-in, not even in a comment or an
  example. The core learns names only at run time (`make conformance`).
- The core opens files only in binary mode (`"rb"`, `"wb"`). Text mode would
  turn `\n` into `\r\n` on Windows and break the byte-identical copy.
- At start-up the core sets `sys.stdout` and `sys.stderr` to UTF-8 with `\n`
  line ends (`reconfigure(encoding="utf-8", newline="\n")`; for stderr also
  `errors="backslashreplace"`). Why: a description with `ß` or `→` must not
  crash `list` on a Windows console code page.
- The core opens `OUT` once, at the very end, with `open(OUT, "wb")`, and
  writes it with one `write` call. No temporary file, no rename.

## 2. What a plug-in is

A plug-in is **exactly one Python file** directly in the plug-in directory
(§4). It uses the standard library only, and it imports neither the core nor
another plug-in. At module level it defines four names:

| Name | Type | Rule | Check the core does at load time |
|---|---|---|---|
| `API_VERSION` | `int` | currently `1` (§8) | `type(v) is int and v in {1}` (`True` is rejected) |
| `NAME` | `str` | the name users type after `--plugin`; unique (§4) | `isinstance(v, str) and re.fullmatch(r"[a-z][a-z0-9-]{2,}", v)` |
| `DESCRIPTION` | `str` | one line for `list`, not empty, no tab | `isinstance(v, str) and v.strip() != "" and v.splitlines() == [v] and "\t" not in v` |
| `process` | function | `process(text: str) -> str` (§3) | `callable(v)` |

Notes for the agent: use `re.fullmatch`, not `re.match` with `$`, because
`$` also accepts a trailing `\n`. "One line" means `str.splitlines()`
finds no line break at all (this also covers `\r`, `\v`, `\x85`, `\u2028`).
A tab would break the `<name><TAB><description>` format of `list`. The core
does not inspect the signature of `process`. A wrong signature shows up as
a `TypeError` when it is called (§6).

The file name does not matter to the core, as long as it ends in `.py` and
does not start with `_` or `.` (§4). We recommend `NAME` with `-` replaced by
`_` (`shout-caps` → `shout_caps.py`), so authors can import the file in
their own tests. Other module-level names are allowed. The core ignores
them. Authors should give their own helpers and constants a leading
underscore (`_TABLE`), because future optional attributes of this contract
(§8) will have names without one.

**Why a module with a function, and not a subclass of a base class from the
core.** A plug-in then has zero dependency on the core. An intern can write
and test it from this document alone, and the agency does not need our code
(Head of Development). A plug-in also has no reason to import the core, so it
does not reach core internals through an import (Data Protection Officer,
see §7 for the limits). The cost: there is no type check by inheritance. A
missing or misspelled attribute is found only when the core loads the file.
That is why the core validates every file at load time (§4) and skips the
ones that fail, with a warning.

Each plug-in is one **strategy**: the core calls every step the same way,
`process(text)`, and does not care which one it is. This is what makes
plug-ins interchangeable and lets the user combine them freely.

## 3. Interface

### 3.1 What a plug-in offers to the core

Written as a `typing.Protocol`. This is documentation only: a plug-in does
not import it, and nothing in the core inherits from it. A module satisfies
it structurally (PEP 544 allows modules as implementations of protocols).
In the three parts of a plug-in interface from the microkernel workshop:
the metadata is `API_VERSION`, `NAME` and `DESCRIPTION`, the functional part
is `process`, and there is no life cycle part in this version (§5).

```python
from typing import Protocol

class TextwerkPlugin(Protocol):
    API_VERSION: int   # 1
    NAME: str          # [a-z][a-z0-9-]{2,}, unique
    DESCRIPTION: str   # one line, not empty, no tab

    def process(self, text: str) -> str:
        """Return the new text. Raise an exception if the text cannot be processed."""
        ...
```

### 3.2 What `process` receives

- `text` is the whole content of `IN`, decoded from UTF-8, or the result of
  the previous plug-in in the chain. It is always a `str`.
- Line endings are not changed: `text` may contain `\r\n`.
- A byte order mark at the start of `IN` arrives as `"\ufeff"`.
- `text` may be empty (`""`) and may or may not end with a line break.
- The plug-in gets the whole text in one call. There is no streaming. Why:
  Frischwerk's texts are small (newsletters, labels) and a single call is the
  simplest interface. The cost: the text is held in memory, once per step.

### 3.3 What `process` returns

- The complete new text as a `str`. If there is nothing to change, return
  `text` unchanged.
- The returned text must be encodable as UTF-8. A `str` with lone surrogates
  (`"\ud800"`) is not. The core counts it as a failure of that plug-in (§6).
- To signal "I cannot process this text", the plug-in raises an exception
  with a message a user understands, for example
  `raise ValueError("line 3 is longer than 40 characters")`. It does not
  return an error text, and it does not return partial text.

### 3.4 What the core offers to a plug-in

Nothing but the call. Core → plug-in: the text. Plug-in → core: the new
text, or an exception. There is no context object, no configuration, no file
name, no core service, and a plug-in cannot ask the core for anything.

Communication is a **direct, synchronous function call**. It is simple and
easy to trace, and the coupling is only one function signature. We rejected
a context object: it gives the plug-in more than the text (against the Data
Protection Officer's rule) and needs careful state handling. We also
rejected events (publish/subscribe): the chain is linear, so events would only
make a failure harder to trace back to a plug-in (IT Operations).

The call is **synchronous**: the core waits for each plug-in. Every step
needs the result of the step before it, so there is nothing to do in
parallel, and asynchronous calls would not make a run faster. They would
only make the order of errors harder to follow.

### 3.5 Example plug-in

A complete plug-in, file `shout_caps.py` (an example only, not part of v1):

```python
"""Example plug-in for Textwerk, contract API version 1."""

API_VERSION = 1
NAME = "shout-caps"
DESCRIPTION = "Writes the whole text in capital letters."


def process(text: str) -> str:
    return text.upper()
```

Test it without the core. Keep the test file **outside** the plug-in
directory, or the core will try to load it as a plug-in:

```python
import unittest
import shout_caps

class ShoutCapsTest(unittest.TestCase):
    def test_metadata(self):
        self.assertEqual(shout_caps.API_VERSION, 1)
        self.assertRegex(shout_caps.NAME, r"\A[a-z][a-z0-9-]{2,}\Z")
    def test_process(self):
        self.assertEqual(shout_caps.process("Grüezi\r\n"), "GRÜEZI\r\n")
        self.assertEqual(shout_caps.process(""), "")
```

Then try it with the tool: set `TEXTWERK_PLUGINS` to the folder that holds
`shout_caps.py` and run `python -m core list`.

### 3.6 Checklist for plug-in authors

- [ ] One `.py` file. The name does not start with `_` or `.`.
- [ ] `API_VERSION = 1`, an `int`.
- [ ] `NAME` matches `[a-z][a-z0-9-]{2,}` and no other plug-in uses it
      (check with `python -m core list`).
- [ ] `DESCRIPTION` is one line, not empty, without a tab.
- [ ] `process(text: str) -> str` returns the whole new text as a `str`.
- [ ] Works for `""`, for text with `\r\n` and for text without a final line
      break.
- [ ] Same text in, same text out. No state between calls (§5).
- [ ] Raises an exception with a clear message if it cannot process the
      text. Never calls `sys.exit()`.
- [ ] Imports only the standard library. Never imports `core` or another
      plug-in.
- [ ] No files, network, processes, environment variables or `print` (§7).
- [ ] Little work at import time: the module is imported on every start of
      the tool, also for `list`.
- [ ] Own helpers and constants start with `_`.
- [ ] Tests live outside the plug-in directory.

## 4. Discovery and registration

The core keeps a **registry**: a `dict` from `NAME` to the loaded plug-in
module. The force: the core must not know any plug-in by name
(`make conformance`), but it has to turn the names after `--plugin` into code
at run time. The registry is the only place where names and code meet.
The registry is a plain value that the loader returns and the core passes
on. It is **not** a module-level global or a singleton: shared global state
would hide the dependency and make the loader hard to test with other
plug-in directories (the fixtures).

The core follows these steps on every invocation, for `list` and for `run`:

**D1. Plug-in directory.** If the environment variable `TEXTWERK_PLUGINS` is
set and not empty, the directory is its value (a relative path is relative to
the current working directory). Otherwise it is `plugins/` in the repository
root. The repository root is the parent of the directory that holds the
`core` package, found from the core's own file location
(`Path(__file__).resolve()`), not from the current working directory. An empty `TEXTWERK_PLUGINS` counts as not set, so that
`""` does not turn the current directory into the plug-in directory.

**D2. No directory.** If the path does not exist or is not a directory, there
are no plug-ins. This is not an error and there is no warning. If the
directory exists but cannot be listed (`OSError`), the core prints warning W3
(§6) and continues with no plug-ins.

**D3. Candidates.** A candidate is an entry directly in the directory (no
recursion) that is a regular file (`Path.is_file()`), whose name ends in
`.py` (case-sensitive) and does not start with `_` or `.`. Everything else
is ignored silently: `README.md`, `__init__.py`, `__pycache__/`,
subdirectories, `.hidden.py`. Candidates are sorted by file name
(`sorted()` on the name string).

**D4. Isolated loading.** Each candidate is loaded on its own with
`importlib.util.spec_from_file_location(module_name, path)`,
`importlib.util.module_from_spec(spec)` and `spec.loader.exec_module(module)`.
`module_name` is `_textwerk_plugin_<i>`, where `<i>` is the candidate's
position in the sorted list, starting at 0. The module is put into
`sys.modules` under that name before `exec_module` (some standard library
features, such as `dataclasses`, look a module up there) and removed again if
the file is skipped in D4, D5 or D6. The core never adds the plug-in directory to
`sys.path`, so `import other_plugin` fails inside a plug-in
(plug-in independence). While `exec_module` runs, `sys.stdout` is redirected
to `sys.stderr` (`contextlib.redirect_stdout`). If `exec_module` raises an
`Exception` or `SystemExit`, the file is skipped with warning W1.
`KeyboardInterrupt` is not caught here (§6, E7).

**D5. Validation.** The core checks the loaded module in this order and stops
at the first failure: `API_VERSION`, `NAME`, `DESCRIPTION`, `process`, each
with the check in the table in §2. A missing attribute fails its check. A
failure means: the file is skipped, with exactly one warning W1 that names
the file and the reason. `API_VERSION` comes first because a plug-in for
another contract version may have a different shape, and the warning should
then say "wrong version", not "missing attribute".

**D6. Duplicate names.** After all candidates are loaded and validated, the
core looks for `NAME`s that two or more valid files share. All files with
such a name are skipped, with one warning W2 per name that names all of
those files. No "first one wins": which file wins would depend on file
names, and the user would silently get a different step than expected.

**D7. Registry.** The remaining plug-ins go into the registry, `NAME` →
module. Warnings are printed in this order: W3, then W1 in candidate order,
then W2 sorted by `NAME`.

**D8. `list`.** Prints one line per registry entry, sorted by `NAME`
(`sorted()` on the string), as `f"{NAME}\t{DESCRIPTION}\n"` on standard
output. `DESCRIPTION` is printed exactly as the plug-in defines it. With an
empty registry, nothing is printed. Exit code 0, also when files were
skipped.

**Trade-off:** every invocation imports every plug-in file once, even
`run` without `--plugin` or with only one plug-in. Start-up time grows with
the number of plug-ins, and a run imports plug-ins it does not use. We
accept that because it is simple. It is also needed: the core has to know
all valid names to check `--plugin` (§6, R4) and to find duplicates (D6).
`make bench` measures the cost (`list, no plug-ins` against
`list, N plug-ins`).

## 5. Life cycle

| Phase | When | What the core does | Plug-in code that runs |
|---|---|---|---|
| Discovery | every invocation | D1–D3 | none |
| Loading | every invocation, once per file per process | D4–D7: import, validate, register | module-level code, once |
| Execution | `run` only, after all checks (§6, R1–R4) | calls `process(text)` once per occurrence in the `--plugin` chain, in order | `process`, once per occurrence |
| Shutdown | when the process ends | nothing to release; the registry is dropped with the process | none |

The chain is **pipes and filters**: each plug-in is a filter, and the output
of step *i* is the input of step *i + 1*. The first step gets the text of
`IN`, and the last step's output goes to `OUT`. The force: the steps are
independent of each other and the user chooses their order at run time. The
consequence: a plug-in sees only what the step before it returned, never the
original file, and the whole text is in memory between steps. The same
plug-in may appear several times. `--plugin a --plugin a` calls
`a.process` twice on the same module object.

**No initialise or shutdown hooks in this version.** Plug-ins are pure
functions and hold no resources (no files, no connections, §7), so there is
nothing to set up or release. Every hook would be code in the core and one
more rule for every author. A plug-in that needs to prepare something
expensive once, for example a plug-in that loads a dictionary file, would
need a hook. It would also need a core service that reads the file for
it, because §7 forbids file access. That would be a contract change (§8).

**State.** A plug-in must not rely on state between calls: the same `text`
must give the same result, whether it is the first or the third call in a
chain. Module-level state is not forbidden technically, but the contract
gives no guarantee about it: a module may be imported again in a new
process at any time, and the number and order of calls depend on the user's
`--plugin` list.

## 6. Errors

Every message on standard error starts with `textwerk: `. Plug-in names and
file names are written in single quotes. **No traceback ever reaches the
user**: the core catches everything listed below and prints one line.

### 6.1 Order of checks

`run` (each step runs only if the previous one succeeded):

- **R1. Arguments.** Parsed with `argparse`, `prog="textwerk"`,
  `allow_abbrev=False`. A missing or unknown command, a missing `--input` or
  `--output`, an unknown option, a missing option value or an extra argument
  → E1, exit 2. `-h`/`--help` is left as `argparse` makes it (prints the
  help, exit 0); `cli.md` does not mention it, and it changes no file.
- **R2. Read `IN`.** `open(IN, "rb").read()`, then `data.decode("utf-8")`
  (strict, not `utf-8-sig`). Cannot read → E2, exit 2. Not valid UTF-8 → E3,
  exit 2. Why exit 2: `cli.md` defines `IN` as UTF-8, so a file that is not
  UTF-8 is an input that cannot be read as specified. Guessing another
  encoding would silently change the bytes.
- **R3. Load plug-ins.** D1–D7. Warnings are printed, but they are not fatal.
- **R4. Check names.** Every `--plugin` name must be in the registry. This is
  checked for the whole list **before any plug-in runs**. The first unknown
  name in command-line order → E4, exit 3. A name whose file was skipped in
  D4–D6 is unknown too. The W1/W2 warning printed before it tells the user
  why.
- **R5. Run the chain** in memory (§5). A plug-in failure (§6.3) → E5, exit
  4. No later plug-in runs.
- **R6. Encode** the final text with `text.encode("utf-8")`.
- **R7. Write `OUT`** only now (§1). Cannot write → E6, exit 2. The core does
  not create missing parent directories.

`list`: **L1.** arguments (R1), **L2.** load plug-ins (D1–D7), **L3.** print
(D8), exit 0.

So without `--plugin`, `OUT` is a byte-identical copy of `IN`: strict UTF-8
decoding followed by encoding gives back exactly the same bytes for any valid
UTF-8 file, a byte order mark included. Line endings are never translated,
because the core never opens a file in text mode.

### 6.2 Exit codes and messages

`{in}` and `{out}` are the paths as given on the command line, `{file}` is
the plug-in's file name without the directory, `{name}` is a plug-in
`NAME`. `{reason}` is always one line: the core replaces line breaks with
spaces (`" ".join(r.splitlines())`) and cuts it after 200 characters,
adding `...` if it cut.

| Id | Situation | Exit | Standard error |
|---|---|---|---|
| E1 | wrong usage | 2 | `argparse`'s own usage line and `textwerk: error: {argparse message}` |
| E2 | `IN` missing or not readable (`OSError`) | 2 | `textwerk: cannot read input '{in}': {reason}` (`reason` = `e.strerror`, or `str(e)` if that is `None`) |
| E3 | `IN` not valid UTF-8 | 2 | `textwerk: input '{in}' is not valid UTF-8 (byte {e.start})` |
| E4 | `--plugin` name not in the registry | 3 | `textwerk: unknown plug-in '{name}'` |
| E5 | plug-in fails while processing (§6.3) | 4 | `textwerk: plug-in '{name}' failed (step {i} of {n}): {reason}` |
| E6 | `OUT` cannot be written (`OSError`); not in `cli.md`, our addition | 2 | `textwerk: cannot write output '{out}': {reason}` |
| E7 | `KeyboardInterrupt` (Ctrl+C), anywhere; not in `cli.md`, our addition (130 is the shell convention for Ctrl+C) | 130 | `textwerk: interrupted` |
| W1 | plug-in file skipped (D4, D5) | – | `textwerk: warning: skipped plug-in file '{file}': {reason}` |
| W2 | duplicate `NAME` (D6) | – | `textwerk: warning: skipped plug-in files '{file1}', '{file2}': same NAME '{name}'` (all files, sorted) |
| W3 | plug-in directory cannot be listed (D2) | – | `textwerk: warning: cannot read plug-in directory '{dir}': {reason}` |

Exit 0 means success. In E1 to E7 `OUT` is neither created nor changed,
with one exception in §6.5.

`{reason}` for **W1**, by cause:

| Cause | `{reason}` |
|---|---|
| import raised an exception | `import failed: {type}: {message}` (`{type}` alone if the message is empty) |
| import called `sys.exit()` | `import failed: called sys.exit({code!r})` |
| `API_VERSION` missing or not an `int` | `API_VERSION is missing or not an int` |
| `API_VERSION` not supported | `API_VERSION {v} is not supported (supported: 1)` (the supported versions, sorted, comma-separated) |
| `NAME` missing or not a `str` | `NAME is missing or not a str` |
| `NAME` does not match | `NAME {v!r} does not match [a-z][a-z0-9-]{2,}` |
| `DESCRIPTION` fails its check | `DESCRIPTION is missing, empty, not a str, not one line or contains a tab` |
| `process` missing or not callable | `process is missing or not callable` |

### 6.3 When a plug-in fails while processing

The core calls `process(text)` inside `contextlib.redirect_stdout(sys.stderr)`
and inside `try`. One step has failed when any of these happens:

| What happens | `{reason}` in E5 |
|---|---|
| `process` raises an `Exception` (including `TypeError` for a wrong signature) | `{type}: {message}` (`{type}` alone if the message is empty) |
| `process` calls `sys.exit()` (`SystemExit` is caught for plug-in code) | `called sys.exit({code!r})` |
| `process` returns something that is not a `str` (`not isinstance(result, str)`) | `process() returned {type(result).__name__}, not str` |
| `process` returns a `str` that cannot be encoded as UTF-8 (checked with `result.encode("utf-8")` right after the call) | `process() returned text that cannot be encoded as UTF-8` |

`{i}` is the 1-based position of the step in the `--plugin` list and `{n}`
its length, so the user sees which occurrence failed when a plug-in appears
twice. The core stops the chain, prints E5 and exits with 4. `OUT` is not
touched. The encode check runs after every step, and not only once at R6,
so that the message names the plug-in that produced the bad text and not a
later one that only passed it on.

`KeyboardInterrupt` is not a plug-in error: it ends the tool with E7 and
exit 130, whatever runs at the time.

### 6.4 When a plug-in cannot be loaded

A file that fails D4 or D5, or loses in D6, never stops the tool. The core
prints W1 or W2 and continues with the other plug-ins. `list` exits with 0.
`run` exits with 0 as long as it does not need the skipped plug-in. If it
does, R4 ends it with exit 3.

This is "isolate and continue" for loading. A plug-in that fails *while
processing* is different: the core does not skip it and go on with the
next step, it stops the run (§6.3). Why: every step works on the result of
the step before, so a chain with a missing step would write a wrong text to
`OUT` without anyone noticing. `cli.md` requires exit 4 for this case too.

### 6.5 Limits we accept

- **Partial `OUT` on a write error.** R7 is the only step that touches
  `OUT`. If the disk fills up during the single `write`, `OUT` may be left
  incomplete or empty, and an existing `OUT` is already truncated. A
  temporary file and a rename would avoid that. We keep the simple version,
  because in our use (small files, a local disk) a failed write is rare and
  E6 tells the user.
- **No timeout.** A plug-in that never returns (at import or in `process`)
  hangs the tool. The user stops it with Ctrl+C (E7, exit 130). A timeout
  would need a thread or a separate process per call (§7).
- **Output that bypasses `sys.stdout`** (`os.write(1, ...)`, a child process)
  is not redirected. §7 forbids it.

## 7. What a plug-in may and may not do

| A plug-in may | A plug-in must not |
|---|---|
| compute with the `text` it gets | read or write files |
| use the Python standard library | use the network |
| define its own helpers (with a leading `_`) | start processes |
| raise an exception to signal a failure | read environment variables |
| | print (to stdout or stderr) |
| | import the core or another plug-in |
| | change global interpreter state (`sys.path`, `sys.modules`, builtins, the working directory, signal handlers, other modules) |
| | call `sys.exit()` |

A plug-in receives the text and nothing else: no file names, no paths, no
environment, no core objects (§3.4).

**How this is enforced, honestly.** Core and plug-ins run in one Python
process. In one process, the rules in the right column are a
**convention plus code review**, not a technical barrier. What the core
really enforces:

| Rule | Enforced by the core? |
|---|---|
| plug-ins don't import each other by a plain `import` | yes: isolated loading, the plug-in directory is never on `sys.path` (D4) |
| metadata is valid | yes: type checks at load time (D5) |
| result is a `str` and valid UTF-8 | yes: checked after every call (§6.3) |
| a failure does not crash the tool | yes: catches `Exception` and `SystemExit` (D4, §6.3) |
| `list` output stays clean | yes: `sys.stdout` is redirected to stderr during import and `process` |
| no files, network, processes, environment | **no**: any plug-in can `import os` or `socket` |
| no access to core internals or other plug-ins | **no**: every loaded module is in `sys.modules`; and with `python -m core` the repository root is on `sys.path`, so `import core` or `import plugins.x` works |
| no change to global state | **no** |

So the honest answer to the Data Protection Officer is this: the core
*gives* a plug-in only the text, but it cannot *prevent* a plug-in from
taking more. That is checked by review of every plug-in before it goes into
`plugins/`. To really enforce the rules, each plug-in would have to run in
its own process with an operating-system sandbox (no file system, no
network, an empty environment), with the text sent through a pipe. A
separate process alone is not enough, because a child process can still
open files. The cost: one interpreter start per plug-in call (the
`list, no plug-ins` row of `make bench` shows the size of one start), the
text copied in and out of each step, and a core with process management,
timeouts and platform-specific sandbox code. That is many times the size of
the core we specify here. The tool would also stop being one simple
architecture quantum. For a tool that runs our own reviewed plug-ins on
local text files, we do not think this is worth it. If plug-ins from
untrusted sources were ever allowed, it would be.

## 8. Versioning

**V1.** `API_VERSION` is the major version of this contract. This document
is version 1.

**V2.** The core has a fixed set of supported versions, now `{1}`. The plug-in
declares its version, and the core decides. There is no negotiation. A
plug-in with a version that is not in the set is skipped with W1, and the
warning names the plug-in's version and the supported versions (§6.2).

**V3. Additive change** (keeps `API_VERSION`): a new **optional** module
attribute, with a defined default behaviour when it is missing. Existing
plug-ins keep working unchanged, because they lack the attribute and get the
default. The core ignores module attributes it does not know. So a plug-in
that already uses a newer optional attribute still loads in an older core,
but the older core silently ignores that attribute. Version 1 has no minor
version, so a plug-in cannot say "I need the newer core". We accept that
while all plug-ins live in one repository with the core; with plug-ins
from outside it would need a minor version.
New attributes will not start with `_`, so they cannot clash with plug-in
helpers (§2).

**V4. Breaking change** (bumps `API_VERSION`): changing the signature or the
meaning of `process`, changing the meaning of `NAME` or `DESCRIPTION`, or
making anything required. The core keeps supporting the old version for at
least one tagged version of the tool after the change (the set grows, for
example to `{1, 2}`), or the change table says why not.

**V5.** Every change to this contract after `contract-v1` goes into the
table at the end, with the date, the cause, and whether existing plug-ins had
to change.

## Decisions taken by the agent

Filled in by the coding agent during generation: every decision this
contract left open, one line each, with the reason.

## Changes after `contract-v1`

| Date | Change | Caused by | Existing plug-ins changed? |
|------|--------|-----------|----------------------------|
