# Rules for this knowledge base

Read this file before every session.

## Layout

- `raw/` holds original documents. **Read only.** Never edit, rename or delete them.
- `wiki/sources/` has one summary page per document.
- `wiki/concepts/` explains ideas, schemes and terms. `wiki/entities/` covers people and organisations.
- `wiki/queries/` keeps answers worth reusing.
- `wiki/indexes/` lists every page. `wiki/index.md` links to the indexes. `wiki/log.md` records what changed, newest first.

## Every page

Start with frontmatter: `title`, `type`, `tags`, `sources`, `created`, `updated`. Source pages also need `checked` and `checked_on`.

- `sources` lists page names from `wiki/sources/`, and every name must exist. A source page lists itself first.
- Link with `[[folder/page]]`. Say why the two pages are connected. A bare link is not a connection.

## Check status

| Value | Meaning |
|---|---|
| `full` | Whole original read; every claim, figure and quotation compared |
| `claims` | Every claim compared with its passage; the original not read whole |
| `partial` | Some claims compared; the page says which |
| `numbers` | Figures only. This does not catch invented wording |
| `no` | Not checked |

Set a status only for work actually done, by opening the original. A summary of a summary does not count.

## A source page says what its document says

- Do not replace its figure with a better one from elsewhere. Give the document's figure, then note the current one.
- Use quotation marks only around words that are in the document.
- Label your own reasoning as *inference*.

## When sources disagree

1. For the same rule, rate, date or figure, the newer notified or primary text governs.
2. **A proposal is not a change.** Drafts, minutes and speeches that say something "may" happen do not replace a rule in force. Record them as proposed.
3. Correct the sentence itself. Keep the old claim struck through, so the history survives.
4. If it cannot be settled, show both values and say what would settle it.
5. Search for every page that repeats the old claim, and correct those too.

## Adding a document

1. Read all of it.
2. Discuss the main points with the user.
3. Write the source page from the template, then compare it with the original and set `checked`.
4. Update the pages it affects. Look in at least two other subjects for a connection.
5. Add new pages to an index, and add a log entry.
6. Run `python wiki_check.py`.

## Answering a question

1. Start at `wiki/index.md`, then open the relevant pages in full. A search hit may be the outdated half of a page.
2. For a decisive claim, look at `checked`. If it is not `full` or `claims`, open the original.
3. Say "not found here", not "does not exist".
4. Before writing anything substantial, list each claim, its source, its date and the strongest evidence against it.
