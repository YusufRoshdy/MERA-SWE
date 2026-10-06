# Bibliography metadata and provenance notes

Research cutoff and retrieval date: 2026-10-03. **73 bibliography entries cover 76 source records: 58 distinct arXiv papers, three classical non-arXiv papers and 12 other primary web resources.**

At the last save, 58/58 arXiv metadata pages had verified author/title/date metadata. Three classical papers have author and publication fields checked against archived PDFs.

## What the library means

- [references.bib](references.bib) is a UTF-8 BibTeX library. [Machine-readable metadata](sources/bibliography_metadata.json) preserves each contributing source record and the evidence used for bibliographic fields.
- ArXiv versions are merged by base paper identifier. The BibTeX note lists source record IDs and every explicitly referenced version. Unversioned source URLs do not establish which version was read; metadata retrieval is not additional paper reading.
- ArXiv entries use `@misc`, with first-submission year from primary HTML `citation_date`. `citation_online_date` is recorded separately as the revision date. This does not assert a peer-reviewed venue, acceptance date or journal publication year.
- Authors come only from primary arXiv metadata or the three archived classical-paper PDFs. Author spelling and order follow the primary source, with the documented PDF correction below; no author list was reconstructed from memory. Current arXiv title metadata can differ from an older source-record title; both are retained in the JSON.
- The three classical papers use verified journal/conference metadata. GenProg uses its 2012 journal issue year; its PDF separately states online publication on 30 September 2011. Prophet retains the verified conference acronym `POPL '16`; a longer proceedings title was not inferred.
- Twelve non-paper pages/repositories/reports are included as `@misc` for completeness. Their existing source-record titles and primary URLs are retained; author and publication-year fields are omitted because this bibliography pass did not verify them. The `urldate` field is retrieval date, never publication date.
- Citation records do not imply that all papers were read in full. Consult the original reading logs for reading depth, protocols and limitations.

## Deduplicated source families

| ArXiv family | Source record IDs | Explicit versions retained |
|---|---|---|
| 2407.01489 | arch-agentless, V01 | v2 |
| 2602.23866 | V12, TE10 | v2 |
| 2502.18449 | V16, TE02 | v1, v2 |

## Date distinctions requiring care

- `arxiv1811_04211`: input publication year(s) 2017; verified first arXiv deposit 2018-11-10. These identify different events; the BibTeX arXiv entry uses deposit year.
- `arxiv2410_20285`: input publication year(s) 2025; verified first arXiv deposit 2024-10-26. These identify different events; the BibTeX arXiv entry uses deposit year.
- `arxiv2508_06365`: input publication year(s) 2026; verified first arXiv deposit 2025-08-08. These identify different events; the BibTeX arXiv entry uses deposit year.

The SWE-agent record `arxiv2405_15793` has first-submission date **2024-05-06** according to primary arXiv metadata/history. The numeric arXiv identifier must not be used to guess a later day in May.

## Missing metadata and fetch limitations

No missing author/title/date metadata for the 61 paper entries. No failed final arXiv fetches. Initial retry errors, if any, remain in the JSON fetch-attempt records.

Unverified author/publication dates are deliberately omitted for these non-paper resources:

- `source_challenge_rules_2026`: SWE MERA Challenge official competition description.
- `source_challenge_leaderboard_2026`: SWE MERA Challenge official leaderboard.
- `source_challenge_starter_2026`: SWE-MERA-CHALLENGE pinned starter README and public task metadata.
- `source_icse_2027_cfp`: ICSE 2027 Research Track Call for Papers.
- `source_arch_mini_swe_agent`: mini-SWE-agent repository and architecture documentation.
- `source_arch_aider`: Aider repository-map and supported-language documentation.
- `source_V17`: SWE-Bench Pro V2 official benchmark and protocol update.
- `source_TE13`: SWE-bench Multilingual.
- `source_TE15`: Why SWE-bench Verified no longer measures frontier coding capabilities.
- `source_TE16`: Separating signal from noise in coding evaluations.
- `source_TE20`: DeepSWE: Training a Fully Open-sourced, State-of-the-Art Coding Agent by Scaling RL.
- `source_TE24`: Open Coding Agents: Fast, accessible coding agents that adapt to any repo.

## Title differences

2 input record titles differ textually from the fetched primary title. Differences can reflect abbreviations, typography, descriptive source labels or revisions; this pass does not assume a substantive title change. The exact pair is in `title_metadata_differences` in the metadata JSON.

## Validation

Every input record maps to exactly one bibliography entry. Canonical arXiv keys and source record identities are checked for uniqueness. The final validation also checks the emitted entry count, braces and correspondence to the metadata JSON; a TeX engine or BibTeX/biber compilation was not run.

## PDF-author correction

For TrajSpec (`arxiv2607_07882`), arXiv citation metadata splits “Tse-Hsun” and “Chen” into two authors. The [downloaded paper](papers/collected/trajspec_2026.pdf), page 1, identifies a single author, **Tse-Hsun (Peter) Chen**. The BibTeX entry uses `Chen, Tse-Hsun (Peter)`, and the JSON preserves both raw metadata and the correction evidence. Other author fields were screened for similar single-token fragments; none were found by that check.
