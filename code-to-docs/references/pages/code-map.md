# Code map - `docs/code-map.md`

**Reader:** a developer looking for where something lives.
**Question:** What's in each folder, which files matter most, and what is each important
file's role?
**Write it:** always, first (it makes you look at every directory).
**Skeleton:** `assets/templates/code-map.md`

## Evidence

`summary.md` directories, ranked important files, trivial files, tests mapping, outlines;
plus a skim of each important file.

## Sections

1. **Folder map:** a compact tree (code block, top 2-3 levels) with one-line comments, then
   a table: folder → purpose → main files. Skip generated/vendor folders but say they exist.
2. **Key files:** the important files (top ~10-25 by scan rank, adjusted by your judgement)
   with role, main symbols (linked) and which features use them. This is the "explaining
   the important files and their roles" part; make each role specific.
3. **Other files:** everything else non-trivial, one line each, grouped by folder.
   Trivial files (empty `__init__`, re-exports, constants) can be summarized per folder
   ("4 package markers, `labels.py` holds the team list").
4. **Tests:** where tests live, how they map to code, notable gaps.
5. **Generated and vendored code:** what's generated, from what, and how to regenerate it.

## Do / don't

- Do mention every non-trivial source file somewhere on this page; `finalize_docs.py`
  reports files not mentioned anywhere in the docs.
- Do keep roles specific: "Orchestrates ticket creation: classify → apply fallback →
  persist" rather than "Service layer".
- Don't repeat full outlines; link the file and name 1-3 main symbols.
