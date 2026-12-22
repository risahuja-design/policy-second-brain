# Policy second brain

A knowledge base for policy research that an AI agent writes and maintains, and a person directs.

Most AI document tools search raw files again for every question. Here, the agent reads each document once, writes a summary page, and updates every page the document affects. Links and contradictions are saved, so the next question starts from what is already known.

The base idea is Andrej Karpathy's "LLM wiki" pattern. This repository adds rules for policy work, where the hard part is knowing **which text is in force** and **whether a summary says what its source says**.

This is a clean version. The example pages and their source are made up. No working documents are included.

## Try it

You need Python 3.10 or newer. There is nothing to install.

```bash
python wiki_check.py              # links, sources, catalogue, check status
python wiki_check.py --unchecked  # source pages not yet compared with their originals
python wiki_tag_lint.py           # tag spelling and duplicates
```

To use it with an agent, open the folder in Claude Code (or any tool that reads a rules file), put a document in `raw/`, and ask it to ingest the file. The rules are in [`CLAUDE.md`](CLAUDE.md).

## What is here

| Path | Purpose |
|---|---|
| `CLAUDE.md` | The rulebook the agent follows |
| `raw/` | Original documents. The agent reads them and never edits them |
| `wiki/` | Pages the agent writes: sources, concepts, entities, queries |
| `templates/` | One skeleton per page type |
| `wiki_check.py` | Checks structure, not truth |
| `wiki_tag_lint.py` | Keeps tags consistent |
| `docs/what-broke.md` | What failed in real use, and what changed |

## Choices and trade-offs

| Choice | Gained | Given up |
|---|---|---|
| Linked pages, not search over raw text | Links and contradictions are saved and can be corrected | Adding a document is slower, and one mistake can spread |
| Plain text files and one rulebook, not an app | Works with any AI tool | No access controls or polished interface |
| The latest official text wins, and a proposal never counts as a change | Answers reflect the rules in force | A person must still judge what is official |

## How it was made

I set the rules, often choosing between options the AI proposed. AI coding agents wrote the scripts under my direction, and I tested them.

## Licence

MIT. See [`LICENSE`](LICENSE).
