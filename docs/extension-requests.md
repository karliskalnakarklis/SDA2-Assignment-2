# Extension requests (binding, version 2)

Three requests from the communications team. Implement them **one after the
other, in this order**, and tag the commit after each one (`er1`, `er2`,
`er3`), so that `make impact` can report the changes per request.

For every request, try first to solve it with a new plug-in alone. If the
core or the contract has to change, record the change in the table at the
end of `docs/contract.md`. Everything in [`cli.md`](cli.md) stays valid; the
version 1 tests must still pass.

The tests for the requests are in `tests/er/`. Run them with `make test-v2`.

## ER1: clean up whitespace

> "Texts from the agency arrive full of double spaces and empty lines."

A new plug-in with the name `squeeze`:

1. In every line, each run of spaces and tabs becomes one space, and spaces
   at the beginning and at the end of the line are removed.
2. Two or more empty lines in a row become one empty line.
3. Empty lines at the beginning and at the end of the text are removed.
4. The result ends with exactly one line break (`\n`), unless it is empty.

Example: `"  Frische   Äpfel \n\n\n\taus dem  Seeland\n\n"` becomes
`"Frische Äpfel\n\naus dem Seeland\n"`.

## ER2: search and replace, with parameters

> "We renamed the loyalty card. I want to replace a word in all texts, and
> I do not want a new plug-in for every word."

A new plug-in with the name `replace`. It takes parameters from the command
line. The command `run` gets a new option, which may be given several times:

```
--set <plugin>.<key>=<value>
```

For `replace`:

| Parameter | Required | Meaning |
|---|---|---|
| `find` | yes, not empty | the text to search for, case-sensitive |
| `with` | no, default: empty | the replacement |

Every occurrence of `find` is replaced. The value is everything after the
first `=` and may contain spaces, dots and further `=` signs.

```bash
textwerk run --input in.txt --output out.txt --plugin replace \
    --set replace.find=Frischwerk-Karte --set "replace.with=Frischwerk Plus"
```

Parameter errors end with exit code `5`, a message on standard error that
contains the name of the plug-in and of the parameter, and no output file:

- a required parameter is missing or empty,
- `--set` names a parameter the plug-in does not have,
- `--set` names a plug-in that is not applied in this run with `--plugin`,
- `--set` does not have the form `<plugin>.<key>=<value>`.

Plug-ins without parameters work as before.

## ER3: text statistics, as a report

> "For the newsletter I need the number of words, but the text itself must
> stay as it is."

A new plug-in with the name `stats`. It does not change the text. It
produces a result:

| Key | Value |
|---|---|
| `characters` | number of characters of the text, line breaks included |
| `words` | number of words: sequences of characters separated by whitespace |
| `lines` | number of lines (a last line without a line break counts) |

The command `run` gets a new option:

```
--report <file>
```

The tool writes the results of all plug-ins of this run to that file as a
JSON object (UTF-8), with the plug-in name as key:

```json
{"stats": {"characters": 34, "words": 6, "lines": 3}}
```

- A plug-in counts the text as it arrives at its position in the chain:
  `--plugin squeeze --plugin stats` counts the cleaned text.
- Plug-ins that produce no result do not appear. If no plug-in produced a
  result, the file contains `{}`.
- Without `--report`, results are discarded; the run succeeds.
- If the run fails (exit code other than `0`), the report file is neither
  created nor changed.
