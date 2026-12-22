# What broke, and what changed

Notes from running this system on a private collection of about 400 source documents.

## 1. Number checks passed pages that were wrong

The first quality check compared the figures on each page with the figures in its source. Pages passed. Some still contained quotations and recommendations the source never made. The errors were in the words.

**Change:** a page checked only for figures is now marked `numbers`, which does not count as checked.

## 2. Agents needed testing too

Separate agents re-read 58 summaries against the originals. False claims were planted in their copies first, to see whether they would notice.

- On the pages they finished, they caught every planted claim: 13 of 13.
- They found at least one substantive error in 23 of the 58 pages.

The 58 were not a random sample, so this is not an error rate for the whole collection. About 330 source pages still have no recorded check.

**Change:** every source page can carry a check status, and `wiki_check.py --unchecked` lists what is left, most-linked first.

## 3. "May be reopened" became "open"

Meeting minutes said an application window "may be reopened". The system recorded it as open, and the claim spread to several pages.

**Change:** the rule "a proposal is not a change", plus a search for every page that repeats a corrected claim.

## 4. Loading everything stopped working

An early chatbot put every page into the model's context at once. That suited a few dozen pages, not more than a thousand.

**Change:** a small hub links to subject indexes, and the agent opens only the pages it needs.
