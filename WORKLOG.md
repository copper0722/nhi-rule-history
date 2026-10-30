# Worklog

## 2026-10-20 — 通則 rows: the independent re-verification's notes (cards #3275, #2678)

- Notes of the independent re-verification of the merged change (37ec9e9): (4) an omission line that does not
  start with `<ordinal>、` (`五至十二、(略)`, `五~十二、(略)`, `第五、~十二、(略)`, `（五）～（十二）(略)`) is no marker, so
  it ran on as the last paragraph of the point above it and into 0.4's patch text; (2) the detector's
  word-boundary pattern was a string literal in the SQL, so with `standard_conforming_strings` off `\m` read as
  `m`, matched nothing, a second CHECK on `clause_code` went unseen and the detector answered true; (1) two mutants
  of the previous round survived every test: `fullmatch` -> `match` in the detector (a suffix beyond `NOT VALID`)
  and the leading connector read from the first character instead of after white space.
- Change (parser 1.5.2, loader 2.4.2, 通則 cut rule 1.1.0; card generator version stays 1.0.0):
  - `comparison_grammar.reads_like_an_omission_marker`, used by `split_general_principle` (`read_point_marker`, which
    the card store and the list-label guard also call, is untouched; nested-table paragraphs stay exempt). A
    paragraph that is not a marker, starts with a bare or 第-prefixed CJK ordinal and ends in an omission is
    `omission_marker_lookalike`, whatever stands between the ordinals. A paragraph that starts with an ordinal in
    brackets is one only when its first ordinal is the next top-level ordinal (latest marker + 1): it is then
    equally the omitted points that follow and the point's own sub-item omission, and the cut cannot tell. A
    bracketed range that starts anywhere else is sub-item text and stays in the point: the official row carries
    `（三）~（四）(略)` inside point 四, so the served 0.4 is byte for byte the same. The refusal holds only that row
    in the parser (`revised_` / `original_omission_marker_lookalike`; the dotted clauses project) and makes no
    card in the card generator. Of 252 lines that end in an omission in the 28 registered comparison documents, 6
    are markers, 2 are that bracketed sub-item line and none starts with a bare ordinal, so no real row is touched.
    A sentence that starts with a numeral and ends in an omission, or a real sub-item omission that starts at the
    next point's number, would be held too (fail closed).
  - A marker an invisible character hides (a zero-width space, a byte-order mark, a soft hyphen, a direction mark, a
    control character, in front of the marker or inside it) is no marker in the character stream while a reader
    sees one, so it ran on as text of the point above it, a hidden point into the previous point, a hidden omission
    marker into its patch (the note-4 defect with other characters; in one column only the point sets still agree
    and no downstream gate sees it). The notes did not list it; it was found while testing them. A paragraph that is
    no marker and reads as a marker or lookalike once its invisible control and format characters are removed
    (white space is kept) is `marker_behind_invisible_characters`; plain text with such a character stays the
    point's text. None of the 13,876 published clause lines or 2,553 paragraph texts of the 28 registered documents
    holds an invisible character.
  - `general_principle_patches_admitted` sends its word-boundary pattern as a bound parameter, which no session
    setting can change; it was the only backslash literal in the loader's SQL.
  - Versions: loader 2.4.1 was deployed on 2026-10-20 at 00:07 and the lane activated a run sealed by it at 00:15
    (run `68041b0b-4e7a-5254-82fa-d3664140ea83`), `activate` accepts only a run sealed by the current loader version
    and every patch's evidence names the loader, parser and cut rule, so the changed behaviour carries new numbers
    (a minor step for the cut rule, as the repo does for a tightened rule: text rule, list-label rule). Patch ids and
    hashes do not depend on them.
- Verification (producer's own):
  - `make test` with the PostgreSQL 18 binaries on PATH and a PostgreSQL-neutral environment: 70 legacy tests (1
    skipped), 748 unittest tests (7 skipped) and 60 pytest tests (before this round 731 unittest tests). The v30
    module (16 tests) also passes against PostgreSQL 17. ruff findings per file and rule equal the baseline;
    `public-tree-check`, `validate-manifest` and `sqlite-smoke` pass.
  - New tests: grammar (the four lookalikes, a sweep over the connector between the ordinals, the bracketed rule at
    every latest ordinal, controls, nested tables, the official row's final line replaced by each variant and by the
    forms that are read, a connector after white space), notice (row held alone in each column, 0.4 not projected,
    dotted clauses unchanged), hidden markers (11 invisible characters x 6 lines, in front and inside, in each column;
    controls: plain text, white space, nested tables), card store (no card; the read forms build the same blocks),
    detector (a session with
    `standard_conforming_strings` off, checked with `SHOW`, reads v30 alone as admitted and a second CHECK as not;
    `NO INHERIT`, and on PostgreSQL 18 `NOT ENFORCED`, are not read).
  - Mutation controls on an export of the code tip: the 22 of the previous round, the 13 of the independent verifier
    and 22 new ones (the lookalike check deleted or never made, bare head not read, bracketed head never or always a
    lookalike, off by one, nested-table paragraphs checked, a marker line not excluded, no omission required, the
    check before the outside-a-point check, 第 not read, a hidden marker not looked for, format or control characters
    not removed, white space removed too, only one of the two readings looked for behind an invisible character, the
    leading connector read without the white space (B8), `match` for `fullmatch` (D2), the pattern a literal again, a
    second check never looked for) are all killed, and the verifier's own set kills B8 and D2 now (its D1 anchors on
    the string literal that no longer exists; the second-check mutant above is its equivalent); the unmutated
    modules (169 tests) pass.
  - The three committed card publications (38 html files) re-render byte for byte the same with the old and the new
    generator.
  - Read-only against the production database with the notice served (active run sealed by loader 2.4.1):
    `load-pg --dry-run` rebuilds all 28 stored comparisons, the Alhemo one included, identically (0 readback
    mismatches, so the generator version stays 1.0.0) and equals the receipt of 37ec9e9 as a whole; a read-only
    `compose` of every registered notice re-proves the 16 carried notices and equals the receipt of 37ec9e9 (nothing
    dropped, the same three blocked clauses). It composes no release (`no_change_with_holds`): the carried re-proof
    compares the patch id, patch hash, effective date and predecessor hash of every served patch and reproduces all
    five of 1150057388, so the lane has nothing to load or activate for it. The `verify` table equals that of 37ec9e9,
    and the text hash of each of the 26 served `patch_only` patches, the five of 1150057388 included, equals a fresh
    parse. The five served patches (ids ff414477, fa90ca9a, 1a5478ec, 80a1ce26, 676688bb; predecessor and patch
    hashes) equal the listing the composition printed before the load. The real bundle on throw-away clusters (v30
    applied after a held 0.4, and v30 from the start) gives the same patches under PostgreSQL 17 and 18, and the same
    output as 37ec9e9 but for the run ids.
- Not done, and what is left to the acceptor:
  - The bracketed-form rule is a choice: `（五）～（十二）(略)` right after point 四 is held, a bracketed range anywhere
    else is sub-item text. Dropping the rule is one commit.
  - The invisible-character rule goes beyond the notes (same defect class, its own commit): dropping it is one commit.
  - `project.yaml`, `STATUS.md` and the sealed-by line above still name loader 2.4.0 and parser 1.5.0.
  - A held 通則 row (no clause code) shows in loader receipts but not in the lane's effective-date alarm or the
    website's pending list, which read clause-coded effects; no live instance exists.

## 2026-10-19 — 通則 rows: a general-principle row no longer refuses the whole notice; migration v30 (cards #3275, #2678)

- Status (Asia/Taipei): migration v30 was applied on 2026-10-19 at about 23:22; the change was merged to `main`
  (37ec9e9), deployed as loader 2.4.1 / parser 1.5.1 on 2026-10-20 at 00:07 and activated by the recurring lane at
  00:15 (run `68041b0b-4e7a-5254-82fa-d3664140ea83`, sealed 00:15:21), which serves the five patches of notice
  1150057388 (0.4, 4.2, 4.2.7, 4.2.8, 4.2.9, effective 2026-11-01). A read-only readback on 2026-10-20 (00:30-00:40)
  agrees: the v30 readback query returns all `t` (the check is the v30 pattern, the other two same-named checks are
  untouched) and that run is the active one. The bullets below record the change as it stood when written; the
  2026-10-20 entry follows it up.
- Defect: notice 健保審字第1150057388號 (concizumab / Alhemo, published 2026-10-14, effective
  2026-11-01) opens its 修訂對照表 with the 藥品給付規定通則 row. The row has no dotted
  designation, parser 1.5.0 read it as a continuation of a clause above, found none and refused the
  whole notice (`comparison row 0/1 does not start with a clause designation`), so none of its five
  clauses was served. The git-diff card store failed on the same row (`clause number not found`).
- Change (parser 1.5.1, loader 2.4.1; card generator version stays 1.0.0):
  - New `src/nhi_rule_history/comparison_grammar.py`: the string-level grammar of a comparison cell,
    with no database or document dependency, shared by the overlay and the card generator
    (`is_none_cell`, `is_general_principle_heading`, `cjk_ordinal`, `read_point_marker`,
    `split_general_principle`). The loader's code fingerprint now covers it.
  - Parser: a comparison row whose first paragraph, in either column, is the chapter heading never
    reaches the clause grammar. Each column is cut by its top-level CJK ordinals; point N becomes
    clause `0.N` (the project-assigned code) with exactly its own revised paragraphs, and its
    original paragraphs are the same point of the original column. A paragraph that only names an
    omitted range or point (`一、~三、(略)`, `五、~十二、(略)`, `十、(略)`) is an omission marker: it
    stays in the sealed source, is named in the patch evidence (`general_principle`), and is never
    projected or read as a point. `(略)` lines inside a point stay its text. Nothing is joined or
    inferred. A row that cannot be cut holds only itself, with a named reason, as a pending effect
    without a clause code (`general-principle:<table>/<row>`, designation `通則`, the reason in the
    unresolved scope), and the rest of the notice projects: heading in one column only, an original
    that reads `無`, text outside any point, an unreadable ordinal or range, ordinals that do not
    strictly increase, a column without a point, different point codes in the two columns, a marker
    drawn by a list label, a paragraph that reads like a clause designation. A row that goes on from a
    point (a point spanning two rows) still refuses the notice. A scan of the 28 registered
    comparison documents finds exactly one 通則 row, the Alhemo one (point 四 in both columns), and no
    point spanning rows.
  - Original cell `無` is read by one predicate everywhere: `無`, `(無)`, `（無）`, `無。` (NFKC).
  - The database decides whether a `0.N` point is a patch. The announced layer's
    `clause_patch_clause_code_check` (v21) admits dotted codes starting 1-9 only, so a `0.N` patch row
    makes `load` abort in its single transaction. `general_principle_patches_admitted` reads the live
    constraint (the pattern it holds, tested by PostgreSQL's own regular-expression engine against
    `0.1`-`0.99` and dotted codes; anything unreadable is false). Compose, `verify` and `load` ask.
    Before v30 the point is a held clause, `general_principle_patch_needs_v30`: a pending clause effect
    `0.N`, listed under `blocked_clauses`, and in the verification table's `blocked_reason` (the lane
    mirrors that gate, so its projected set still equals the table's admitted set); the notice's dotted
    clauses compose, load and activate. After v30 the same code projects the point as a `patch_only`
    patch, and a notice served with the point held is superseded to add it (the existing path; every
    served patch comes back byte for byte). `load` re-checks inside its transaction and refuses before
    writing if the check was narrowed after compose.
  - Migration pair `2026-10-19_nhi_rule_history_announced_general_principle_code_v30` (+ `.rollback.sql`,
    readback `database/queries/announced-general-principle-code-readback-v30.sql`): widens ONLY
    `nhi_rule_history_announced.clause_patch_clause_code_check` to the publication layer's pattern
    (`^(0[.][1-9][0-9]*|[1-9][0-9]*(?:[.][0-9]+)+)$`); the same-named checks of `composed_clause_version`
    and `clause_reader_profile` are untouched. The forward file refuses unless the v21 check is in place; the
    rollback restores the v21 check exactly and refuses while any `clause_patch` row holds a `0.N` code, which
    means for good once a run that holds one has been loaded (sealed runs are write-once).
  - Loader: `blocked_clauses` also lists a held 通則 row (under its designation), so a receipt that
    holds one is not green.
  - Card store: a 通則 row is one `clause` block per point it amends (`clause_id` and `clause_codes`
    `0.N`, path `藥品給付規定/通則/0.N`, built from that point's original and revised paragraphs alone;
    the heading and the omitted ranges are on no card), cut by the overlay's own grammar, so a card
    serves the codes the overlay projects. A block's `clause_id` is in its `clause_codes` and every code
    is a clause code, which is what the website export checks. A row the grammar cannot cut makes no
    card (the notice is listed as failed) instead of a card that attaches to nothing.
    `docs/diff-cards.md` and `docs/continuous-update.md` state the rules.
- Verification (producer's own; the independent acceptance is not done):
  - `make test` with the PostgreSQL 18 binaries on PATH and a PostgreSQL-neutral environment: 70
    legacy tests (1 skipped), 731 unittest tests (7 skipped) and 60 pytest tests; before this change
    70 (1), 666 (7) and 46. The v30 module (14 tests: pattern parity with v18 and v21, the file's
    statements, apply / refuse twice / rollback / refuse rollback with a `0.N` row, the readback, the
    detector failing closed, and two end-to-end loads) also passes against PostgreSQL 17. Twenty-two
    mutation controls (an omission marker read as a point, columns not compared, a point continued by
    the next row, ordinals allowed to go back, a held row not listed, `無` read exactly, a card built from
    the whole row, a card serving the label, the point projected whatever the database says, no
    re-check at load, a detector that never sees v30, a verification table that does not mirror the
    hold, a detector that accepts a partial check, one that reads only the first regex match, one that
    ignores a second check on the code, a card store without the point-marker identity check, an
    attachment sorted under a 通則 point, a marker line with another ordinal inside, one that ends in an
    omission, or one led by a connector symbol that stays a point, a point that starts at the heading,
    the original point taken by position) each make a test fail, and so do the 13 mutations of the
    independent verifier.
  - Independent verification (ACCEPT-WITH-NOTES) and its fixes: (1) a range written with a connector
    other than `~` `～` `〜` (`∼` `﹏` `－` `—` `至`) read as point 一 and projected a spurious 0.1; a marker
    line that names another ordinal and `、`, ends in an omission, or starts with a dash, tilde or
    connector symbol and is not a recognised range is now `range_marker_unreadable` and holds the row
    (none of the 12 publication points or the 36 marker lines of the 28 registered documents is touched);
    (2) tests for the two surviving mutations, written as unittest tests so they do not depend on the
    pytest run; (3) the detector reads the code check only when it is the one named check on
    `clause_code` and consists of a single regular-expression match, so `... AND clause_code <> '0.50'`,
    an OR, another operator and a second CHECK on the code are all "not admitted".
  - The three committed card publications (38 html files) re-render byte for byte the same with the
    old and the new generator.
  - Read-only against the production database (v21 check in place): `load-pg --dry-run` rebuilds all 27
    stored comparisons identically (0 readback mismatches, so the generator version stays 1.0.0) and lists
    the Alhemo comparison as `would_insert` with the blocks 0.4, 4.2, 4.2.9, 4.2.7, 4.2.8; one other
    bundle (partial attachment inventory) still fails. A read-only `compose` of every registered notice
    re-proves the 15 carried notices and their 21 served patches exactly as the old code does and adds the
    Alhemo notice (effective 2026-11-01) with patches 4.2, 4.2.7, 4.2.8 and 4.2.9 and 0.4 held with
    `general_principle_patch_needs_v30`; the LibreOffice cell rendering is exact for all five and the
    body-text check passes. The text hash of each of the 21 served `patch_only` patches equals a fresh
    parse under both the old and the new parser.
- Not done, and what is left to the acceptor:
  - (When written) v30 was not applied, so 0.4 was not served; applying it is irreversible in practice once a run
    that holds a `0.4` patch has been loaded. It has since been applied and that run is loaded and active (status
    line above), so v30 cannot be rolled back.
  - (When written) the change was not deployed and `project.yaml` and `STATUS.md` described loader 2.4.0 and
    parser 1.5.0 as the deployed versions; they still do, this log does not update them.
  - The unmerged round-7 candidate branch already names parser 1.6.x and loader 2.5.0; this change
    takes parser 1.5.1 and loader 2.4.1 so main does not claim those numbers, and that branch needs
    renumbering when it is integrated.
  - A held 通則 row (no clause code) shows in loader receipts but not in the lane's effective-date alarm or
    the website's pending list, which read clause-coded effects; no live instance exists.

## 2026-10-19 — CI `verify`: deterministic ODT test fixtures

- `ci` / `verify` failed on `main` (run 39245941165) in `make test`:
  `test_continuous_update.ContinuousUpdateTests.test_existing_v12_target_replays_without_byte_changes`
  raised `ContractError: existing corpus raw markdown does not verify`. Product
  code was correct; the fixture was not.
- Root cause: the ODT fixtures in `tests/test_continuous_update.py` called
  `ZipFile.writestr` with a plain entry name, so each build stamped
  `time.localtime()` into the DOS header at two-second granularity. The test
  builds two bundles from two separate fixture calls and asserts a byte-exact
  replay; `raw.md` embeds each block's `artifact_sha256`, which is the SHA-256
  of those ODT bytes. Two calls that straddled a two-second boundary therefore
  produced different digests and a different `raw.md`. Measured window between
  the two calls: 0.0136 s, so roughly a 0.7 % failure rate per run — the test
  was a clock race, not a code defect.
- Repair: every entry is now written through `_fixture_zip_info`, which pins
  `date_time` to `(1980, 1, 1, 0, 0, 0)` and `compress_type` to `ZIP_STORED`,
  the same shape `tests/test_canonical_promotion_migrations.py` already used.
  `test_zip_fixtures_carry_a_pinned_entry_timestamp` is the mechanical guard;
  reverting the helper makes it fail on all five fixtures.
  `test_bundle_seal_verify_and_idempotent_replay` carried the same latent race
  and is fixed by the same change.
- The byte-replay contract and `artifact_sha256` binding are unchanged. No test
  assertion was relaxed to make CI pass.
- Verified on Python 3.12 in a fresh `pip install '.[test]'` environment:
  `make test` (70 + 558 unittest, 46 pytest, zero failures), plus the steps the
  red run never reached — `make validate-manifest`, `make sqlite-smoke`,
  `make public-tree-check`. A repro that forces the two fixture builds across a
  two-second boundary fails before this change and passes after it.

## 2026-10-19 — Git-diff card store (v29) and `load-pg` (card #2495), not applied

- Added the migration pair `2026-10-19_nhi_rule_history_diff_card_v29` (schema
  `nhi_rule_history_diff_card`: write-once tables `comparison` and
  `comparison_block`, and the reader view `v_public_comparison_block`), its
  readback query `database/queries/diff-card-readback-v29.sql`, the loader
  `tools/diff_cards/pg_store.py` behind `python -m tools.diff_cards.build load-pg`,
  and `tests/test_diff_cards_pg.py` (unittest style, so `unittest discover`
  runs it). The new section in `docs/diff-cards.md` carries the view contract,
  the attach rule and the loader's receipt; `docs/reader-experience.md` states
  how the card keeps the reader rules (labelled sign column, strike-through,
  no browser-side diff).
- Why: the announced layer holds only the revised column of a notice's
  修訂對照表, so a git-diff card cannot be drawn from PostgreSQL alone. The store
  keeps the official table cut into per-clause blocks with exact paragraphs and
  the row-by-row diff, keyed by the SHA-256 of the ODT (the value the announced
  layer records as `source_artifact_sha256`). Presentation data only: no
  clause-history promotion, no legal-effective-date claim, no model call.
- Read-only dry run against the production database before the migration is
  applied: 30 registered notice bundles, 1 with a bad queue receipt, 27 turn
  into a comparison, 2 are listed as failed (one with a partial attachment
  inventory, and the 通則 notice, which has no clause number). All 16 source
  files the announced layer serves get a card, the 2.6.1 notice included.
- The loader takes the same ODT attachment the overlay parses (the candidate
  loop of `parse_notice`) but does not need the overlay's full parse, so
  older notices whose raw.md receipts differ from the ODT still get a card in
  the store; the website exports only the source files the announced layer
  serves. Nothing here changes the overlay, its code fingerprint or what is
  served.
- `clause_codes` rules, as ruled by the accepting owner: a clause block serves its own id, then the
  clause of every paragraph of its row that starts with a clause designation (the overlay's heading
  grammar), revised column first and then headings only the original column has. So the row of 9.5
  serves 9.5 and 9.5.1, and a 9.2 row that also holds 9.26 and 9.69 serves all three. An attachment
  block serves the union of its notice's clause blocks' codes in block order. The load-pg receipt
  lists each source file's blocks with `clause_id` and `clause_codes`.
- Clause rows of further tables: `build_blocks` turns every row of a further comparison table into an
  attachment block. The card store (in `pg_store`, not in `build_blocks`) makes a row of a further
  給付規定 table a clause block when its first revised paragraph starts with a clause heading (the
  first original paragraph when the revised cell reads 無), built exactly like a first-table row.
  The 2.6.1 notice's 2.6.2 and 2.6.3 rows are such rows. Clause blocks come first in block order.
- `sources_nhi.HEADER_RE` takes an optional 建議 prefix on the revised header, which the 2.6.1 notice
  prints; the kind (給付 or 附表) still comes from the two headers together. The 38 html files of
  the three committed card publications re-render byte for byte the same with the old and the new
  generator, and the nine-notice ODT snapshot of the NHI publication is byte-identical between them.
- Not applied: the migration is applied, and `load-pg` first run, by the
  accepting owner, never by the producer. Rollback is the paired file (drops the
  view, tables, functions and schema with RESTRICT; the rows are rebuilt by
  `load-pg`).

## 2026-10-13 — Diff-card generator on main (presentation lane, tool only)

- Added `tools/diff_cards/`, `docs/diff-cards.md` and `tests/test_diff_cards.py`:
  deterministic code-diff style comparison cards for one amendment (HTML lookup
  page plus 1080x1350 card pages; PNGs are derived and stay out of Git). Three
  source lanes: the NHI ODT 修訂對照表, a hand-reviewed row spec for statutes,
  and administrative-rule points from the gazette text with an order-number
  identity gate and a summary gate. Presentation only: no PostgreSQL write, no
  clause-history promotion, no complete-history claim.
- The rendered card sets (`publications/diff-cards/`) are not part of this
  commit.
- The tests are pytest-style: `make test` runs them after the unittest
  discovery, and CI installs the `test` extra (`pip install ".[test]"`).

## 2026-10-13 — Overlay auto-activation released under named residual classes

- Released the recurring overlay lane's activation switch at 2026-10-13
  14:44:41 +08:00 through the existing private migration pair (one
  configuration value on one row, before-image kept; the paired rollback holds
  again; neither direction changes what is served). Nothing was waiting: the
  official feed has carried no new drug-rule amendment notice since the
  2026-09-15 batch. The served run is still `2813b674…` and the loader 2.4.0;
  the round-7 candidate (2.5.0) is not deployed.
- Basis: the route the independent verifier itself named in round 6 beside its
  "do not release" verdict, namely that the controller accepts the residual
  classes by name and every activation review compares the served effective
  date with the official PDF. The audit tier ruled for that route; the producer
  did not self-accept. Accepted classes, each with no instance in the official
  corpus (28 comparison documents, 1,081 comparison paragraphs, 94 real in-cell
  headings): a sign before a heading merges it into the clause above (a
  regression of parser 1.5.0); the effective date a reader sees can differ from
  the parsed one through inline text boxes, white or tiny digits, tab leaders,
  page headers or footers, or two statements before one table (the last wins);
  the lane's loader-timeout path, whose fix is deployed and producer-tested but
  not independently verified.
- Compensating control: each activation still passes every existing gate and
  the panel and subscriber-export confirmation with rollback, and files one
  review request. The reviewer compares, against the notice's official PDF and
  not the ODT, the effective date, the revised-column text (no second
  designation inside one patch), and that served plus held clauses cover the
  whole comparison table; within 24 hours and always before the effective date;
  a mismatch is rolled back first and recorded as the first real instance.
- Hold again when a real instance appears, a review is overdue, or the owner
  asks to read each batch before it is served.
- Read-only check the same day: the 21 served patches equal the live subscriber
  JSON per clause (code, reference number, effective date, patch SHA-256). The
  revised text of 2.6.1, 2.1.4.2, 3.3.28, 4.2 and 8.1.3 is found line by line in
  the same clause of the official 115.9.22 chapter files, whose headings state
  115/9/1 or 115/10/1; 2.6.1 still normalizes to `c85cbcdd…`, as on 2026-09-14.
- Not done, a separate release: the current publication is still the
  2026-07-29 seal, while chapters 1, 2, 3, 4, 5, 8 and 9 have newer official
  editions (through 115.9.22). Three consumers must change before a reload: the
  2.6.1 loader that the subscriber sync runs on every tick (its predecessor
  text hash is fixed, so a chapter file that already holds the 115/9/1 text is
  refused), the terminology tagging run (bound to the publication run, to be
  loaded again), and the reader page, which has no presentation for a patch
  already merged into the current chapter file.

## 2026-09-29 — Read-only facade schema nhi_rules (v28) applied

- Built card #2678 option B: 13 views over the publication, announced-release,
  clause/edition and update-queue stores. Views only: no table, function,
  trigger or writer; no data moved; no loader, lane, hold or consumer touched.
  All views are security_invoker, not updatable, and open to the owner only.
  Map for the class: `docs/read-facade.md`.
- Applied 2026-09-29 10:13:58 +08:00 (file sha256 prefix `58d7cdfbefd0`).
  Fresh-connection readback with the committed readback file: every `ok`
  column true; per-view row counts equal the source tables; every text shown
  hashes to its published sha256.
- Independent verification passed with notes on the file `92435acfcd1c`.
  Fixes made before apply: the general-principles hunk `change_kind` now
  follows the reader API (latest sealed diff run) with the store's kind kept as
  `source_change_kind` (8 of 26 hunks differed before); a bounded `sort_key`
  cast; comment wording; shared-address notices list all reference numbers;
  the coupling note. Only the disposable-cluster tests were rerun (PG 18 and
  17, 13 tests each, no skips; announced-release regression 27 tests), plus a
  rolled-back dry run on the production database.
- Consumer-path spot check against the reader API (not the source tables): five
  clauses (a general-principles chain, two 10-01 patches, the composed 2.6.1,
  a new clause) and all 28 notices, 80 checks, 0 failures.
- Observations left as they are: clause 0.6 has one trailing space more in the
  clause store than in the publication; a second sealed clause import would
  empty the two general-principles views, as it does the reader history
  endpoint.

## 2026-09-29 — Overlay loader 2.4.0 deployed; auto-activation still held

- Merged round 6. The effective-date statements, comparison-table titles and
  comparison headers are checked at parse for hidden, conditional or
  annotated content (including style-based hiding), and compared with the
  body text LibreOffice draws (rendering rule 1.2.0). Inside comparison
  cells a dotted number after a break is a designation whatever follows,
  except whole unit words, percent signs, brackets and listed versions
  (parser 1.5.0). A refused rollback now says how to unblock it.
- The independent verifier found it safe to deploy with the hold kept on. A
  read-only compose on the served run carried 14 notices and reproduced 20
  clauses, as in round 5, and the real patch hashes are unchanged across
  versions.
- Auto-activation stays held. The verifier found three gaps, none in the real
  data: a sign before a heading suppresses the designation (a regression from
  parser 1.4.0); the effective date a reader sees can still differ from the
  one read, through inline text boxes, white digits, tab leaders, page
  headers or footers, or two dates before one table; and a lane-side loader
  timeout skips confirmation, rollback and the review request.

## 2026-09-29 — Resolution guard v27 applied

- Applied v27 at 2026-09-29 03:14:02 +08:00, after loader 2.3.0 was live and
  the first recurring overlay fire and subscriber sync on it had passed with
  no writes. The read-back function bodies equal the migration's, the
  function attributes and triggers are unchanged, and no row changed.
- Production controls, each in a rolled-back transaction: a resolution for a
  run that was served before and is not served now is refused; one for the
  served run is accepted. The rollback file's bodies equal the pre-apply
  production bodies, so the rollback is exact.

## 2026-09-29 — Overlay loader 2.3.0 deployed; v27 pending; auto-activation still held

- Merged round 5. The cell rendering check (rule 1.1.0) now also reports,
  per paragraph, hidden text (character, paragraph and label styles, hiding
  fields, hidden or conditional sections), bullets and case maps. A revised
  cell with any of them, or a rendering that does not report them, cannot be
  confirmed. Parser 1.4.0 reads designations drawn by list labels and
  CJK-named headings in a fixed order and fails closed on them.
- Rollback carries resolutions back by recency. A change made only in the
  rolled-back run is carried back, a change made only in the restored run is
  kept, and a change in both refuses the rollback. The restored run is
  activated before anything is written to it.
- The independent verifier found it safe to deploy with the lane's
  activation hold kept on. A read-only compose on the served run gave 20
  reproduced and 14 carried patches, byte-identical to the producer's
  receipt. The real clause texts are byte-identical across the four reviewed
  loader versions.
- Migration v27 moves the resolution writer's rules into the database and is
  verified but not yet applied. It must follow this deployment: loader 2.2.0
  writes before it activates, so under v27 it would refuse a rollback that
  carries a withdrawal back.
- Auto-activation stays held. The effective-date statement sits outside the
  comparison table, so hidden or conditional content in it can show readers a
  date other than the one the parser reads (O1). Loose designations without a
  terminal stop still merge into the clause above (B5). Neither occurs in the
  real data.

## 2026-09-28 — Overlay loader 2.2.0 deployed; auto-activation still held

- Merged the unattended-use hardening. It adds per-cell LibreOffice rendering
  checks with labels and separators, and in-cell designation refusal.
  Covered-cell lists now follow LibreOffice, and failures are isolated per
  notice and per rendered document. Served resolution pins are part of the run
  identity, activation locks the resolution table, rollback carries changed
  resolutions back, and a moved predecessor is reported as its own
  non-blocking hold.
- Changed the subscriber sync's 2.6.1 entry tool to hold the global announced
  lock from its read of the served run through any re-activation. The
  independent verifier reproduced the race with the previous tool: an overlay
  activation was silently reverted and the chain left inconsistent. With the
  new tool the activation waited and committed. The 2.6.1 module itself is
  unchanged, so its normalization and diff run identities stay the same.
- Auto-activation of new composites stays held. The verifier constructed four
  cases that pass the rendering gate while publishing wrong content: a
  designation drawn by a list label, hidden text, bullets, and case
  transforms. None occurs in the real data. They are the next hardening round.

## 2026-09-28 — Announced overlay release 2 in production; recurring lane registered

- Composed read-only with the verified arguments. The run reproduced the
  independent verifier's id (`2813b674…`, sealed `5c1afbf9…`) with the expected
  holds. The load was inert. Just before activation, read-only checks
  confirmed the served run, the current publication and the ten carried
  resolutions were unchanged since the load. Activation passed `--load-receipt`
  and served 21 patches.
- The next subscriber sync deployed the site. A per-clause predicate on the
  built JSON returned 21/21, and the build's canonical hash equals the
  authenticated live JSON's.
- Registered the private overlay lane (every 15 minutes) with activation held.
  While held, new composites are composed and loaded inert, and the
  post-effective `effective_unconsolidated` step still runs. Also registered
  the effective-date alarm (every 6 hours). Auto-activation stays held until
  the four remaining unattended-use weaknesses the verifier rated high are
  fixed and verified.

## 2026-09-28 — Announced overlay release 1 in production

- Loaded and activated run `ce4454ed-b580-58b0-a8ab-0d1a07e6a5fd` (loader
  1.0.0 with the seal-shape fix): composed read-only first with explicit notice
  paths, which reproduced the independent verifier's queue-mode compose (same
  run id and sealed fingerprint `b536885b…`). The load was inert (the served run
  was unchanged). The subscriber sync's 2.6.1 receipt check passed read-only on
  the loaded run, and activation served 10 patches.
- A fresh read showed the active run, the re-bound 2.6.1 normalization and diff
  runs, and the panel's announced contract listing 2.6.1 plus nine `patch_only`
  clauses effective 2026-10-01.
- The first subscriber sync after activation passed the 2.6.1 loader step,
  exported through the site's patch_only-capable exporter, and deployed.
  A per-clause predicate checked each clause's code, notice reference,
  effective date, patch hash and composition status against the built JSON:
  10/10. The same check had failed on the pre-activation file (negative
  control). The built file's canonical hash equals the authenticated live
  JSON's.
- Rollback path: `tools/load_announced_notices.py rollback --from-run-id
  ce4454ed-b580-58b0-a8ab-0d1a07e6a5fd` re-activates the previous chain
  (rehearsed by the verifier; not exercised in production).

## 2026-09-28 — Announced overlay: ODF list labels and registered-manifest identity

- Gap: automatic ODF list labels (`1.`, `(5)`) are not character data, so six
  clauses effective 2026-10-01 (8.2.19, 9.139, 9.140, 9.26, 9.5.1, 9.69) and
  four effective 2026-09-01 (5.6.1, 9.43, 8.2.19, 3.3.32) stayed pending; and
  queue mode refused all five 2026-09-01 bundles because corpus bookkeeping
  re-saved `manifest.json` after registration.
- `nhi_rule_history.odf_list_numbering` (rule `odf-list-label/1.0.0`) rebuilds
  labels with the LibreOffice Writer import and number-tree rules; for
  documents generated by Microsoft Office the per-level counter model and the
  ODF 1.4 `number:num-list-format` must agree. Unimplemented features fail
  closed (`unsupported_list_numbering`). Printed text is label + tab/space/
  nothing + text; `raw_text_sha256` stays the registered block hash. A clause
  with list paragraphs is projected only when the LibreOffice check is exact
  (`official_rendering_unverified` otherwise). Parser 1.1.0.
- `registered_manifest_identity`: the registered canonical manifest bytes are
  rebuilt by reverting only `extraction_status.mineru`/`.proofread` and must
  hash to the queue receipt; the notice is identified by that digest.
- Verification: labels equal LibreOffice 26.2's on all 234 labelled paragraphs
  of the 26 notice ODTs in the corpus (0 differ; 17 paragraphs in Word-only
  CJK formats and 1 outline heading fail closed); all 58 labels of the newly
  projectable clauses and 9.69 precede their text in the official PDF text
  layer. Previously projected clauses: text, hashes, patch ids and component
  manifests unchanged and equal to the active run's rows; only
  `unprocessed_event_scope` of 9.56, 9.103, 9.2 and 9.5 changes. All five
  2026-09-01 manifests are proven identical to their receipts.
- Observed read-only on 2026-09-28: the `corpus_registered` queue was drained
  (10:36-12:31 +08) and run `ce4454ed-b580-58b0-a8ab-0d1a07e6a5fd` was
  activated at 10:56, so queue mode selects nothing now; compose replays used
  the recorded registration receipts. Receipt:
  `docs/audits/2026-09-28-announced-list-numbering-verification.json`.
- Tests: `make test` with PostgreSQL tests on a throwaway initdb cluster:
  70 + 561 OK (base commit in the same environment: 70 + 541).
- Not done: nothing loaded or activated; 9.69 (nested table) pending; notices
  already carried by the active run cannot gain clauses without a rollback or
  a re-projection lane; independent verification pending.

## 2026-09-28 — Proposal lane resumed; composite seal made compatible with the subscriber sync

- Owner direction: the 2026-07-28 request to stop model calls while the
  methodology was written was temporary, but it was recorded as an indefinite
  pause (task 261 parked at 2099, wrapper default-deny, resume gated on the
  M1/M2 validator and a 10-unit pilot). On 2026-09-28 Copper stated he never
  wanted a pause. The private scheduler migration resumed task 261 the same
  day with an exact-state guard, an immutable before-image and a rollback that
  restores the parked row from it. The wrapper's environment switch is now a
  default-enabled kill switch; the scheduler row is the only pause lever. The
  methodology items stay as canonical-history work, not dispatch gates
  (`docs/agent-work-methodology.md`, `docs/gap-register.md`, `project.yaml`).
- First resumed fire failed with `bundle manifest is missing`: six items were
  acquired before the 2026-08-28 controller move, and their immutable update
  bundles did not survive it. The lane takes the oldest item first, so it
  would have stalled on the first of them indefinitely. The private controller
  now retires exactly that case to `failed_terminal` with
  `NHI_UPDATE_BUNDLE_UNAVAILABLE` and zero worker calls. It applies only when
  the bundle directory is absent, the bundle root is present and non-empty,
  and a different controller actor wrote the acquisition. A present but
  altered bundle still fails closed. The six notices' current text is served
  through the announced overlay instead.
- Composite seal: `prepare_overlay_release` stored table fingerprints for
  every carried table with rows. When the base carries the legacy document
  tables, that is 24 keys. The subscriber sync re-verifies the active run on
  every tick with `announced_dyslipidemia.verify_announced_material`, which
  requires dict equality over the 17 sealed-count tables. The first sync
  after activating the rehearsed run would therefore have failed with
  `sealed source release receipt does not replay` and frozen the paid site.
  Stored counts, fingerprints and output now use the 2.6.1 convention.
  `verify_overlay_release` still checks every carried table at load time.
  Activation also refuses a run carrying 2.6.1 unless the sync's own
  read-only receipt check passes first. The new assertions fail on `a1e0f11`
  and pass after the fix. Because the code fingerprint changed, the rehearsed
  run ids in the 2026-09-28 overlay receipt are superseded.

## 2026-09-28 — Deterministic announced-notice overlay loader

- Gap: after 2026-07-28 no registered notice became structured data. A notice
  at `corpus_registered` could reach announced rows only through the model
  proposal stage (scheduler task 261), which has not run since 2026-07-28, or
  a clause-specific loader; the only announced amendment, 2.6.1, came from the
  hash-locked `announced_dyslipidemia` loader. On 2026-09-28 the queue held 15
  items at `corpus_registered`: the 2.6.1 notice, five notices effective
  2026-09-01 and nine effective 2026-10-01.
- `nhi_rule_history.announced_notice` parses a registered corpus bundle
  without any model: re-hashes the manifest inventory, requires the project
  ODT blocks to equal the `raw.md` source-block receipts, finds the two-column
  comparison table, parses the stand-alone ROC effective date on NFKC text
  (official files use the compatibility ideograph U+F98E for 年), segments
  clauses at codes ending in their own full stop, and keeps the revised column
  as exact text with whitespace elements rendered. Appendix tables and listing
  or price changes become pending effects. Paragraphs whose ODF list numbering
  draws a label are not projected (`generated_list_label`); LibreOffice
  rendering is the independent exactness check.
- `nhi_rule_history.announced_release` composes one new sealed release run: the
  active run's rows are carried (each stored row hash must replay first; only
  `run_id` and its row hash change), every new clause becomes a `patch_only`
  patch, the 2.6.1 normalization and exact diff are rebuilt for the new run by
  the unchanged 2.6.1 loader after a positive control reproduces the served
  run ids and sealed fingerprints exactly, the reader profile is re-bound with
  identical content, and the latest resolution of each carried patch is
  carried with its evidence keys verbatim. Load is inert; activation and
  rollback are single append-only transactions with recorded previous chain.
  No DDL; the schema limits are listed in `docs/continuous-update.md` section 14.
- CLI `tools/load_announced_notices.py` (`verify`, `compose`, `load`,
  `activate`, `rollback`). Fixtures: office:body cuts of the four official
  ODTs named for 2026-10-01 (8.7-12.3 KB each, checksum-pinned, block ids
  pinned to the registered `raw.md` receipts), built by
  `tools/build_announced_notice_fixture.py`.
- Tests: 20 new (grammar with confusable negatives, fixture expectations,
  span reconstruction, fail-closed tables, generated labels, LibreOffice
  exactness with a tampered negative, and a live disposable-cluster
  compose/load/replay/activate/rollback). Full suite with disposable clusters:
  532 tests, OK (7 skipped).
- Rehearsal on a disposable database restored from a read-only production
  dump: `docs/audits/2026-09-28-announced-notice-overlay-rehearsal.json`.
  The served announced payload of the restored copy equals the live panel
  payload; the composed runs computed against production (read-only) equal the
  rehearsal runs; load changes nothing served; activation serves 2.6.1 plus nine
  new patch-only clauses with every 2.6.1 content field identical; rollback
  restores the payload except the profile activation time.
- Findings: six of the fifteen clauses effective 2026-10-01 draw generated
  list labels and stay pending (8.2.19, 9.139, 9.140, 9.26, 9.5.1, 9.69); the
  five 2026-09-01 notices were migrated after registration, so their manifests
  no longer match the queue receipts and queue mode refuses them; the
  subscriber export accepts only `reviewed_composite` patches and must accept
  `patch_only` before activation.
- Not done: nothing loaded, activated or scheduled in production; consumers
  unchanged; independent verification pending.

## 2026-09-24 — Classifier-version reselection lane for ignored RSS work items

- Gap: `docs/continuous-update.md` requires a review lane for nonmatching items,
  but `guard_transition_insert` refuses every exit from a terminal state, so the
  section 4.2 notice (work item `032c851a-a2c1-520b-ae1d-cc787255e159`) could not
  be reopened after classifier 3.0.0 selected its title.
- Migration `2026-09-24_nhi_rule_history_update_queue_reselection_v3` (with
  rollback) replaces the recovery-v2 guard with one added exit:
  `ignored_non_rule -> selected` for actor `deterministic_classifier_reselection`,
  whose evidence carries `decision=classifier_version_reselection`, two distinct
  classifier versions, and the SHA-256 of the item's first title; the same
  classifier version cannot reselect an item twice. The rollback restores the
  recovery-v2 guard byte for byte and drops only the new marker table.
- `plan_classifier_reselection` (read-only) and `reselect_ignored_work_item`
  derive the prior classifier from the ignoring evidence (poll label plus the
  poll's parser version, or the runner's label) and re-run the title classifier;
  CLI `update-queue-reselect` plans by default and applies one item with
  `--apply`.
- Tests: 9 new (static guard parity, decision table, and live tests on a
  disposable initdb cluster: plan, five refused inserts, reselect once, the
  same version cannot reopen twice, rollback). Full suite with disposable
  clusters enabled: 512 tests, OK (7 skipped).
- Independent review (Codex, separate model family; read-only; its own disposable
  clusters): `SHIP`, C/H/M/L = 0/0/0/2. It ran 13 extra guard probes (every
  missing/null evidence field, sequence, from-state, backdated time, bundle and
  candidate identifiers): all refused. L1: the private runner still wrote the
  classifier-2 label on selected -> ignored, which the resolver reads as 2.0.0;
  the runner now writes the classifier version string. L2: a present but
  malformed `feed_observation_id` passed the loose UUID precheck and its cast
  aborted the whole plan; the planner now requires a canonical UUID and treats a
  malformed one as an unknown prior classifier (test added). The applier now
  verifies its committed row by transition id, so a runner advancing the item
  right after the commit no longer reads as a failed write. Noted limit: the
  guard binds evidence shape and title, not classifier semantics; the planner and
  applier own that decision inside the trusted stage-only writer boundary.
- Live, 2026-09-24 (+08): migration applied at 15:13:55; receipt
  `docs/audits/2026-09-24-update-queue-reselection-v3-live-migration.json`
  (69 items, 220 transitions, 528 attempts and 2 generations unchanged; guard
  digest `50ca65eb…` -> `159fde4c…`). The read-only plan over 42 ignored items
  found 1 to reselect (the section 4.2 notice) and 41 still unselected. The
  notice was reselected at 15:14:12 (seq 3); the next scheduled run acquired it
  and registered corpus bundle `gov_健保審字第1150672381號` at 15:25:28 (seq 4-5).
  Its ODT is the same file (SHA-256 `1c5829bf…`) the 2026-09-24 comparison cards
  used. Receipt: `docs/audits/2026-09-24-section-4-2-classifier-reselection-receipt.json`.


## 2026-09-24 — RSS drug-rule classifier 3.0.0: clause-code titles without 藥品

- Miss: 健保審字第1150672381號 (2026-09-15), titled
  `公告修訂4.2.血液代用製劑及血液成分製劑及附表十八之五重型血友病患醫療評估追蹤紀錄表之給付規定。`,
  was observed on 2026-09-16 and closed as `ignored_non_rule` because classifier
  2.0.0 needs a drug noun (藥品/藥物) in the title; section 4.2 names a drug class
  instead. The same batch's other rule notices reached `corpus_registered`.
- Classifier 3.0.0 (parser `nhi-rule-history-rss/1.2.0`) keeps every 2.0.0
  selection and also selects a rule term plus a drug-rule clause code written
  directly after 修訂; titles naming 特殊材料/特材 stay unselected. Poll packages
  are re-verified with the classifier of their own parser version (1.0.0, 1.1.0,
  1.2.0), so sealed 1.1.0 packages keep their 2.0.0 selection.
- Replay over all 69 distinct RSS titles observed from 2026-07-27 to 2026-09-24:
  2.0.0 selects 27, 3.0.0 selects 28; the only change is the 4.2 notice. Both
  special-material titles with 給付規定 stay unselected.
- Tests: positive control (the 4.2 title), selections kept from 2.0.0, and six
  confusable negatives (two observed special-material titles, a clause code
  followed by 特殊材料, a clause code without a rule term, a date after 修訂, and a
  給付原則 title); a sealed 1.1.0 package keeps its 2.0.0 selection and rejects a
  3.0.0-only selection.
- Not done here: the observed 4.2 item stays terminal `ignored_non_rule`, since
  terminal states refuse any further transition and no reclassification lane
  exists yet. Re-driving it needs a design-gated queue change.

## 2026-09-14 — 2.6.1 post-effective-date reconciliation receipt and decision-aid restoration

- Context: the 2.6.1 dyslipidemia amendment (健保審字第1150671962號) took effect on
  2026-09-01. By the v22 design, `v_public_clause_patch` then computed
  `effective_date_reached_unresolved` and the Table 1 LDL-C decision aid switched
  off until a reviewed `effective_unconsolidated` or `reconciled` receipt existed.
  No receipt had been written for 13 days; the official chapter page had meanwhile
  been refreshed to 第二節 心臟血管及腎臟藥物 (115.8.21更新).
- Review performed before writing the receipt. (1) The refreshed official chapter
  ODT (dl-55675, SHA-256 `6e30ecf1a59d0180c8a10f6a0962dd6644c0139eb351ba4f2b0ee22f788e2f41`,
  69,319 B; same URL as the sealed predecessor artifact `3017546f…`, new bytes) and
  DOCX (dl-55674, SHA-256 `6f3ee623e8c11f0ed0bd5423ee8ecd47654908d5d915d2a73c7a60ec7e3d0bc9`,
  68,840 B) were fetched from the authority page; their 2.6.1 clause equals the
  sealed composed clause `5ec990c9-32c6-5159-bdb5-3925e761a21e` (`7f371d56…`) under
  `unicode-nfkc-remove-all-whitespace/1.0.0`: 8,053 normalized characters, SHA-256
  `c85cbcdd206234bc183e2aac4902aac61c86c04c0d7b8400dd3ce181794c1332` on all three
  sides. (2) The composed clause's predecessor hash `5c6cbaaa…` matches the active
  publication run `a707d13a-0b06-5dfe-96b7-6d107ab8793f`. (3) The 57 distinct
  official RSS items observed from 2026-07-27 to 2026-09-14 contain one
  dyslipidemia notice and no correction, withdrawal, or competing 2.6.1 effect.
  (4) The chapter-document watch last ran on 2026-09-07 and the RSS poll on
  2026-09-14.
- Wrote resolution event 40 (`reconciled`) through `set_patch_resolution` inside
  one transaction with a read-back gate; a fresh connection then returned
  `effective_reconciled`, `decision_aid_available=true`,
  `legally_auto_selectable=false`, and decision model `ddb7d27d…` visible again.
  Receipt: `docs/audits/2026-09-14-dyslipidemia-2-6-1-effective-reconciliation-receipt.json`.
- `tools/audit_announced_dyslipidemia_release.py` passes again without the
  release-control drill (34/34 predicates, 21/21 branches, six LDL boundaries):
  `docs/audits/2026-09-14-dyslipidemia-effective-reconciliation-audit.json`.
- Subscriber projection: the 15-minute projection sync detected the fingerprint
  change (`1924342f5d3716741923fb51fbdbaae42fbace4632b0d37c1692b91b1ee4cf02`) and deployed the paid site from commit
  `0a42fa15bcc61bb20fc5f330d6d52b3c9f5bbbed` as Pages deployment `73badfc0-89bb-47eb-a793-5d9fc1e1013c`
  (https://73badfc0.copper-s.pages.dev); the authenticated live JSON SHA-256
  `2cba1dc81fb1d3e0f9501f453d5b59078909f03590f69dea15f5d3d706141c1b` equals the built artifact. `announced_versions[0]`
  now reads `effective_reconciled` with the decision model present, and the
  composed 2.6.1 text (9,249 characters) carries `115/9/1` and 表二. Receipt:
  `docs/audits/2026-09-14-dyslipidemia-effective-reconciliation-live-verification.json`.
- Not done, deliberately: the sealed current publication `a707d13a…` still
  projects 第二節 (115.5.22更新), so `clauses[2.6.1]` remains the 108/2/1
  predecessor text and is shown as 上一版 beneath the effective announced version.
  Refreshing the current publication from the 115.8.21 chapter set is a separate
  current-publication load with its own parity gates, and the reader needs an
  explicit consolidated-state presentation before that load is activated. The
  remaining effects of the same notice (2.6.2, 2.6.3, reimbursed item changes)
  stay unprocessed as declared by `partial_event_projection`.

## 2026-07-30

- Copper 指出 2.6.1 雖已完成 deterministic 正規化，通用呈現仍讓醫師必須
  同時理解新舊給付軌、風險分層、數值門檻與健保碼品項集合；授權該一版本
  採 agentic specialized reader。Facebook 討論的反覆回饋包括「太複雜」、
  「看不懂」及無法判斷藥品走新制或舊制，因此問題被定位為認知路徑，而非
  來源文字或 parser 缺漏。
- 實作 v26 source-bound profile lane、rollback、JSON profile、generic
  loader 與契約測試；正式 PG migration、seal、activation 成功。Profile
  綁定 2.6.1 115/9/1 完整文字 SHA
  `7f371d56…0e57f` 與 exact diff fingerprint
  `7fae168e…e64de`，不能在下一版沿用。
- 開始將 profile 接入 Copper Panel read-only API 與付費網站專屬頁；官方
  完整條文、exact diff、公告附件逐字文字與完整合成逐字文字保持獨立，
  agent 解說不覆寫 canonical data。
- Copper Panel commit `9e9c8da8477e` 已 fast-forward 至 hmj、重啟並通過
  doctor；正式 announced API 回傳 `agentic_specialized` profile，且
  source version、完整條文 SHA 與 exact diff fingerprint 均和 PG 相符。
- 付費站 commit `6af928bb4004` 通過 146 項 access suite、dist audit 與
  Cloudflare 正式授權邊界驗證，部署為
  `69656742-b4cc-4bf9-9bf8-8d1a537f3a97`。登入瀏覽器驗證 2.6.1 專屬編排、
  收合完整條文、左右 exact diff、公告附件逐字附錄與完整合成條文附錄；
  390px 無橫向溢出。另以 2.6.3 驗證沒有 profile 時仍走通用頁。

## 2026-07-28

- Copper 指定健保署「最新版藥品給付規定內容（分章節）」
  `cp-7593-ad2a9-3397-1.html` 為唯一現行正典。方法學因此改為：
  canonical current text 只來自該頁明列的章節／附表 groups，ODT 作主要
  結構解析；最新整份檔只是 non-authoritative quality cross-check。
  先前 639 條 whole/chapter 比對的 606 相同／33 不同與 19 個 leafmost
  分類全部保留為 evidence，但不再阻擋現行條文發布或要求逐條選邊。
  新增 append-only PG authority-policy migration、rollback、公開 JSON
  receipt 與契約測試；頁面 update label 仍不得自動升格為法律生效日。
- 完成 worker contract／recovery v2 的 public implementation 與 private
  runtime hardening。worker 改為只看 source blocks，不再接觸 notice
  metadata；title、date、URL、文號與 stable identity 全由 controller
  獨立綁定。packet 超過結構預算時以可重播 `partition_required` 結束，
  model calls 為 0；general partitioner 仍明列未完成。
- 對兩筆 legacy `failed_terminal` 做 hash-bound recovery bridge：保留原始
  receipt、attempt JSONL、stdout/stderr、64-hex attempt identity、
  primary→fallback lineage、terminal transition／evidence，先收入 append-only
  legacy evidence tables，再允許 generation 2；不偽造 UUID worker-attempt
  rows，也不改寫舊 terminal evidence。
- additive recovery-v2 migration 已套入 live PostgreSQL；套用前後舊 queue
  21 列、transition 88 列、work-item attempts 61 列與 operational worker
  attempts 13 列的 row counts／fingerprints 均不變，canonical history schema
  仍不存在。兩筆 legacy receipts 已各自通過 idempotent admission，共形成
  2 列 legacy failure evidence 與 4 列 attempt evidence。
- 兩筆 generation 2 均由 deterministic preflight 判定
  `partition_required`，worker/model calls、execution jobs、candidate rows、
  source-bundle claims 與 recovery-route attempts 全為 0；沒有自動重試。
  同時修正 transition receipt fingerprint，使其綁定 work item、
  generation 與 transition ID，不再讓不同工作的同型結果碰撞。
- 新增 ODT nested-table document-order regression；修正外層段落在 nested
  table 之後卻被提前輸出的 XML traversal 錯誤。最新驗證為 70 項 legacy
  tests（1 skip）與 335 項 public tests（7 skip），另 private worker
  runtime 9 項與 schedule migration 3 項通過。
- 公開 PR 的 Linux CI 暴露 undeclared runtime dependency：Pillow 未安裝，
  使 image parser 與 cross-format preflight 在 import 階段失敗。
  `pyproject.toml` 現明列 Pillow 與 PostgreSQL loader 使用的
  `psycopg[binary]`，CI 先安裝 package 再測試；全新 virtualenv 已重跑
  70＋335 項 tests、manifest、SQLite 與 public-tree gates 全數通過。
- GPT Pro post-audit v2 以 `ACCEPT`、C/H/M/L=`0/0/1/2` 接受 R2 stage-only
  修復與 bounded activation sequence；未授權 canonical、release 或
  frontend。依 Low findings 再把 legacy attempt 固定標示為
  `sha256_hex_v1`／`immutable_worker_attempt_jsonl`，並將 verifier contract、
  reviewed code identity、output schema 與 canonical admission-payload hash
  持久化。唯一 Medium 是 live Claude model resolution 與 zero custom
  context 尚未由 non-source isolation canary 證明；它阻擋 official-source
  canary 與 repair-hold removal，但不阻擋 commit、additive migration、legacy
  admission 或零呼叫 `partition_required` 分類。
- 執行一次 592-byte synthetic、stdin-only primary Claude isolation
  canary；未讀官方來源、PG 或 corpus 作為 prompt。CLI capability/schema
  checks 通過，但程序 2.245 秒即 code 1、stdout 0 bytes，沒有成功
  inference，故 resolved model identity、event-level zero-tool／MCP／custom
  context 皆未證。另有 5 個 plugin-area 檔案在觀測窗內變動，可能來自
  safe-mode startup 或既存並行程序，不能宣稱 plugin activity 為零。
  收據明列 `routing-observation-incomplete`，repair hold 與
  official-source canary block 均維持。
- 修正第一次 canary 的 Draft 2020-12 transport incompatibility後，primary
  wrapper 改採 bounded FIFO、獨立 process group、前後 managed-settings
  attestation 與 Claude JSON envelope 驗證；精確檢查 resolved
  model／canonical model／provider tuple、token counters、terminal state、
  permission denials 與 server-tool counters。hostile descendants、signal、
  timeout、512 KiB envelope、128 KiB proposal 與 settings drift 都有
  fail-closed regression；獨立 re-review 最終 C/H/M 為 0。
- 第二次 534-byte synthetic、stdin-only canary 在 13.028 秒成功。
  `sonnet` alias 實際解析為 first-party `claude-sonnet-5`；另有明列的
  first-party `claude-haiku-4-5-20251001` auxiliary。web search/fetch 與
  permission denials 都是 0，沒有官方來源、corpus 或 PG prompt/input，
  結束後沒有 isolated orphan 或 runtime dir。故只授權下一個
  cefiderocol stage-only official-source canary；repair hold、canonical
  promotion、release 與 frontend 仍不授權。成功 receipt 另存，不覆寫
  第一次失敗 receipt。
- 依 Copper 指認的官方入口重新核對
  `https://info.nhi.gov.tw/INAE3000/INAE3000S01`。以一列、只讀 current
  query 驗證其 `POST /api/INAE3000/INAE3000S01/SQL0001`，官方回報
  14,066 筆現行品項，回應 schema 仍含品項代碼、ATC、
  `PAY_CODE_LIST`、`pdfList` 與價格有效起迄。新增 hash-bound observation
  receipt，並明確區分每週 INAE freshness 與每月 IODE immutable baseline。
  這也確認既有 ATC linkage 的官方 direct evidence 是
  `品項→ATC` 與 `品項→給付規定 reference`；`條文→ATC` 只能由已解析到
  stable rule 的 supporting product rows 推導並揭露 support count。
- 重審最早五個 history closure canary。四份官方 ODT 對五個條文均明載
  `自…生效`，舊／新 comparison cells 完整，且五個新文字 hash 均等於
  2026 whole/chapter endpoint。故 source-local date role 已定位 5/5；
  但這些 observations 尚未收入 PG event/effect ledger，stable identity、
  direct predecessor、pre/post release anchors、governed ODT verifier
  與 cumulative replay 仍缺，legal closure delta 維持 0，完整性 scoreboard
  維持 0/1,548。

## 2026-07-26

- 完成官方頁、舊資料庫、既有下載器與來源持有量盤點。
- GPT Pro 接受 evidence-first rebuild architecture；舊 runtime snapshots
  不得直接升格為法律歷史。
- 決定分離 source-occurrence stage、canonical history 與 reader projection。

## 2026-07-27

- Copper 補充既有 ATC linkage 原始入口是健保署 INAE3000。重新核對官方
  current lookup、IODE catalog/resource、既有 PostgreSQL 與 Copper Panel
  查詢路徑，確認品項→ATC 與品項→給付章節是官方 direct assertions；
  條文→ATC 則只能是有 supporting product rows 的 derived projection。
- 實抓 IODE `A21030000I-E41001-001`：96,799,113 bytes、224,455 data
  rows、45,124 distinct drug codes、2,244 ATC codes、95,703 rows with
  rule section、95,520 rows with exact rule URL；raw SHA-256
  `5abfec9bd0afb74f13cabca3402c2d6a0329b3436dd206f9dea83288a8b1d4a2`。
- legacy runtime PostgreSQL 稽核為 45,129 `nhi_drugs`、7,498
  INAE item-rule links（508 未解析 article）、2,025 article-ATC mappings
  （1,708 automatic、317 curated）。IODE normalized formulary 比同日官方
  CSV 多 148 列，證明 current upsert 表不能替代 immutable snapshot。
- 新增 content-addressed NHI drug-linkage fetcher與 exact-header／zero-row
  fail-closed tests；PostgreSQL／SQLite logical schema 同步加入
  `linkage_import_run`、`nhi_drug_item_observation`、
  `nhi_drug_rule_reference`，SQLite schema version 升至 3。實跑 fetcher
  重現同一 raw SHA 與全部 aggregate counts。
- 本輪全套驗證：70 legacy tests（1 skip）、313 public tests
  （307 passed、6 skip；含真實 PostgreSQL linkage transaction test）、
  public-tree、compileall、SQLite integrity／foreign-key 與 whitespace
  gates 均通過。
- Corpus registrar manifest v1.2 套用後，再加一層完整 `pg_proc`
  signature hardening；凍結的 v1.2 forward SHA-256 維持
  `68ce1c7177ccaa5dd21c468bf2f6781bdcabdf8205843cb9312edc3dbf9157cd`，
  additive hardening forward 為
  `998e0c6e24ead4caeb41bf6889567860c9f57c9d683ace87b007767b8d44fbc5`。
  獨立 disposable PostgreSQL 審查通過後才套用，live 再核對 body、
  `p_payload`、defaults／SETOF／variadic／modes、SECURITY DEFINER、
  search path、owner 與 exact capability ACL。
- 最新 stage-only update item 已完成官方附件取得與 corpus registration，
  但 primary／fallback 都在來源候選解析 timeout，故以 durable failure
  receipt 結束為 `failed_terminal`，沒有 canonical promotion。Fresh
  read-only check 為 21 work items、8/8 proposals `needs_review`、6,366
  annotations 仍全數 unresolved、canonical history schema 仍不存在。
- 完成 14 份歷史 ODT 的結構解析與 source-occurrence extraction。
- 獨立驗證 69 項測試、9,303／9,303 artifact/block round trip、封存後 DML
  guard、bounded rollback 與 idempotent replay。
- 最終 disposition 為 `ACCEPT_STAGE_ONLY`；法律日期、身分、重播、diff 與
  reader model 保持 blocked。
- Copper 指示建立獨立 project repo，改為 public，定位為公共資料工程。
- 新 repo 將 workflow、raw data、update、ATC／ICD-11 linkage、資料庫結構與
  SQLite portability 列為核心交付。
- 實測 14 份 ODT 合計 49,709,507 bytes，最大單檔 8,164,050 bytes；純文字
  5,902,629 bytes。決定 normalized data 進 Git、官方 binaries 與 SQLite
  snapshots 進 GitHub Releases。
- 公開移植時移除資料庫 host/user 預設值，要求 `--dsn` 或
  `NHI_RULE_HISTORY_DSN`；因此 repo code 的 loader 版號升至 1.0.4，既有
  sealed run 的 provenance 仍如實保留為 1.0.3。
- 將 Grok pilot 與獨立審查所得的失敗模式整理為
  `docs/agentic-lessons.md`，並確認現行 parser/loader 已有相對應回歸測試。
- 公開 repo 驗證通過：70 項 tests（1 項環境性 skip）、14 個 raw checksum、
  SQLite schema/builder integrity，以及 PostgreSQL logical schema 的
  transaction apply/rollback。
- 發布 `raw-odt-v1`：14 個 ODT 與 manifest。GitHub 將中文檔名正規化，
  因此 manifest 同時保存官方 `filename` 與實際 `release_asset_name`；
  14/14 的下載檔名、byte length 與 SHA-256 parity 通過。
- GPT Pro 以 C+ bounded dual-track 補完方法學：v1 凍結；v2 僅自動化
  acquisition/raw/structural，event/effect、legal dates、identity、replay、
  diff 與 frontend cutover 保持 blocked。
- 實作 v2 source plan 與 MOHW FINT adapter。第一次 live run 完成 366 detail、
  1,353 attachments 與 1,719/1,719 raw fetch，但第二次獨立 enumeration
  發現 344 個 resource IDs 不一致。
- 根因為 FINT RowNo 在兩輪相同 query 間重排。resource identity 改為正式
  發文字號與 canonical PFID URL；corrected A/B 兩輪 1,719-key set 完全一致，
  key-set SHA-256 為
  `a9cef7abddcc7c2301363957bbc054259a0cb7f6dac6d8d52c5c4064b54496a7`。
  舊 sealed run `43ecabc6…` 保留 immutable audit evidence，不作 release input。
- Corrected acquisition run `51189ce2-ce51-461c-bd96-c59a526f6065`
  取得 1,712 unique artifacts／85,642,128 bytes，0 issues；PG sealed
  fingerprint `49d42031a5402ebd11efece60196804a654fc1d218ce41f82d2000de0702ed2e`。
- generic ODT parser 用 magic-first 避免官方錯誤 `text/html` header，並補上
  真實 2023 ODT 的 `text:list-header`。360 ODT resources／358 unique bytes
  全部達成 structural text coverage。
- Structural run `d60dcfb2-2bd1-4c3e-8baf-5ad998b01f54` 產生 31,377 blocks、
  1,228 occurrence candidates、547 nonblocking issues、0 blocking issues；
  PG sealed fingerprint
  `6ff571a5551753dbb94483675b43c6d89bf6e6baadc7a3deaa4d3109414cc2d2`。
- v1 八表 empirical export 通過 JSONL/SQLite typed parity；logical digest
  `eff96dccb7c7f1bcfffeaebe5c499fed6a0b225e49512ff8fcebf26dfaaaecd3`，
  SQLite 1,102,200,832 bytes。v1 release assets 準備完成、未發布。
- v2 raw tar.zst（67,161,191 bytes）與三份 structural JSONL.zst 準備完成；
  decompressed checksum 全數通過，狀態為
  `prepared_partial_evidence_bundle_not_published`。v2 SQLite 尚未完成，
  所以不得稱 portable dataset release-ready。
- GPT Pro 事後審查要求把 corrected/superseded run、resource-key collision、
  source-plan/capture window 與 PG sealed fingerprints 變成 machine-readable
  gate。新增 `release-eligibility.json` 並令 `release-v2` fail closed；corrected
  run 可進 bounded evidence bundle，RowNo 版 run 永久排除。
- 修正後全套驗證為 70 項 legacy tests（1 skip）＋25 項 v2/package/PG/export
  tests，另通過 public-tree、JSON/YAML、manifest、SQLite schema、compileall、
  zstd 與 whitespace gates。
- 同一 GPT Pro 對話複審後最終 disposition 為
  `PRO_FINAL=ACCEPT_COMMIT_PUSH`；完整回應 SHA-256
  `350f4ded0e53b550f4689acc1d3051deffa9ada999f5e70a724bb32d48ddb42c`。
  此 gate 只允許 branch commit/push/draft PR，不授權任何 release asset。
- 核對既有 `tw_drug.rule_chapters` 後，確認 `chapter_id = 0` 是本專案排序
  編碼，官方 source designation 是「通則」。方法學與 reader contract
  改為保存 `source_designation_raw=通則`、
  `navigation_code=chapter:00`、`code_origin=project_assigned`，不得把它
  顯示成官方「第 0 章」。
- 完成 legacy per-clause date-annotation audit：1,548 條 current articles、
  3,691 version rows；78 rows 無 effective date、3,112 rows 無
  source publication、84 組 rule/date duplicate、1,332 條在不同日期保存
  相同全文。980 條 current text 有日期註記，但 980/980 與 legacy version
  date set 不一致。
- Gilteritinib 反例證明日期只能當 completeness checksum：現行文字有
  2023-06-01、2024-06-01，舊 version rows 卻缺 2024 完整快照，另多出兩筆
  2026 載入日的相同全文。
- PostgreSQL 與 portable SQLite logical schema 新增
  `rule_navigation_assignment`、`source_date_annotation`、
  `source_date_annotation_effect`、`rule_history_coverage`。完成狀態只有在
  annotations 全解析、transitions 全驗證、direct edges 齊全、沒有 gap、
  source universe closed 且 cumulative anchor parity 通過時才可寫入。
- 程式化抽取 legacy current text 的 6,366 個 exact slash-triplet candidates，保存
  Unicode offsets、原樣字串、hash 與 source identity；1,548 條 coverage
  rows fresh-connection replay 通過。6,366/6,366 仍為 `unresolved_event`，
  因此只形成 gap inventory。
- Fresh-connection SQL 再核對 6,360 個有效日期 candidate：共有 323 個
  distinct dates，從 1996-01-01 到 2026-07-01；日期 denominator 已明確，
  但同日公告歧義與舊全文 snapshot 仍須另解。
- 連續更新 corpus bundle 升至 manifest 1.1：不再假設只有一份 ODT／PDF，
  而是依公告順序保存每一份 declared attachment，從所有 ODT 產生
  source blocks。cabazitaxel 的 PDF、ODS、PDF、ODT 四附件已在真實 corpus
  與政府文件目錄逐檔驗證。
- 私有 PostgreSQL registrar 升至 v2 並保持 function-only least privilege；
  真實登錄 receipt 將 7 個已驗證檔案分成 5 個 catalogue-registered source
  files 與 2 個 verified-only corpus metadata files。
- PostgreSQL-registered stage-only recurring lane 已通過真實 scheduled poll
  與帶工作的 scheduled proposal fire。cabazitaxel 的 primary contract
  failure，以及 carboplatin／pemetrexed／免疫檢查點抑制劑公告的 primary
  timeout，均只觸發一次 hm4 Codex fallback；兩者皆產生可稽核候選並停在
  `needs_review`，沒有 canonical write。
- scheduled repair 實測另發現 stale claim 未在 repair hold 結束時清除；
  schedule migration 已改為只在非 `claimed`／`in_progress` 狀態清除
  stale lease 欄位並移除 repair-hold marker，重新實火通過。
- 新增 fail-closed event-resolution stage 的 omitted-text gate：官方 effect
  若省略文字或含多條 ambiguity，即使日期相同也不能成為 resolved
  candidate。live migration 重播後，將 annotation run
  `cca6580b-bc23-5b6b-a65b-69ffb1397a09` 的 6,366 個 markers 與 5 個
  2026-08-01 effect 比對並 sealed run
  `8c720061-fce5-54cb-8604-3a1080e790e9`；結果 6,360 no-match、6 invalid、
  0 resolved、0 canonical writes，fresh-connection fingerprint 通過。
- 實作 NHI current whole／chapter deterministic adapters 與
  Cloudflare-compatible ephemeral-cookie transport。正式 CLI A/B 兩輪都列出
  268 resources，resource-key SHA-256
  `ce67b046d91e82bd4248522f4c50fec675c08c43334843b1226592d481b51d05`；
  266 個附件實抓為 267 unique artifacts／57,999,120 bytes，0 issues。
  acquisition run `06fbf976-fa8c-4f7a-b682-c3e94f9bf23e` 與 92/92 ODT
  structural run `baae912e-8d5f-46b0-9efd-77cf4d567428` 都在 live PG sealed；
  後者有 44,504 blocks、1,322 occurrence candidates、0 blocking issues。
- 對 sealed current-anchor occurrence candidates 執行保守 whole／chapter
  header multiset preflight：整份 662、分章 660、matched 655、whole-only
  7、split-only 5。正規化只做 NFKC、空白及條號末端標點；完整條文 body
  尚未比較，因此將 gate 記為
  `occurrence_mismatch_detected_full_clause_parity_open`，沒有把 preflight
  誇稱為逐條全文 parity。
- 進一步以 sealed structural blocks 完整重建現行整份／分章各 639 條；
  驗證 source membership、locator/hash、連續結構順序並保留 table/list
  blocks 後，606 條相同、33 條不同、0 reconstruction blocker。將 gate
  更新為 `full_clause_parity_failed_33_discrepancies_open`；這是官方兩個
  current surfaces 的真實差異。33 個 mismatch 中 19 個是 leafmost，
  其餘為階層傳播；不選邊、不寫 canonical anchor。
- 將 19 個 leafmost mismatches 逐一做 exact character diff：6 個含版本／
  日期實質差異、6 個是可見 list marker 遺失、6 個只有標點、1 個是分章檔
  尾端補充表被現有 subtree boundary 掛到最後一條。特別是 `8.2.16`
  的分章檔已含 115/8/1 future-effective 文字，不能在 2026-07-27 提前
  升為 current。這項分類只縮小裁決範圍，不選 canonical side。
- 新增 1996–2020 FINT historical exact-phrase source plan，並修正空的
  `dat04` 結果表被誤判為一筆 record 的 bug。A/B 兩輪各列出 942 detail、
  1,178 attachments、2,120 resources，key set 完全一致；1996–1998
  為 0 rows。
- 第一個 raw run 發現 13 份 GIF/JPEG/TIFF 掃描附件被官方
  `text/html` header 誤導。新增 image magic-byte detection 後重建
  corrected raw run `c94220d4-3d06-4b05-8047-f833e41eebc1`：
  2,120 artifacts、91,694,925 bytes、0 issues；240/240 ODT 再解析為
  13,995 blocks／676 occurrences。Corrected acquisition/structural runs
  均已 live PG sealed，舊 run 只留 audit evidence。
- 將上述 1999–2020 bounded exact-phrase 集合依正式文號 materialize 為
  942 個 source-local notice bundles；每個 bundle 綁定 detail 與全部 child
  attachments。合計 1,178 attachments、2,120 resources、91,694,925 bytes
  全部 offline verify，第二次執行 byte-identical replay。此層容許
  PDF-only、image-only、OLE、ODS、多附件與零附件公告，不因缺 ODT 而把
  公告誤判為「沒有修正」。batch fingerprint 為
  `0d38ab99acd58e7f6cf87dd1745cc839df2a6051935a1b834db44205ed5127bc`；
  仍不推論生效日、stable identity 或逐條文歷史完整性。
- 從已準備且 checksum 通過的 post-109 raw evidence bundle 重建原 acquisition
  layout，再依同一規格完成 366/366 source-local notice bundles：1,353
  attachments、1,719 resources 全部 offline verify，第二次執行亦為
  byte-identical replay。原始 acquisition 的 1,712 unique artifacts 為
  85,642,128 bytes；source-local bundles 因不同公文可引用相同 bytes，
  materialized byte occurrences 合計 86,038,585。source plan 另以
  `sources/source-plan-post109-exact-phrase.json` 封存原始 hash，避免後來
  current-anchor adapters 改動同名 working plan 而破壞 provenance。
- 將 sealed annotation stage 與 sealed 1999–2020 historical ODT stage 做
  唯讀 marker candidate preflight：6,360 個有效 marker 聚合成 3,080 個
  條文×日期組合；1,897 組（61.59%）在 240 ODT 找到同日期。3,010 組
  正式數字條號中，826 組（27.44%）在同一 artifact 找到日期與 exact
  條號；70 組 `0.x` 通則導航碼明列為不適用官方條號判定。6 個 legacy 與
  3 個 ODT invalid date 均保留 exact locator。14,518-row ledger SHA-256
  `82f1519591c9e8d07be0c7abf8e1760b0886f0721d4d9fb1e5423fbd632dca45`。
  此結果只做候選排序，未寫 PG、未解析 event/effect，逐條文完整性仍否。
- 將上述 preflight 補成 file-based public CLI；replay 必須顯式提供 sealed
  annotation snapshot、兩份 receipts、historical raw 與 structural dirs，
  先原子化寫 exact-locator ledger，再寫與 ledger hash 綁定的 compact
  report。CLI 本身不連 PG，也不具 canonical write path。
- 新增 hash-bound PDF typed extraction lane，historical bounded run 的
  431/431 artifacts 均成功產生 page／flow／block／line／word text 與
  Poppler bbox locators，共 845 頁、58,981 words、0 blocking failures；
  7 個 zero-word pages 逐頁保留 resource ID／source label 並標為
  `needs_ocr_or_visual_review`。同一 lane 也驗證 post-109 的 666/666
  unique PDF artifacts（669 resource bindings、1,666 頁、131,290 words、
  9 zero-word pages）。這是來源擷取，不解析 table semantics 或法律事件。
- 新增 sealed-denominator ODS typed extraction lane：147/147 artifacts、
  179 sheets、950 physical rows、6,521 physical cells 全部解析，0
  unsupported cells，第二次重跑三個 stage files byte-identical。因官方
  ODS 用 repeat 表示約 1.431 兆 logical cells，parser 保存 logical
  row/cell ranges、repeat、span、formula、type/value 與 XML fingerprints，
  不做展開；1,345 physical zero-payload cells 也保留 exact locator。未寫
  PG，未解析日期或法律事件。
- 新增 historical image render/OCR lane：13/13 artifacts（9 JPEG、3 GIF、
  1 TIFF）全數綁定 sealed raw/resource locators，render 44,910,005 pixels；
  Tesseract 5.5.2、`chi_tra+eng` models 與 `(deny network*)` sandbox 全部
  hash-bound。13/13 OCR candidates 非空、共 11,959 characters，兩輪 17
  outputs byte-identical；但 human-verified 仍為 0，13/13 明列 visual review，
  不把 OCR 當官方文字或法律事件。
- 新增 historical OLE typed extraction lane：347/347 CFB artifacts
  （328 Word、19 Excel）全數完成 2,153-stream inventory；325 份 Word 與
  19 份 Excel 取得 typed output，共 28,649 paragraphs、515 tables、
  11,658 Word cells、21 Excel sheets、511 Excel cells。另 3 份 Word 共
  5 頁經 renderer 定位與目視確認為 image-only 內容，明列
  `needs_image_ocr_or_visual_review`。parser／tool／sandbox／stream／row
  receipts 均 hash-bound，未寫 PG、未推論法律事件。
- 2026-07-27T10:50:24Z 直接對 live PostgreSQL 做 read-only state check：
  6,366 annotations 全數 unresolved、6,366 resolution outcomes 中 0
  resolved candidates；update queue 為 acquired 1、ignored 8、selected 5、
  staged-needs-review 7，7 proposals 全數 needs-review，canonical schema
  不存在。結果封存於
  `docs/audits/2026-07-27-live-stage-status-observation.json`。
- 將同一 live check 程式化為
  `database/queries/history-completeness-status.sql`，以 `BEGIN
  TRANSACTION READ ONLY` 與 schema-existence branches 產生 unaligned
  JSON rows；對真實庫重跑得到相同的 6,366 unresolved／0 resolved／7
  needs-review／canonical absent，且 transaction 正常 `COMMIT`。
- 完成 NHI listing detail expansion：兩次獨立取得 858/858 detail HTML，
  雖因瀏覽計數與 Cloudflare challenge 欄位使 858/858 raw hashes 不同，
  兩輪 stable detail／attachment projections 完全相同，各得 2,400 個
  attachment occurrences／URLs 與 5 個零附件頁。每一 sealed input 皆可
  byte-identical 離線重播；另 materialize 2,400-resource 的 fresh fetch
  run，未改寫上游 raw 或 expansion stage。
- 依 cross-pass 完全相同的 2,400 canonical attachment URLs 建立 fresh
  acquisition run；2,400/2,400 network fetch 成功，形成 2,396 unique
  artifacts、476,139,573 bytes、0 issues。offline `verify_raw` 通過後，
  以 UUID run `56416cad-5760-5301-9724-846338b9b8b2` sealed 到
  `tw_drug_history_acq_stage`，fresh-connection counts／row fingerprints
  全部一致；這是 append-only acquisition evidence，不是 canonical history。
- 第三次 canonical promotion 獨立 disposable-PG 複審確認第二輪三個 High
  adversaries 已關閉，但新增 1 個 High：stored MIME 仍可讓真實 PDF bytes
  偽裝成 `application/octet-stream`，規避 ODT/PDF inventory contract。
  Live apply 繼續封鎖，轉交 byte-derived detector receipt 與 Medium temporal
  contract 修補後再重審。
- 釐清第一輪 980 條與 exact-marker stage 983 條的表面矛盾：在同一
  sealed PG rows 中，窄 regex 確為 980；另三條只有 `99/2 /1` 或
  `93/8 /1`，因來源保留第二個斜線前空白而被 expanded parser 正確納入。
  公開逐條 receipt 固定 raw extraction 分母為 983 條／6,366 occurrences。
- 修正 NHI `lp-3258` listing adapter 的 live selector 與分頁 contract：
  實際為 `section.list > table.rwdTable`、`section.pagination` 與
  `lp-3258-1.html?pi=N&ps=20`；六欄中發文、刊登、期限是三個不同日期，
  刊登期限允許官方現有的一筆空值。兩輪未篩關鍵字 enumeration 各取得
  43 pages／858 rows，resources JSONL byte-identical，resource-key set
  SHA-256 `e9c5d3a74f8595b67da35b6f47eb3fb71f2f14de20f65072c5e5f6cccadceb44`。
  這只關閉 listing index；details／attachments 尚未全抓。
- 完成 NHI listing/detail 與 FINT post-109 exact-phrase 的 grouped
  source-surface reconciliation。NHI 858 rows 形成 847 個正規化文號鍵，
  FINT 366 rows 形成 365 鍵；交集 217、NHI-only 630、FINT-only 148、
  union 995。另保留 7 個 collision keys，明確標記 one-to-one join
  不安全。兩次 NHI raw HTML 雖全因 volatile fields 而 hash 不同，parsed
  metadata projection 完全一致；本步只建立 discrepancy inventory，
  不裁決 relevance、法律生效日或 source-universe closure。
- 完成 historical marker 的跨格式 candidate preflight。以 sealed legacy
  annotations 及已驗證 ODT／PDF／OLE／ODS／image extraction stages 兩次
  重播，輸出完全一致。3,080 個條文×日期中，原生 typed text 找到 2,034
  個同日期候選（較 ODT-only +137）；3,010 個正式條號×日期中，同一
  artifact 的 joint candidates 為 909（+83）。OCR 另列且
  authoritative observations 為 0。未寫 PG、未解析 event/effect，
  有效日期的正式 resolution 仍為 0/6,360；6 個非日期劑量另行終結。
- 2026-07-27T12:07:50Z 再從 hmj `vault_main` 執行擴充後的 read-only
  completeness query：immutable raw stage 為 6,366/6,366 annotations
  unresolved；resolution outcomes 是 6,360 no-match、6 invalid、0
  resolved candidates，7/7 proposals needs-review，canonical schema
  仍不存在。新的 append-only observation receipt 與 query hash 已保存；
  本次沒有 PG write。
- 2026-07-27T13:01:41Z 對同一 live PostgreSQL 再執行一次相同 query；
  結果未變：6,360 個有效日期仍全數 `no_match`，6 個非日期劑量為
  `invalid`，0 resolved、7/7 proposals needs-review、canonical schema
  absent。append-only receipt 為
  `docs/audits/2026-07-27-live-stage-status-observation-3.json`；本次同樣只有
  `READ ONLY` transaction。
- 逐筆讀取上述 6 個 invalid candidates 的 exact context、offset、annotation
  ID 與 source hash；全數是 Trelegy Ellipta `92/55/22` 或
  `184/55/22 mcg` 劑量，不是日期。故 6,366 保留為 raw slash-triplet
  extraction denominator，日期／公告解析分母校正為 6,360；六筆以
  `non_date_dosage_strength` 終結，另存 machine-readable adjudication
  receipt。此為唯讀裁決，沒有改寫 append-only PG stage。
- 新增 candidate-only artifact→official-document preflight。它合併 ODT
  same-artifact evidence 與 PDF／OLE／ODS native joint artifacts，再以
  sealed historical `resource_artifact_link` 和 discovered resource
  provenance 回溯正式文號。909/909 joint pairs 均有候選：490 unique、
  419 ambiguous（2–11），共 282 distinct document numbers、0 unmapped；
  exact 909-row ledger 第二次重播 byte-identical。唯一候選仍不推論
  effective date、amendment effect、stable identity 或 predecessor。
- 第五次獨立 disposable-PG promotion 複核在 38/38 作者測試全綠後仍找到
  1 個 High：一個只有 90 bytes、Python `zipfile` 判為 `BadZipFile` 的假
  ZIP，因同時帶 `PK` magic 與 ODT mimetype 字串，被 detector 與 reviewer
  一致誤認為 ODT，最後 promotion 成功且產生 receipt。Role/session
  separation、missing/replaced review、ROC0 與 A→B→C 均通過，但 local
  gate 維持 BLOCKED；修正必須驗證 ZIP central directory 與 ODF 必要
  entries，而非只找 byte substring。
- 第六次獨立 disposable-PG promotion 複核在 39/39 作者測試與外層 ODF
  結構驗證通過後，又用 CRC 已損壞的 deflated `content.xml` 找到 1 個
  High：兩個 SQL classifier 仍接受，promotion 仍產生 canonical receipt。
  因 PostgreSQL 內沒有可獨立驗證全部 ODF payload 的 zlib／XML oracle，
  最小修補改為所有 release-linked ODT/ODS 一律 observation-only；合法
  stored ODT、deflated ODT、Bad-CRC ODT 與 stored ODS 都固定
  `promotion_eligible=false`、exact external-verifier blocker、receipt=0。
  非 archive 正向測試改用最小 `pdf_verified` policy；40/40 專項與 268
  public tests 通過（6 skip）。本輪只改未套用 migration／fixtures，未寫
  live PG；新的獨立重審仍在進行。
- 第七次獨立重審確認上述 Bad-CRC ODT 已無 canonical side effect，但找到
  新 High：只有 `%PDF-` 開頭、欠缺 PDF version、xref、trailer、catalog、
  pages tree 與 EOF 的 51-byte 假檔，仍被兩個 SQL classifier 接受並成功
  promotion。修補後所有 PDF 也固定 `pdf_integrity_verified=false`、
  `promotion_eligible=false`，以
  `blocked_pending_external_pdf_integrity_verifier` 在第一筆 canonical
  write 前阻擋。三個 format policy 現在全無正向 lane；合法 PDF 與 exact
  51-byte adversary 都 receipt=0。42/42 專項與 270 public tests 通過
  （6 skip），live 仍未套用；新的獨立重審正在進行。
- 第八次獨立 disposable-PG review 重播 exact 51-byte 假 PDF、三個
  format policy、Bad-CRC ODT、角色分離、ROC 0 與 multi-event staging；
  42/42 full 與 12/12 bounded checks 通過，三個 policy 的 canonical
  receipt 都是 0。C/H/M/L 為 0/0/1/2；唯一 Medium 是「目前沒有任何
  canonical promotion 正向 lane」，這正是刻意的 fail-closed boundary，
  不能宣稱 promotion operational。Local Critical／High gate 已清，可進
  GPT Pro bounded architecture audit；live apply 仍封鎖。
- 以官方 in-app Browser 將 exact public fact-locked packet 送至既有 GPT
  Pro Agentic Workflow 對話。Prompt source SHA-256
  `5adc2cfee7f598a5bfc6d2010216f3f102e094b52ec5e4a3521b4e3a67ff47a3`，
  UI-normalized text SHA-256
  `f133001f2f2ef55cfe3899c744ce28040577259469736e58ce344662d76b620b`，
  audited-state fingerprint
  `01ca0e0ccd10483744c830e025adb4441f8591ea8c9f2459e16b9c3b036dd29e`。
  Pro 回覆 `PRO_METHOD_AUDIT=ACCEPT`、C/H/M/L 0/0/1/2，同時維持
  legal history incomplete、live apply blocked、publication unauthorized。
  Exact response UTF-8 SHA-256
  `d523b809fcd4d76e36beb6e47c22bfd88e02e00c1719f557f7bf47080ae2cfc9`
  已以 deterministic gzip＋base64 封存，prompt、receipt、summary 與完整
  response provenance 均在 `docs/audits/`。
- Pro 的兩個 Low 已直接形成 public wording regressions：reader contract
  的 API example 明列 `通則`／`chapter:00`／`project_assigned` 且禁止
  `official_chapter_number` 語意；methodology 要求所有公開 coverage
  numerator 同時攜帶 denominator、population definition、exclusions、
  claim limit 與 evidence receipt。這些是 accepted packet 的保守文字補強，
  未開啟 promotion、未改 source counts、未寫 live PG。
- Post-audit Low remediation 後重跑完整 suite：70 項 legacy tests 通過
  （1 skip），271 項 public tests 通過（6 skip）。
- 將 3,080 個條文×日期 pair 全數程式化為一對一、可續跑、hash-bound
  source-review work units。四條 priority lanes 為 490 unique-document、
  419 ambiguous-document、1,125 native-date/no-joint-document、1,046
  marker/no-native-date-match，合計精確為 3,080。Queue 9,547,157 bytes，
  SHA-256
  `947dfd5a8ddbf29633ee9b7b0d945bd17b23f06c90f6a1e60c1af3a9ae606c57`；
  每列明列 event、date role、stable identity、前後 exact text、direct
  adjacency 與 anchor replay 必要回傳，且禁止模型直接 canonical write。
- 修正 continuous updater 兩個真實邊界案例：NHI 文號缺尾端「號」時保存
  raw value 並依版本化規則補成 normalized value；延遲 backlog 的 source
  observation 不再被硬塞進六小時 worker lease。Worker source packet／run
  receipt 現在綁定 exact manifest 與 attempts ledger SHA-256；resource
  observation ≤ manifest seal ≤ earliest worker start，exact 六小時可接受。
  URL predecessor 改由 PG chronological view 依
  `(observed_at,url_observation_id)` 重算，append-time 欄位不再宣稱前後關係。
  隔離 PostgreSQL 已通過 base→patch→idempotent patch、live load/replay、
  delayed t2→t1 chronology、post-worker rejection 與 rollback；完整 suite
  為 70 legacy（1 skip）及 283 public（6 skip）。尚未套用 live migration。
- 2026-07-28 執行第一筆 exact-target official-source canary，work item
  `cf546edf-7979-5ef8-8dec-7c80e538cd59`（cefiderocol/Fetroja）。來源取得
  成功並封存 6 resources／4 attachments；source bundle ID 為
  `4664185ecf5a642776ebe7985f18be516b5910b0d9a71f1a3717c352ae669a44`，
  fingerprint 為
  `fa5a2c9410735374947a50c56afd992ff9fb5641a03eb8a6611ca633f1fc55ae`。
  queue 由 `selected` 進到 `acquired` 後，在 corpus metadata parsing
  fail closed，沒有呼叫 Claude 或 fallback，也沒有寫 proposal／canonical
  history。根因有二：正式文號 cell 是 `健保審字第1150055418號。`；
  `公告事項` 有兩段，第二段才是 cefiderocol 給付規定修訂，但舊 extractor
  只讀第一段。
- 對上述正式 bundle 建立 additive corpus manifest v1.3：v1.2 與
  normalization rule 1.0.0 保持凍結，v1.3 才使用 rule 1.1.0，依固定
  whitespace → 恰一個末尾 U+3002 → 缺 `號` 的順序正規化，同時保存
  exact raw value、reason 與兩段公告。真實 bundle replay 產生
  `gov_健保審字第1150055418號`、8 files、4 attachments，raw hash
  與 manifest 相符。負例涵蓋雙句號、ASCII dot、內嵌／前綴句號與尾註。
  v1.3 parser 失敗時只允許凍結的 v1.2 extractor 定位並驗證既有
  v1.0–v1.2 bundle；沒有既有 target 時仍回傳原始 v1.3 錯誤，不能以
  legacy 語意建立新資料。真實 U+2003 boundary fixture 已驗證舊 bundle
  byte-identical replay，ignored HTML region 內 self-closing 與一般 void
  tag 亦不再破壞 parser depth。獨立 review 再發現 raw 與 manifest hashes
  可協同竄改、manifest symlink 仍會被跟隨；replay 現改由 sealed source
  依 v1.0–v1.3 各自凍結的 renderer 重建 raw 並要求 byte-identical，
  v1.0 ODT／PDF 也綁回 source artifact，target／manifest／payload symlink
  全部拒絕。
  v1.0／v1.1 manifest 與 raw 的 `reference_number` 維持 raw source
  semantics，只有 v1.2／v1.3 才使用 normalized value；合法內部空白的
  v1.1 regression replay 已通過。
  公開完整 suite 為 70 legacy（1 skip）、348 public（7 skip），
  public-tree 與 SQLite smoke 通過；私有 v1.2/v1.3 registrar、forward/
  rollback migration 與 worker runtime 專項測試亦通過。獨立最終
  re-review 為 `SHIP`、C/H/M/L=`0/0/0/0`。live v1.3
  migration 已套用，function hash 為
  `bfaebc312527a2fea2dfe50ceb4698b733fed9d2eb493c6d38302d602a0f9057`；
  live corpus registration 建立
  `gov_健保審字第1150055418號` 的 PG progress 與一筆 active audit。
  proposal suitability gate 觀察到 `10.3`、`10.3.8` 兩個候選而以
  `MULTI_RULE_DOCUMENT` 安全停在 `partition_required`，worker calls、
  worker attempts、candidate 與 canonical writes 全為 0。獨立
  post-canary audit C/H/M/L=`0/0/1/0`，准予解除窄義 parser/runtime
  repair hold；Medium hierarchy-aware partitioner gap、source-universe
  hold 與 legal-history completeness hold 均保留。此次未執行模型，
  不評價 Claude 或 Grok 能力。
- 新增 hierarchy-aware suitability v2，並把 suitability schema 納入
  worker job fingerprint（domain v4）。只有唯一 maximal leaf、所有其他
  designation 都是 dot-boundary 祖先、leaf 位於 top-level comparison
  row，且祖先沒有獨立 comparison row 時才 collapse；平行 leaves 或
  祖先獨立成列仍回到 `partition_required`。原封存 cefiderocol packet
  的唯讀 preflight 現得到 effective designation `10.3.8`、
  decision=`suitable`、reason codes 空；新 fingerprint
  `5cece6ef62529dac09e3aab23747de035daab185512e58e0aac6f9fdb090b2ea`
  與舊 terminal receipt 不同。獨立 review `SHIP`、
  C/H/M/L=`0/0/0/2`，兩個 Low 測試保護缺口已修補；10/10 focused tests
  與完整 350 public（343 passed、7 skip）、70 legacy（1 skip）、
  public-tree、SQLite 均通過。舊 terminal row／receipt 未改寫，尚未建立
  recovery generation 或呼叫 worker，因此模型能力仍未評估；一般
  multi-rule partition、source-universe 與 legal-history completeness
  仍是 open holds。
- 2026-07-28T04:36:17+08:00 以 fresh read-only PG query 核對：21 個
  update work items 為 2 `failed_terminal`、8 `ignored_non_rule`、2
  `partition_required`、9 `staged_needs_review`；9/9 proposals 均為
  `needs_review`。cefiderocol 尚無 `work_generation` row，canonical
  legal-history schema 仍不存在。

## 2026-07-28 — `通則` PG-first reader template

- Copper 明確修正資料邊界：PostgreSQL 是條文、日期角色、版本關係與 diff
  註記的唯一可寫 authority；JSONL 是 GitHub 公開交換媒介，SQLite 是供
  沒有 PostgreSQL 的使用者使用的可攜投影，前端 JSON 也是可拋棄 projection。
  已同步更新 repo Law、資料庫文件與 reader contract，禁止 JSONL／SQLite／
  frontend-only upstream edits。
- 新增 `nhi_rule_history_edition` 正規化 schema、rollback、SQLite 對稱
  schema 與 deterministic importer/exporter。資料來自 sealed 的 14 份年度
  ODT stage，加上 current chapter ODT；current whole ODT 作獨立 cross-check。
  `通則` 由 exact heading 起算，歷史 whole file 在 `第1章`／`第1節` 前
  截止，current chapter file 可至 EOF；raw block、source order 與 locator
  均保留，soft-wrap normalization 不覆蓋 raw text。
- 第一個 live import 發現 edge identity contract 錯誤：只用 old/new content
  hashes 產生 ID，三個相同文字的 edition transitions 發生碰撞，14 條預期
  edges 只留下 11 列。只 rollback 本輪新 schema，未動任何 source stage；
  edge identity 改為同時包含 old/new version IDs，diff version 升為
  `chapter-00-reader-diff/v1.1`，並在 sealing 前新增 exact identity-set 與
  count parity gate。
- clean rebuild 封存為 import
  `b1a3aed6-7dff-563a-a1eb-4c5454a960b0`：
  source-set SHA-256
  `cfe3bfad6f146207d74ca3163f071b9238ed2900c1dd924bb7163a5f06548b57`，
  output SHA-256
  `6a7cb637048c4422dbc9df8462df724cb76c14ad0c479fafff75b724f1303081`。
  實庫為 1 rule、16 source documents、15 versions、16 version-source
  links、523 date facts、743 blocks、14 edges、26 hunks、1 coverage row。
  schema migration 與 importer 均 idempotent replay；第二次 import 回傳
  same sealed run。
- 宣告版本序列已達 15/15 versions 與 14/14 edges；五個版本 transition
  沒有實質文字變化，仍保留並在 UI 顯示「未觀察到實質文字變更」。
  `official_source_universe_closed=false`、`legal_history_complete=false`；
  所有 edge 都是 `adjacent_official_edition`、
  `legal_predecessor_status=not_claimed`、`crosses_known_gap=true`。這不改變
  全庫法律歷史 scoreboard 0/1,548。
- PG 回讀已輸出 10-table JSONL manifest；15/14/26 等各表 counts 與
  per-file SHA-256 固定。JSONL→SQLite replay 通過 exact count parity、
  `foreign_key_check` 與 `integrity_check`。reader JSON 為 87,911 bytes，
  SHA-256
  `1a20778b373e9896688f6f996d1ddcccb1fa9d96496c85c5bc387d4375a62032`。
- reader 已改為 PG projection：最新版全文置頂、歷史只顯示相鄰累積版本
  diff、桌面兩欄、手機堆疊、紅色「前一版移除」、綠色「本版新增」、黃色
  搜尋命中、changed-only filter、zero-change editions、官方來源連結、
  reduced-motion 與 print rules。頁面只顯示官方 `通則`；`chapter:00`
  保留為 project-assigned navigation metadata。
- 本輪未呼叫 Claude、Grok、Gemini 或其他條文整理模型；既有 dispatch
  pause 與 legal canonical promotion hold 均未變更。
- 完整 repo regression 為 70 legacy tests（1 skip）與 415 public tests
  （408 passed、7 skip）；`通則` 專項 13/13 包含於 public suite。

## 2026-07-28 — canonical unit correction: one clause

- Copper rejected the whole-`通則` version unit and confirmed that one
  top-level clause must own one independent history page and version chain.
  The earlier `nhi_rule_history_edition` import is retained unchanged as source
  provenance, but is explicitly reclassified as a source-edition container.
- Added additive PostgreSQL schema `nhi_rule_history_clause` and exact rollback.
  Every source edition is deterministically segmented at top-level Chinese
  ordinals into project codes `0.1–0.12`. Each annual occurrence is retained in
  `clause_version_observation`; consecutive comparison-equivalent observations
  collapse to one `clause_version`.
- Live sealed clause import
  `3873fcbc-a2e1-5ac4-9b2c-64ab3f1da9b9` has source-set SHA-256
  `537a2aaf4e47987d053da35e10c2cfd58e4b36c760c9dc1ba41ca878b6156034`
  and output SHA-256
  `4eb242934844c106d4bc40ae21ab870990530b42b0f609c50b2217d7c55265e8`.
  Counts: 12 clauses, 152 source observations, 29 text states, 318 blocks,
  261 in-text date facts, 17 same-clause edges, 26 hunks and 12 coverage rows.
- Clause `0.2` demonstrates observation/version separation: 15 annual
  observations, one text state and no edge. Clause `0.4` has 15 observations,
  ten text states and nine edges. Every edge stays within one clause and uses
  `legal_predecessor_status=not_claimed`.
- Generated a public clause JSONL manifest, portable SQLite schema and
  `index.json` plus 12 per-clause reader projections. JSONL→SQLite passed exact
  count parity, foreign-key and integrity checks; replay returned the same
  sealed import and byte-identical SQLite output.
- Reworked the reader to `?rule=0.x`: the selected clause's newest full text is
  displayed once; history shows only that clause's stored hunks against its
  next distinct text state. Search spans the 12-clause index and navigates to a
  single-clause page. No browser-side version collapse or diff calculation is
  allowed.
- No Claude, Grok, Gemini or other rule-cleaning model was called. Legal-event
  completeness remains false and the existing dispatch pause remains in force.
- Final regression passed: 70 legacy tests with one environment skip and 423
  public tests with seven skips. Playwright verified `0.4` desktop and mobile,
  global search routing `生物標記` to `0.12`, `0.2` zero-transition behavior,
  external-link safety, and zero horizontal overflow.

## 2026-07-28 — semantic diff, tag rendering and public `0.4` demo

- Added a sealed semantic-diff presentation layer while preserving the exact
  source hunks. Unicode whitespace, single-quote variants and NFKC-equivalent
  width variants are ignored only for change classification. Pure additions
  render only `下一版新增`; no synthetic deleted old side is emitted.
- Added PG-canonical reader enrichment for clause `0.4`: 65 semantic tags,
  50 ATC code relations, 21 code-only ICD-11 relations, 14 longest-first
  condition markers and one agent history summary bound to the diff hash.
  Latest run `76eb6518-7900-5ccd-9994-5b6e85bba1a1` is sealed under
  `chapter-00-reader-enrichment/v3`.
- ICD-11 alphanumeric codes are visible in the reader and tag page. Confirmed
  and candidate mappings are visibly different. WHO titles, URIs, definitions
  and the reference snapshot stay in private PostgreSQL and are not exported.
  A reusable crosswalk release remains a separate licensing gate.
- Date labels are generated from newly appearing in-text date facts. The 99
  edition of `0.4` displays `99/11`, retains the source-edition provenance and
  states that the label is not a verified legal effective date.
- Improved article rendering: top-level rule heading, subsection headings,
  smaller parenthesized dates, semantic drug/disease links and role-colored
  constraint phrases. Replaced the overly broad single-character `需` marker
  with `需要` and `需敘明理由` to avoid highlighting one character inside
  ordinary words.
- Rebuilt JSONL, SQLite and 12 reader projections from PostgreSQL. SQLite
  SHA-256 `35eecae8c91564702745e89d6c648c469a099a1e0b4728cb9780e854f3bf905e`
  passed foreign-key and integrity checks; `0.4.json` SHA-256 is
  `694acad1796844ccc8d8557bbae26e6986b1524fe8235a708b36480da77cbd5e`.
- In-app Browser verified the desktop and 390×844 mobile layouts, direct code
  display, candidate labels, `99/11`, agent summary, pure additions and zero
  horizontal overflow. The full public suite passed 429 tests with seven
  environment skips.
- Added a GitHub Pages Actions workflow publishing only `prototype/reader`.
  The page includes copy-link and GitHub issue feedback actions. No Claude,
  Grok, Gemini or other rule-cleaning model was called.
- PR #1 merged as `864a4516c7543e771fd0c9db77eb85e2b4cd14c1`.
  The first Pages run correctly failed because Pages had never been enabled;
  the repository was then explicitly configured with `build_type=workflow`.
  Rerun `30327622935` deployed successfully. The production URL returned HTTP
  200, served the expected PG projection and passed a final in-app Browser
  check for code display, `99/11`, summary visibility, pure-addition semantics
  and zero horizontal overflow.
- Reworked the long-reader navigation after Copper's UI correction. A second
  frozen dock now keeps clause code/title/navigation in the left column and
  the global clause search in the right column. Copper then clarified that a
  phone should not inherit the tall frozen desktop dock. Following the shared
  webpage mobile-navigation contract, widths at or below 700 px now use a
  bottom floating island: `目錄` opens a slide-in drawer with
  IntersectionObserver scrollspy, and `搜尋` opens the same clause search as a
  bottom sheet. Backdrop, close buttons and Escape all dismiss the active
  panel; reduced-motion users get no drawer transition.
- The first browser pass caught a stale scrollspy state after an anchor jump.
  The final implementation keeps IntersectionObserver and adds a
  requestAnimationFrame-throttled reading-line calculation for scroll,
  resize, hash changes and dynamically rendered long sections. In-app Browser
  verification at 390×844 passed at scroll position 8,000: zero horizontal
  overflow, `history` selected in the drawer, working anchor dismissal, and
  one `0.4` result for `insulin`. Desktop 1280×900 retained the 77 px sticky
  dock below the site header, hid the mobile island and had zero overflow.
  The complete public suite passed 431 tests with seven skips.
- Copper's screenshot exposed two non-intentional inline-tag defects:
  `apomorphine` was split into plain `apo` plus a false `morphine → N02AA01`
  tag, and the flex tag could break between the term and code. Reader
  enrichment v4 was sealed in PostgreSQL as run
  `c3280b44-067f-5624-b661-bc1ec9959335`, adding the exact
  `apomorphine → N04BC07` relation (66 semantic tags, 51 ATC relations).
  The renderer now rejects Latin/Greek subword matches, emits no template
  whitespace around inline links, and keeps each name+code tag atomic on one
  baseline. The regenerated JSONL, reader projection and SQLite snapshot
  passed 22 focused tests, SQLite integrity/foreign-key checks, and a 390×844
  in-app Browser check with zero horizontal overflow.
- A second identical PostgreSQL rebuild returned the same sealed v4 run and
  reproduced byte-identical manifest and `0.4.json` hashes. The SQLite replay
  also reproduced SHA-256
  `e2b97e0744923bfcb5546ea0e907b1ceda9b6030270126637b2024b45292e369`
  with integrity and foreign-key checks passed. A separate 320×800 browser
  pass found zero horizontal overflow; the widest atomic tag remained within
  the article column.
- Independent read-only audit found no Critical, High or Medium issue. It
  confirmed the latest PG run and exported hashes/counts, executed the boundary
  cases directly, and scanned all 315 rendered text blocks: seven correct
  apomorphine matches, one genuine morphine match and zero false morphine
  matches. The audit's regression-test gap was closed with an executable Node
  boundary test and selector-specific CSS assertions. Final public regression:
  432 tests, 425 passed and seven environment skips.
- PR #4 merged as `4f491ec5c2179e158601f6d6f06a82da4bd47b65`;
  Pages workflow `30329354387` deployed successfully. The production JSON
  SHA-256 matched the sealed projection, and a final 390×844 in-app Browser
  check confirmed the atomic `apomorphine / ATC N04BC07` tag, zero false
  morphine tags, active history scrollspy and zero horizontal overflow.
- Copper clarified that the remaining defect was not keyword color or ATC
  value adjudication: the reader should never expose ATC/ICD code badges beside
  drug and disease names before a click. The clause surface now renders only
  the colored linked term; the local tag detail page remains the sole surface
  that displays terminology codes and mapping status. This supersedes the
  earlier name+code inline presentation decision while preserving the PG
  relations and token-boundary correction.
- Copper further refined the condition lexicon: `需要` is intentionally
  excluded because it usually expresses subjective judgment rather than a
  stable reimbursement constraint; `且` and `或` are both stored with the
  shared `logical` semantic role and render with the same visual treatment.
  Because almost every duration in this clause is introduced by `至多`, that
  word is also excluded as low-information. Quantity-plus-time expressions
  such as `二週`, `六天` and `一個月` are instead extracted across all stored
  clause versions into the shared PG `condition_marker` schema with semantic
  role `duration`.
- `應` is likewise excluded as a ubiquitous low-information token. Recurring
  duration syntax is covered explicitly: `每三個月應追蹤一次` highlights only
  `三個月`, while `應每週發藥` highlights only `每週`.
- Applied the additive PG semantic-role migration and sealed reader enrichment
  v5 as run `d283c7d7-4ec3-5132-b066-e9e47dce7c23`: 66 semantic tags, 51 ATC
  relations, 21 public ICD-11 code relations, 21 condition markers and one
  diff-bound summary. The output SHA-256 is
  `389e84f25a2583bb6b58d14bbc1affe0b13060ba12afd9ab6b484bd399b69767`.
  PG then regenerated the public JSONL and all 12 reader pages. The portable
  SQLite projection passed integrity and foreign-key checks with SHA-256
  `0e0f10f70ed4da7949e82a3b6d1d1b7e7335d3beb45f7e09f87811d33cbf3de9`.
- In-app Browser at 390×844 verified the exact scopes: no mark around `需要`,
  `應` or `至多`; only `三個月` is marked in `每三個月應追蹤一次`, and only
  `每週` in `應每週發藥`. Drug/disease links expose no inline ATC/ICD code,
  there is no horizontal overflow, and opening `Mircera` shows ATC `B03XA03`
  on the local tag page.
- Deterministic replay returned the same sealed v5 run and byte-identical JSONL
  and reader projections. The complete public test suite passed: 432 tests,
  seven intentionally skipped.
- Copper removed AI-coded framing from the history summary. The heading is now
  exactly `歷史變更總覽（本節由生成式AI輸出）`; the redundant eyebrow and
  `摘要不取代官方條文` badge are gone, and the opening sentence states the
  observed change pattern directly without `先看懂` or `不是…而是…`.
- Copper identified two remaining value-highlighting gaps. The renderer now
  suppresses the one-character `限` marker inside `上限`. PG enrichment adds
  a `quantity` role for `15支` and `20支`, sharing the value-emphasis style
  with duration markers; the summary wording uses the canonical unspaced count
  forms so `三天`, `六天`, `15支` and `20支` all pass through the same rich
  renderer.
- The summary-only v6 run was sealed as an intermediate receipt and superseded
  before release by reader enrichment v7 run
  `4f2d2eca-d51a-514a-aa7e-34380f72d148`. V7 stores 23 condition markers; its
  output SHA-256 is
  `9f865a24e3e8bb343436bd3d8b71d05b0600e216808325363b1ac6dfcc4b272e`.
  The regenerated portable SQLite projection passed integrity and foreign-key
  checks with SHA-256
  `339159d8a817051a8d0233c72e12f5b4e75412f418d40355e241480e1804d7fa`.
- Copper set `coding-able` as the semantic-link admission threshold. A complete
  scan of the latest 0.4 text and every stored transition hunk added 16
  ATC-addressable terms, including peritoneal dialytics, antibiotics, the
  heparin group, coagulation factors VIII/IX/XIII, bypassing agents, parenteral
  nutrition, interferon classes, antineoplastic agents, exenatide, liraglutide,
  Britaject Pen and the historical `filgrastin` spelling alias. CAPD remains
  plain because no verified intervention terminology is wired into this
  prototype. Broad `癌症` lost its former pending link because no single
  defensible ICD-11 mapping was admitted.
- Reader enrichment v8 sealed as
  `8ce108b2-d745-59a0-a36b-dae86d7f4de1`: 81 semantic tags, 70 ATC relations,
  20 ICD lookup tags, 21 public ICD code relations and 23 condition markers.
  Output SHA-256 is
  `ebeb6ffbf53a26b0af51c9a0db85fdbad0c3edda62caf8a666478ea788d1731d`.
  The regenerated SQLite projection passed integrity and foreign-key checks
  with SHA-256
  `bcd49aae2cb68ee943e94e0f2fb097c76b66f6017829570af68c861af60538a7`.
- The history diff renderer now recognizes semantic terms against the complete
  old/new side before nesting inline additions or deletions. In-app Browser
  proved that `Britaject Pen` and historical `filgrastin` remain one ATC link
  even when only part of the term changed. A 390×844 scan found zero tag-box
  overlaps and zero horizontal overflow; CAPD and `癌症` have zero links, while
  the newly admitted terms are linked. Opening `透析液` displayed ATC `B05D`.
  Deterministic PG replay was byte-identical, and the complete test suite
  passed 432 tests with seven intentional skips.

## 2026-07-28 — hanging-indent overlap and limit-value emphasis

- Browser measurement identified the apparent `治療` / `糖尿病` collision as
  inherited hanging indentation, not an overlapping anchor box. A list
  paragraph's `text-indent: -1.9em` propagated into each inline-block semantic
  link and shifted its glyph content about 26 pixels left. Semantic links now
  reset `text-indent: 0`; the ordinary inter-term spacing remains unchanged.
- Condition extraction now treats numeric value-plus-unit tokens inside a
  `不得超過` or `不超過` expression as `quantity`. The source spelling and
  punctuation are preserved, so `20,000U` and the alternative `100mcg` are
  highlighted while `不超過` itself is not. `方得`, `限`, and `為限` are also
  omitted as low-information terms; the preceding logical structure and the
  actual duration/quantity values carry the emphasis. Matching is
  case-insensitive for Latin units, but rendering preserves the exact source
  text.
- Reader enrichment v9 through v11 were intermediate sealed receipts and were
  superseded before publication. Final v12 run
  `32700d24-3e92-59fd-b5b8-3adb04a9ef85` stores 21 condition markers; its
  output SHA-256 is
  `8c82dd905f72875746d0bb7029641e497a1eef3bed73356c8b8a2f2dd3133bff`.
  The reader `0.4.json` SHA-256 is
  `873855c26ad46587b644ae53d4976d2fc4ed4831247ac1c9d0352e14ae1e3bbb`.
  The portable SQLite projection passed integrity and foreign-key checks with
  SHA-256
  `64645c8534c925554762e63944ebf2cc6d8d6b83656c2e448d1c413f8089bd1d`.
  A deterministic replay returned the same sealed run and byte-identical
  reader and SQLite hashes. Twenty-three focused reader/export tests passed.
- 2026-07-28：依 Copper 指正，將 `coding-able` 從 ATC／ICD-11 擴為可驗證的
  官方編碼系統。Fresh PG query 核對健保署「醫療服務給付項目及支付標準」
  current rows；`CAPD` 建立 4 筆 `NHI_TREATMENT` 關聯，以 `58011C`
  （腹膜透析追蹤處置費－CAPD）為核心，`58009B`、`58010B`、`58012B`
  為直接相關支付碼。來源 dataset identifier 為
  `A21030000I-D20020`，不是 ATC 或 ICD 的替代編碼。
- 同輪將條件呈現由 value-only 升格為 PG-normalized compound expression。
  v13 程式化找出 5 個 unique expressions：
  `不超過20,000U`、`不得超過15支`、`不得超過20支`、
  `一個月為限`、`每三個月應追蹤一次`。每列保存 comparator、numeric
  value、unit、action、action count、parser pattern 與 critical severity；
  reader 先匹配完整 expression，再匹配 atomic markers，避免一句條件被拆成
  多色碎片。
- Live migration
  `2026-07-28_nhi_rule_history_clause_coded_treatment_compound_condition_v13`
  已套用；sealed enrichment run
  `3796f2bf-4848-5e03-8b4e-1ddebf808606`，output SHA-256
  `f9c8efc2ccc3e53a0d41366f80021e42d8dd01c6c96600b18f65347cff917da9`。
  Counts：82 semantic tags、70 ATC、20 ICD lookup、21 public ICD-code rows、
  4 NHI treatment-code rows、21 atomic markers、5 compound expressions、
  1 summary。Reader 0.4 SHA-256
  `1c5e4a5574970ae6dc3e33b6a53d25a3ca27912e61231fcaa1cba5fe0cf991ec`；
  SQLite SHA-256
  `4c483a1d500eb692288bd91b92bf9c6e2f8c7fdd89e8edbddc1c779b1ae864ca`
  並通過 foreign-key／integrity。獨立稽核以 system Python 3.14／SQLite
  3.53.4 重建得到另一個整檔 SHA；逐 byte 比對證實只差 SQLite header
  writer-version。Builder receipt 現明列 Python 3.11.15／SQLite 3.50.4
  與 `byte_reproducibility_scope=same_sqlite_library_version`；兩個 runtime
  的 logical SHA 均為
  `3dfb85c27dd1087c4c19fb2bfacdbc5d616698b2bf86e9d9d53a46374a36f34e`，
  counts、foreign keys 與 integrity 相同。
- Copper 提出的「使用者可設定要顯示的條件與顏色」列入
  `G-UI-SETTINGS-01`。未來設定是 presentation-only；PG 保存的解析、
  severity、條文與 diff 不受使用者偏好影響。
- 獨立稽核另指出 EPO 全句還含 `或100mcg` 這個沿用前述比較子的替代值。
  v13 的完成單位明確縮限為 5 個可直接觀察的連續條件片段，不宣稱已解析
  整個 OR formula；parent expression、ordered alternatives、connector 與
  source spans 列入 `G-COND-ALT-01`。
- 獨立稽核發現 sealed reader enrichment 原本只有應用程式慣例，live PG
  的 parent 與 child tables 仍可被直接修改。新增 v14 additive migration：
  loading run 才能新增 child row，`loading → sealed` 時由 PG 核對七個
  宣告 count，sealed parent 不得再 UPDATE／DELETE，九類 child 不得再
  INSERT／UPDATE／DELETE，parent 與 child TRUNCATE 亦 fail closed。
- v14 專項 disposable PostgreSQL 測試完成 forward、rollback、fresh
  loading→九類 child→sealed、count mismatch rejection，以及 sealed
  parent／child adversarial operations；2/2 tests passed。Live migration
  已套用並建立 21 個 user triggers。可重跑的
  `database/verify-reader-enrichment-immutability.sql` 已證明所有 mutation
  拒絕；`database/verify-reader-enrichment-fresh-seal.sql` 已在真實 schema
  完成 fresh seal 後 rollback，probe rows 為 0。
- Migration 後重播仍回傳既有 sealed v13 run
  `3796f2bf-4848-5e03-8b4e-1ddebf808606`。JSONL、reader `0.4`、SQLite
  的 SHA／logical SHA 及全部 counts 不變；foreign-key 與 integrity
  再次通過。
- 使用者自訂條件顯示與色彩仍列為未來前端設定，不在本輪硬編 UI。規格新增
  `restore_default_palette`；預設是所有已辨識複合條件可見且以 critical
  red 呈現，個人設定只改 presentation。
- Copper 釐清歷史表的閱讀主詞：第一列必須是最新版，每一列都以該列
  「本版」相較「前版」來描述。Reader 顯式依 newer `state_order` 反向排序，
  第一列標示「最新版」；diff labels 改為「本版刪除／本版新增」，來源連結
  改為「前版來源／本版來源」。純新增仍只顯示本版新增，不製造虛構的刪除側。
- 因為 `display_note` 是 PG projection，不只改靜態字串：semantic diff
  presentation 升至 v3 run
  `20046b53-1608-5320-80e1-432c6efb5465`，26 個 presentation hunks 的
  labels 已正規化為本版新增／刪除／改寫。Reader enrichment 隨新的 sealed
  diff 重建為 v14 run `44640535-2f19-51d2-afcf-1572fea9be63`。
- 獨立稽核指出 v14 seal gate 只核對七個既有 parent count，雖然九類 child
  封存後都不可變，仍缺 public ICD-code 與 private ICD mapping 的封存
  分母。v15 migration 已 live 補上 `tag_icd11_code_count=21` 與
  `tag_icd11_private_count=21`，guard 現逐一核對九類 child。
  Disposable migration/rollback、兩類 mismatch rejection、live mutation
  probe、fresh seal rollback 與 deterministic replay 全部再通過。
- 最新 reader `0.4` SHA-256 為
  `65773b51ab5866dfcc2b809e4ad7b898bd8076630fcfc991c994d6b5d62f63d2`；
  SQLite SHA-256 為
  `95097aa5091824519fcc42efb2ba3c269e33315a46e6d3da61a25a4fea5ff2e0`，
  logical SHA 為
  `e230b714a1ec6e128898f9b8dd676997362ad4b9aa1a5d81b464ff4162a14b11`。

## 2026-07-28 — FINT keyword frontier crawler

- 依 Copper 指定，以
  `https://mohwlaw.mohw.gov.tw/FINT/FINTQRY03.aspx` 建立歷史公文研究
  crawler。CAPD canary 查得並封存 6 個正式文號、6 份詳情全文、1 份
  宣告附件與 8 個 raw observations，0 issues；同一文號可被多個 query
  命中，所以資料模型採 document-number grouping＋many-to-many match，
  不以 query row 或單獨文號冒充唯一公文／條文身分；不同詳情保留為不同
  snapshots。
- CAPD canary 同時發現官方資料品質案例：健保藥字第0950070568號的詳情頁
  掛出「食品添加物規格標準.DOC」，下載 bytes 亦為該 OLE Word 文件。
  crawler 原樣保存 source edge，但附件 relevance 與 transition evidence
  必須分層，不得自動升格。
- Python 3.14 因 FINT 官方舊憑證缺少 Subject Key Identifier 而拒絕 TLS。
  新 transport 使用系統 curl 的正常憑證驗證，不使用 insecure；禁止
  redirect、核對 effective URL、限制 response size。失敗的 Python
  transport run 留在 external raw area 作 failure evidence。
- 由 sealed current chapter structural PG run
  `baae912e-8d5f-46b0-9efd-77cf4d567428` 的 661 個不同條文標題，程式化
  產生 1,946 筆 seed provenance、1,446 組 unique queries；固定 baseline
  與 synonym queries 另有明示來源。
- 建立 `fint_keyword_crawl_v17` PG migration 與 verified loader。完整
  detail text 進 PG；raw HTML／附件留 content-addressed store。Disposable
  PostgreSQL 已驗證 forward／rollback、crawler projection、idempotent
  load、seal counts 與 post-seal immutability。正式 PG 等完整 crawl
  manifest 產生後才載入，不把半套 run 標成完成。
- 啟動全期 `藥品給付規定` baseline；FINT 搜尋分母為 1,309。run 位置：
  `external_bundle:fint-crawl-20260728-baseline-v1`。
  執行中狀態不是 sealed receipt。
- 本輪全套回歸：70 項 legacy tests（1 skip）及 453 項 public tests
  （446 passed、7 個環境性 skip）通過。

## 2026-07-28 — FINT unfiltered yearly enumeration pivot

- 直接驗證 `FINTQRY03`：四個 keyword 欄位留空、`valid=3`、
  `type=etype_` 時，`19000101..20260728` 公布 17,497 筆；原
  `00000000..99991231` 亦為 17,497。最末筆 RowNo 17,497 的公文日期是
  民國 43 年（1954），因此 1900 起始不漏掉目前可列舉的已知最早紀錄。
  2025 年分母 608、2026 年 capture-cut 前分母 221，證明年度 partition
  可用。原 1,309 筆精確詞 baseline 在 265 details／999 attachment
  snapshots 時停止；raw 保留但不封存。
- 主策略改為年度空關鍵字全集。新 batch controller 先取 broad total，
  再跑互不重疊 Gregorian-year partitions，最後重取 broad total 與首頁
  fingerprint；年度 match sum、before total、after total 必須完全相等。
  關鍵字 1,446-query frontier 降為 discrepancy／更新補漏。
- Grok `grok-4.5` 以 read-only、no-search、no-subagent 方式獨立審查舊
  v17，結論 `REPAIR_THEN_REAUDIT`。實質 findings：PG 未核對逐 query
  match `1..N`、`input_sha256 UNIQUE` 阻止同 seed 重跑、搜尋 RowNo 未
  防 live reorder、空白附件標籤被漏掉、附件未綁 detail snapshot、
  loader 只核 bytes/count 未核 graph、migration reapply／rollback 與
  TRUNCATE safety 不足。正式 PG 因此維持未套用。
- crawler 升為 `fint-frontier-crawler/2.1.0`：保存所有搜尋結果頁與
  ordered RowNo/result fingerprints，query 完成前逐頁重取核對；detail
  snapshot identity 加入 exact detail URL；match 保存 detail
  observation；空白 attachment label 以 `source_label_missing=true`
  保存。
- 附件正規化拆成 `fint_attachment_declaration` 與
  `fint_attachment_snapshot`。前者綁定 `match_id + snapshot_id` 並保存
  所有官方 anchor；後者只表示實抓 bytes。`all`、`nhi_candidate`、
  `none` 是明示 byte policy，不能拿 bytes coverage 代替 declaration
  coverage 或 relevance。
- v17 staging schema 移除 seed hash 唯一限制；新增 query RowNo unique、
  attachment declaration FK、逐 query contiguous `1..N` seal gate、
  observation URL/kind binding、attachment fetch-state parity、loader
  advisory lock、manifest exact-file-set 與 graph validation。forward 可
  安全 reapply；rollback 在已有 receipt 時拒絕；sealed child 與 parent
  的 TRUNCATE 亦被阻擋。
- 真實 1954 unfiltered canary：1 expected／1 fetched、1 document group、
  1 detail snapshot、2 observations、0 attachment declarations、0 issues；
  manifest SHA-256
  `a17f4e07526bdd110294d039a45a68aa5933f007d855e4fe331c76f2bc65819c`
  已在 disposable PG sealed 為
  `85a4ba45-0f44-8a12-925f-f449dba45bf4`。此 run 是 pre-2.1 canary，
  方法證據保留；2.1 的 2026 年 221-record canary 另行執行中。
- 新增 negative receipts：非連續 RowNo、crawl 途中 search-result drift、
  空白附件 label、query/match parity tamper、同 seed 不同 output 雙 run、
  migration reapply、封存後 INSERT/TRUNCATE、帶 receipt rollback 均
  fail closed。14 項 FINT crawler/PG 專項測試通過；全 repo 回歸待年度
  canary 完成後重跑。
- 2.1 真實 2026 年度 canary 完成：221/221 RowNo details、221 document
  groups、221 snapshots、428 attachment declarations、244 stored
  observations、0 attachment bytes（明示 `none` policy）、0 issues；
  manifest SHA-256
  `496cce733d56323ac5ff6a5720086d50eaf5ddc5cf19e40ec8bdb23ce45a3856`。
  Disposable PG sealed run
  `bfaa5cb5-cb1b-82c1-9cac-5fb74f40023d`，counts 221/428/0。
- 啟動 1900–2026 yearly batch：
  `external_bundle:fint-all-years-20260728-v1`。
  一開始為節省時間複製的 2026 canary seed locator 仍寫 1954 partition；
  已在 batch 到達 2026 前移至
  `preseed-2026-wrong-origin-preserved`，不作 batch input。Crawler 2.1.1
  新增 unfiltered seed locator/date equality gate 與 negative test；正在
  執行的 2.1.0 controller 自行生成正確年度 locator，故既有年度 outputs
  不受此 canary provenance 錯誤影響。
- 新增 post-batch search-index verifier：整批 detail crawl 完成後，重新
  取得每個年度的每一個 FINTQRY03 結果頁，和該年度原始
  `search_index_sha256` 對照；不能只看 broad total／首頁未變。1954–1955
  兩年度 canary 得 1+1=2，broad before/after=2，最終逐年度 index
  verification 全通過；batch manifest SHA-256
  `a10a41ea1ef0062be79e40c26dbf0b49c45b8952137f3ad6da052bc2bb3a434a`，
  verification year-receipts SHA-256
  `798a387c512bd355a8e6511aa80163ee02c606fbf503fea27ec51f667c31e451`。

## 2026-07-29 — 歷史重建方法改為逐條 Git-like state 與 evidence union

- 依 Copper 指示把本輪共識先寫入 durable workflow，避免後續 context
  compression 退回舊方法。Canonical version unit 明定為單一條文；整章、
  年度檔與整份檔只作 source-edition containers。
- 14 份年度整編檔升格為逐條 Git-like state commits：相鄰 editions 比對
  presence、designation、structure 與完整 text hash，建立
  create／amend／delete／restore／move candidates。整條刪除必須靠
  presence→absence 偵測，條文內日期無法補回。
- 條文內民國年月仍是 surviving-text 的強 amendment index；公文、old/new
  附件、公報與館藏用於精確 transition、文號及生效日。找不到公文時保存
  bounded search receipt 與 interval precision，不把後一 snapshot date
  冒充生效日，也不把 diff 冒充一次公告。
- 重新核對 NHI `lp-3258`：父層文字是「自103年4月3日以後生效之公告」，
  但 2026-07-29 target listing 為 859 rows／43 pages，最舊可見
  111-09-06，表格另有刊登期限。故此面只表示目前存活 listing，不是
  2014 年後完整 archive；receipt 已存
  `docs/audits/2026-07-29-nhi-archive-label-surface-check.json`。
- FINT 空關鍵字 17,497-row broad crawl 從主取得策略降為 optional recall
  audit；長跑實際停在 1900–1989，共 90 annual manifests／448 match rows，
  partial raw 保留，未載入正式 PG。主流程改由 snapshot diff、date marker
  與 current-to-history gap 產生 targeted queries。
- 早期名稱系譜加入工作流程：健保署後來官方施政紀實支持 84-06-20 訂定
  `全民健康保險藥品使用規範`、84-07-01 實施、87-03-04 改名、
  87-04-01 實施；國圖 catalog `D9507418`／`84衛技字第052484號` 支持函轉
  metadata。尚未找到可公開下載的 84／85 完整原始全文，狀態是
  `availability_unresolved`，不得寫成 paper-only。
- 依 Copper 提供的國史館臺灣文獻館衛生處全宗網址，以 in-app browser
  核對：全宗宣告 12,992 筆；提供的升冪結果窗為 9,981–10,000，所以畫面
  落在 1967。UI 可見導覽停在 10,000；1995 年切片只有一筆不相關卷
  `061-12707`，精確文號與規範題名皆 0 筆。這是
  `not_found_after_declared_search`，不是 absence proof；receipt 已存
  `docs/audits/2026-07-29-taiwan-historica-health-department-search.json`。
- 依 owner 指示以 model harness 比較 Grok 4.5 與 Gemini 3.1 Pro。Grok
  兩次都只回準備搜尋的進度句，未交 direct URL／locator，兩次均 contract
  failed；依一次重試上限停止。Gemini 完成格式但 sources array 為空，
  且把 search miss 寫成過強的 availability claim，因此只保留 lead-only。
  原始回答、provider status 與 controller reconciliation 已存
  `docs/audits/2026-07-29-early-rule-multimodel-research-results.md`；失敗
  模式已蒸餾進 agent 方法學。

## 2026-07-29 — 找回 84 年原始規範、建立 raw bundle 並進 live PG

- 以後期條文句子查 FINT 並不能找到早期附件內文：
  `本保險處方用藥` 與 `處方合理之含量或規格藥品` 在
  1995-01-01..1997-12-31 都是 0。改用當時正式名稱
  `全民健康保險藥品使用規範` 後得到 2 筆，其中
  `健保醫字第84010140號`（84-06-20）詳情明載附件二及「除有特別明定者
  外，自本（八十四）年七月一日起實施」。
- 官方附件二已完成 durable content-addressed acquisition：
  `external_bundle:fint-84-baseline-20260729-v2`。
  Run 為 1 query、2 documents、2 snapshots、2 matches、2 attachment
  declarations、2 attachment byte snapshots、5 observations、0 issues；
  manifest SHA-256
  `44caa140a4c81b700a9e54265e7f7489a6b818adf38f6bac49fc5080dc43ee57`。
- `全民健康保險藥品使用規範.PDF` 是 25 頁、3,802,900 bytes 的官方掃描，
  SHA-256
  `f773cf6eeb9c413a92fae9bf543c5f1ff161726142fff802848292d00064b4d2`；
  沒有實質文字層。OCR 已做研究性試跑，但錯字明顯，只能是
  unproofread observation，未進 canonical clause text。
- 另封存日期探測
  `external_bundle:fint-85-date-probes-20260729-v1`：
  四種中文日期寫法為 0；`85/1/1` 得 11 筆但逐筆皆與本條修正無關。
  因此 `85/1/1` 精確事件狀態是
  `not_found_after_declared_search`，不是 absence proof。
- Claude Fable `claude-fable-5` 以 repo read-only、no-web、no-subagent
  檢查修後 FINT crawler、loader、migration、rollback 與 tests，裁決
  `ACCEPT_FOR_BOUNDED_LIVE_STAGE`；完整回覆存
  `docs/audits/2026-07-29-fint-fable-live-gate-response.md`。
- 套用 v17 migration 至 `hmj/vault_main` 後，成功載入 84 年 bounded
  bundle，sealed run
  `2fa58923-9a91-8c8a-9a8f-a4ee0010845d`。唯讀 live verification 確認
  state=`sealed`、issue=0、query/document/snapshot/match/declaration/
  attachment=`1/2/2/2/2/2`、RowNo=`1..2`、兩附件均 fetched PDF 且
  output SHA 等於 manifest SHA。對 sealed run 的 UPDATE probe 被
  `sealed FINT crawl runs are immutable` 拒絕。
- 修後 FINT crawler/seed/PG 專項 18/18 tests passed；相同 raw bundle 對
  live PG 重播回 `already_sealed`，run ID 與 counts 不變。
- 84 年掃描第 3 頁直接顯示通則第七條的原始基線；96 年 7 月版同號文字
  已不同並帶 `(85/1/1、86/1/1、94/6/1)`。這證明 84→96 有 observed
  text delta，但仍不能把差異自動切成三個 exact legal transitions。

## 2026-07-29 — GPT Pro 方法學 R1–R8 修補

- 保存 GPT Pro `REPAIR_THEN_ACCEPT` 全文後，已將八項修補寫入
  `docs/methodology.md`、`docs/workflow.md`、
  `docs/history-rebuild-plan.md` 與 `docs/agent-work-methodology.md`：
  source observation 與 legal version 分離、三條時間軸、中性
  appearance/text-change/disappearance vocabulary、identity lineage graph、
  current source conflict policy、exact/comparison/OCR/display text 分層、
  per-clause completeness vector 與 reader wording validator。
- 「Git-like」降為內部工作比喻。年度相鄰來源不再直接建立法律
  predecessor，條號消失不再直接叫 delete；same-number 也不自動成
  stable identity。
- reconciliation 存
  `docs/audits/2026-07-29-methodology-v4-pro-reconciliation.md`。修後摘要已
  送回同一 GPT Pro 對話作窄版 re-audit；最終裁決 `VERDICT: ACCEPT`。
  Pro 另保留非阻擋邊界：文件層一般實施日不可直接下推每條生效日、OCR
  仍是 unproofread observation、84→96 中間事件數與法律時間未知，以及
  JSONL／SQLite／reader 共同狀態與禁語 validator 尚待實作。完整回覆存
  `docs/audits/2026-07-29-methodology-v4-pro-reaudit-response.md`。
- 完成契約與 reader contract 已同步補上 v4 release gate：來源觀察不自動
  升格法律版本、三條時間軸分離、公告層通案日期不自動下推單一條文、相鄰
  快照只用中性 appearance／text-change／disappearance 用語。JSONL、
  SQLite、API 與 reader 必須共用同一 status／reader-wording validator；
  此 validator 尚未實作，故仍不得發布完整法律歷史。
- 2026-07-29：依 owner 決策，現存條文的歷史缺版分母改為最新版全文內
  不重複且有效的民國年月日，最少一版。以 sealed current parse
  `baae912e-8d5f-46b0-9efd-77cf4d567428` 程式化切出 639 條；日期推得
  3,512 個應有版本，既有全文狀態 656，尚缺 2,861 個，分布於 440 條；
  199 條目前不缺，5 條出現 date-count underflow 並保留 discrepancy。
  逐條收據：
  `docs/audits/2026-07-29-current-clause-history-inventory.json`。
- 新增 `nhi_rule_history_publication` v18 immutable PG projection 與 loader：
  639 clauses、13,874 blocks、3,487 clause-date rows。Disposable PG
  forward、load/seal/activate、active views、same-run replay、sealed UPDATE
  rejection、rollback 均通過；2026-07-29 最新 full suite 為 legacy
  70/1 skip、public 465/7 skip（合計 535，527 non-skipped pass）。
  正式 `vault_main` 套用前已送 Claude Fable 只讀獨立 gate。
- Reader transition 由新文字首次新增的 distinct date 數推版本距離：
  一個日期顯示「與上一版本差異」；兩個以上顯示「與舊版本差異」並明列
  中間缺少全文版數。0.4 例如 98 年版跨 2 個、109 年版跨 4 個、最新版
  跨 2 個預期版本。
- Claude Fable 首審與修後窄版複審均回
  `ACCEPT_FOR_LIVE_STAGE`。依其 non-blocking findings，補上 INSERT
  column lists、可逆 activation event log、active target reread、
  parity status receipt、sealed-import denominator 與 direct-sealed-insert
  guard。`parity_failed` 是已知 whole-vs-chapter 33 條差異；依 owner
  source policy，分章 ODT 為唯一現行正典，故入庫揭露而不阻擋。
- 正式 `hmj/vault_main` 已依序套用 v16 authority policy 與 v18
  publication schema，sealed/active run =
  `a707d13a-0b06-5dfe-96b7-6d107ab8793f`。Live counts、inventory 與
  fingerprints 完全等於 disposable receipt；replay 回
  `already_loaded=true` 且 activation 仍 1 列。sealed child UPDATE、
  direct sealed-run INSERT、loading-run activation 三個 adversarial
  probes 均被拒，probe rows 為 0。Live receipt：
  `docs/audits/2026-07-29-current-publication-live-verification.json`。

## 2026-07-29 — 現行條文多表面發布

- `copper-panel` 已從 active sealed PG publication 提供四組 read-only
  contract：latest list/search、single-clause detail、history inventory
  與 reviewed enrichment。Live API 回報 639 條、3,512 個應有版本、
  656 個已重建全文狀態、2,861 個缺少全文狀態；enrichment 僅輸出
  ATC、ICD-11 code 與健保治療碼，不輸出私有 ICD-11 內容。
- `personal-website-s` 已部署
  `https://s.copper0722.com/member/tools/nhi-rules/`。production probe
  證實匿名 page/JSON 均為 303，合法訂閱 session 下 page/JSON 均為
  200；same-origin dataset 含 639 條、82 個 reviewed semantic tags 與
  5 個 compound conditions。
- BOA 端預定只使用 latest-only API。當時直接 `ssh boa` 因使用錯誤的
  預設帳號而被拒，故先將 consumer call 明列為待實機證明；後續已由
  既有跳板與正確主機帳號完成，見下方 live consumer 紀錄。
- GitHub 專案定位固定為公開方法學、schema、crawler/exporter、稽核收據
  與 JSON／SQLite 可攜 release；付費條文 reader 留在 subscriber site，
  GitHub Pages 只保留原型／回饋用途，不作 production content surface。

## 2026-07-29 — BOA latest-only consumer 實機上線

- 釐清先前阻礙不是 BOA 無法連線，而是 `ssh boa` 採用了錯誤預設帳號。
  既有 `hm4 → cm1 → BOA` 跳板可登入，BOA 亦可經 private network 讀取
  `hmj:8710`；未建立任何公開 ingress。
- `boan-emr` PR #7 已 merge，commit
  `e53044b8bdce655adfb6cb7e49d7c1f931100471`。新增 bounded server-side
  client、status/list/detail same-origin proxy、exact v1 contract 與
  sealed publication validation、timeout/cache、mixed-publication rejection
  及五個 focused tests。
- 院內藥品卡仍以 `tw_drug` 唯讀鏡像取得 product→clause linkage，但條文
  全文只取 active sealed latest detail。404 代表條文不在現行分章，不以
  舊文補位；服務失聯時舊鏡像只能以 `local_mirror_fallback`、
  `latest_only=false` 與前端「可能不是現行版本」警示顯示。
- BOA PM2 已保存 private API base environment 並重啟。實機 status 回報
  `nhi-reimbursement-rules/latest/v1`、sealed run
  `a707d13a-0b06-5dfe-96b7-6d107ab8793f`、639 current clauses；CAPD 搜尋
  回 5 條，0.4 detail 回 2,123 字及 26/10/16 版本 inventory。院內 canary
  同時取得 10.1、10.8.2、10.8.2.3 三條現行全文，三者 run ID 與 output
  fingerprint 完全一致。Caddy 路徑與動態 formulary page 亦已核對。
- 公開收據不記錄 BOA 內網位址、登入資訊或院內藥品識別碼：
  `docs/audits/2026-07-29-boan-emr-latest-consumer-live-verification.json`。

## 2026-07-29 — GPT Pro 完成 84 年逐頁校對並載入 source-observation PG

- 保留並完成原 GPT Pro 任務，沒有收回。Pro 視覺檢查官方掃描 25/25 頁，
  交付 `proofread-84.md`、114-row `clauses-84.jsonl` 與 114-item
  `84-to-96-lineage-analysis.md`。交付摘要為 0 unresolved visual
  readings、0 literal deletion placeholders。
- Controller 對 UTF-8、manifest file hash/size、25 個連續 page markers、
  114 個 unique segment IDs、頁面範圍與 lineage coverage 做 fail-closed
  驗證。每個 exact segment text 只經 NFKC、空白／Markdown structure
  removal 與重複公報頁首 removal 後，均能在宣告頁面範圍找到；114/114
  通過。Lineage disposition 為 same-designation 8、renumber/move 86、
  absent-in-96 observation 6、ambiguous 14。
- 新增 v19 `nhi_rule_history_transcript` migration、rollback、loader 與
  tests。資料表正規化保存 run、proofread artifact、page、segment、
  lineage artifact 與 candidate，並外鍵連回 FINT 官方附件 snapshot。
  Loading run 只可封存一次；parent/child 的 sealed mutation 與 TRUNCATE
  都被拒絕。
- Disposable PostgreSQL 已通過 forward、實際 25/114/114 load、same-run
  idempotent replay、sealed UPDATE／DELETE／TRUNCATE rejection 與 rollback。
  正式 `hmj/vault_main` 已載入 sealed run
  `03f3b55e-8a07-5efb-b3ec-f908fbd01575`；fresh query 重算為
  1 proofread artifact／25 pages／114 segments／1 lineage artifact／
  114 candidates，fingerprints 與 sealed receipt 相同。
- Review status 固定為 `agent_proofread_pending_independent_review`。
  `source_observation_only=true`；legal identity、direct predecessor、
  segment-level legal effective date 與 complete-history claims 全為 false。
  因 84 segments 尚未與現存 canonical clause identity adjudicate，現行
  639 條的 expected/reconstructed/missing 仍為 3,512／656／2,861，沒有
  為了看起來進度較快而先扣數。
- Live receipt：
  `docs/audits/2026-07-29-source-transcript-84-live-verification.json`。
- 本輪全套回歸為 70 項 legacy tests（1 skip）與 473 項 public tests
  （466 passed、7 個環境性 skip），合計 543 項、535 項實際通過。
- PR #10 通過兩組 CI 後已 merge，merge commit
  `6f325b1a14d7179fb401dc2bfbdc72aea6bc1ec4`。公開 GitHub Release
  `source-transcript-84-v1` 已發布 proofread、114-row JSONL、
  lineage analysis、manifest 與 checksums 共五個 assets；GitHub 回報的
  asset sizes／SHA-256 全部與來源包相符。

## 2026-07-29 — 最新公告投影、代碼提示窗與自動部署

- `copper-panel` 新增 read-only
  `/api/drugs/reimbursement-rules/notices`，contract =
  `nhi-reimbursement-rules/notices/v1`。只輸出正式健保署 RSS 中已分類為
  給付規定公告的 public-safe 欄位，不洩漏內部 queue state；並明列
  `rss_published_at` 不是法律生效日。完整 API suite 152/152 通過，
  commit `ffcfad6b2f6f` 已部署至 hmj。
- `personal-website-s` build 現在 fail-closed 讀取 latest、history
  summary、enrichments、notices 四個 typed contracts。正式 subscriber
  JSON 含 639 個 current clauses、82 個 reviewed semantic tags、5 個
  compound conditions、14 則最新給付公告；最新公告為健保署
  115-07-28 降血脂藥品支付價格及給付規定修訂。
- 依 Copper 指示，ATC／ICD-11／健保治療碼不再直接出現在條文正文。
  桌機以 hover 或鍵盤 focus 顯示單一 tooltip；手機／粗指標裝置首次
  點按顯示、第二次才跟隨站內連結。七個 insulin ATC 的提示窗經實際
  browser adversarial check 後修成可換行、獨立 code chips，沒有水平
  overflow。網站 135/135 tests、69-page build 通過。
- 付費站 commit
  `2c88acb8d80a05efe5727b571a11e976f290df22` 已部署為 Cloudflare Pages
  production `1aa1de15-899e-4454-8505-97a9be42a01a`。正式站匿名
  page／JSON = 303，合法訂閱 session page／JSON = 200；live subscriber
  JSON SHA-256 =
  `cd3ee1a0ae5159f39df966bdc9251a55737044fa7e30e2e8a7405460585e0031`。
- 新增 deterministic handler
  `nhi-rule-history-subscriber-sync.py`，commit `76a15961`。它在乾淨、
  已推送的 main 上計算四個 PG-backed projection 的 meaningful
  fingerprint；忽略每次 poll 都會變動但不影響頁面的 observation
  timestamp。只有 fingerprint 改變才執行完整 subscriber deploy；
  成功後以短效合法訂閱 session 抓正式 JSON，要求與本次 artifact
  exact SHA-256 相等才更新部署 receipt。
- PG `quality_audit_tasks.id=276`
  `nhi_rule_history_subscriber_projection_sync` 已註冊為 task 260 的
  dependent、hm4 target、15 分鐘 cadence。首輪經正式 runner 執行回
  `up_to_date`，projection fingerprint =
  `6f18ae2c97a8ac2d95ba443e17fdb2807e75afd16fa1edf4fb3fe0fc3c39e326`，
  next due 正常前進。task 261 仍為 `skipped_gate`／2099；本輪沒有啟動
  Claude 條文整理或 canonical history promotion。

## 2026-07-29 — Gemini terminology alias groundwork

- 依 Copper 指示，修正原本把「標籤存在」綁死在「目前條文已出現」的
  錯誤設計。正規化分為三層：PG authoritative terminology masters、
  concept/alias、deterministic clause occurrences。ATC、ICD-11 與健保
  治療／處置給付底表可獨立存在；只有 occurrence 必須實際命中條文。
- Live PG 只讀盤點為 `tw_drug.ref_atc` 6,812 rows、
  `medical_knowledge.icd11_who` 34,663 rows、以及
  `tw_health_open.nhi_payment_standard` 6,151 rows。完整正式字典不交由
  模型重建；ICD-11 title／URI／definition 仍留在私有 PG。
- 透過 model-harness 明確呼叫 `agy / Gemini 3.6 Flash (High)`，以現有
  82 個 reader semantic tags 產生 alias/concept bridge。首次 82-row
  單批回覆 18,238 字但缺 end marker，harness 正確判失敗；保留原始失敗
  後，以 21/21/21/19 個 immutable tag IDs 做一次 partitioned recovery，
  四批全部通過 provider/model 與 begin/end marker contract。
- Controller 對四批 JSONL 做 source identity/code 守恆與 collision
  驗證：79 concepts、371 aliases、336 個 model-proposed auto-match、
  35 個 context-required；82/82 source tag IDs 恰好一次、0 missing、
  0 duplicate、0 unknown/unbacked code。另發現 8 個 normalized alias
  collisions，所以 `auto_match` 尚未獲 production admission。
- 公開 proposal 已寫入
  `data/proposals/gemini-semantic-alias-2026-07-29/`，移除正式 master
  payload 與 private ICD-11 content，只保留候選 concept／alias、
  source-tag references 與 validation receipt。正式 PG 尚未更動。
- 同一案例已回饋到 private `model-harness` skill：新增 expanding-inventory
  預先拆批、missing end marker = structured truncation、source identity
  denominator、master/alias/occurrence 分層及 alias collision gate；完整
  prompt、首輪失敗、四批 recovery、候選與驗證收據均留在
  `skills/model-harness/audit/2026-07-29-gemini-semantic-alias-inventory/`。

## 2026-07-29 — concept／alias／occurrence v1 正式入 PG、API 與付費站

- 依 GPT Pro R3 方法審查的 `REPAIR` 結論，新增 v20 append-only
  `nhi_rule_history_terminology` schema。穩定 concept registry 與 run-scoped
  concept、seed-tag link、alias、external code、完整 block scan receipt、
  exact occurrence、activation 分表；alias 與 occurrence 各自保存
  admitted／candidate／blocked。每筆 occurrence 同時保存 Unicode scalar
  與 UTF-8 byte half-open offsets。
- matcher 固定為 longest-match、拉丁 token boundary、stable tie-break、
  source-offset recovery 與 no admitted overlap。所有 639 個現行條文、
  13,874 個 immutable source blocks 均有 scan receipt，包含 12,706 個
  `no_match` blocks，沒有只保存命中的 selection bias。
- live sealed run
  `8d5b7f1d-01cf-5af6-932b-8bb2378f35ff` 綁定 publication
  `a707d13a-0b06-5dfe-96b7-6d107ab8793f` 與 seed enrichment
  `44640535-2f19-51d2-afcf-1572fea9be63`。入庫 79 concepts、371 aliases、
  92 external-code rows、82 seed links 與 1,916 occurrences；其中
  1,294 admitted、192 candidate、430 blocked。fresh verification 為
  0 offset mismatch、0 admitted overlap；exact replay 回 existing run，
  sealed parent／children／activation mutation probes 全被拒絕。
- 新增公開 SQLite projection schema 與 disposable source fixture。
  `database/terminology-sqlite-schema.sql` 可在沒有 PostgreSQL 的環境保存
  同一個 run、concept、alias、code、block denominator、occurrence 與
  activation contract。repo 479 項 public tests 全部通過（7 skip）。
- `copper-panel` commit `e44506b34ade` 已在 hmj 上線，detail API 新增
  `nhi-reimbursement-rules/terminology-occurrences/v1`。API 只投影 admitted
  occurrences、精確 offsets 與 public codes；private ICD-11 title、URI、
  definition、reference snapshot 不輸出。153/153 tests 通過，live
  `/healthz` 與 0.4／2.6.3 detail 均已重查。
- `personal-website-s` commit `3ec7fb4` 已部署為 Cloudflare Pages
  production `f2b673e8-5c00-4d6b-9889-ada6cfd4587b`。exporter fail-closed
  驗證 terminology contract 與 run fingerprints，再把 normalized
  occurrence segments 交給共同 renderer。135/135 tests 與 production
  build 通過；正式付費頁 0.4 的糖尿病、insulin、GLP-1、CAPD 等名稱可
  搜尋，代碼只在 hover／鍵盤 focus 提示窗顯示，不塞回正文。
- 本輪刻意保留完整性界線：v1 只以既有 82 個 reviewed semantic tags
  建立詞彙分母。2.6.3 雖完整掃描，但 ezetimibe、statin、gemfibrozil、
  高膽固醇血症尚未在此 seed vocabulary，因此 occurrence 為 0。這證明
  scanner 工作正常，也證明「全 publication 已掃描」不能宣稱「全書術語
  已涵蓋」。G-TAG-01 改為 full-vocabulary expansion 缺口，不以 HTML
  手工補字。
- Live receipt：
  `docs/audits/2026-07-29-terminology-occurrence-v20-live-verification.json`。
- GPT Pro post-release audit 初判 `REPAIR`，要求把三個既有 invariant 改成
  機器可重算收據。新增唯讀
  `database/queries/terminology-release-gates.sql` 後，live PG 證明：
  82/82 seed tags linked exactly once；admitted alias／occurrence 的七類
  lineage defect 全為 0；三個 82→79 consolidation 均明列來源 tag、原詞、
  entity type 與相同 reviewed code。
- 同一收據完成 95→92 code reconciliation：70 ATC＋21 ICD-11＋4 NHI
  treatment source links，恰由三組重複 concept/code relations 折疊為 92
  rows；unmapped、缺 provenance、conflicting collapse、master unresolved、
  non-public-safe 全為 0。
- `copper-panel` golden gate commit `9dc4095f3897a0b9e087b9582063b4a48b02cd66`
  精確鎖住既有 semantic-tag payload、admitted-only PG view、run/fingerprint
  binding 與 private/candidate/blocked 欄位排除；完整 153/153 tests 重跑
  通過。live enrichments contract 的 82-row `semantic_tags` canonical SHA-256
  為 `7d48e85f…a00f74`，新 terminology public count 1,294，與 PG admitted
  count 相等。
- GPT Pro 讀取兩份修復收據後最終判定 `GO`：適用範圍仍是
  reviewed-seed v1，完整掃描 639 條／13,874 blocks，但不宣稱全書
  vocabulary complete。完整 audit trail 見
  `docs/audits/2026-07-29-terminology-occurrence-v20-post-release-reconciliation.md`。

## 2026-07-29 — Future-effective 2.6.1 patch, decision aid, responsive reader

- Classified as R3. Sent the exact official-notice facts and proposed
  current/announced architecture to the persistent GPT Pro workflow before
  durable implementation. Pro returned `REPAIR`; accepted findings were:
  lifecycle must not equal legal selectability, one notice has multiple
  effects, Table 2 omission prevents a single-source exact full clause,
  open-world tri-state is required, Table-2 product membership must be an
  exact code set, the tool name must be limited to the Table-1 LDL threshold,
  and UI/privacy/dual-evaluator tests are release gates.
- Added migration
  `pg/migrations/2026-07-29_nhi_rule_history_announced_decision_v21.sql`,
  rollback, loader and CLI. Disposable PostgreSQL passed forward load,
  idempotent replay, sealed mutation rejection, reference-evaluator golden
  cases and rollback. Applied the migration to `hmj/vault_main`; active sealed
  run is `b89f3894-8b0b-5687-9311-31c22a7df652`.
- Live row inventory: one notice, four notice effects, one 2.6.1 patch, 337
  source components, one decision model, 29 inputs, six risk categories, 21
  DNF branches, 34 predicates and 609 product rows (493 Table 1, 116 Table 2).
  Source ODT SHA-256 and all expected counts/fingerprints are sealed.
- Added the read-only Copper Panel announced endpoint. API tests passed 31/31;
  commit `914d56e` was fast-forwarded to hmj and the service restarted.
  `scripts/doctor.py` confirmed live commit parity; the route returned exactly
  one future 2.6.1 patch.
- Reworked the paid reader's wide-table rendering. For a reader container below
  900px, logical rows are reconstructed after rowspan expansion and rendered
  as vertical cards. Short cells use a two-column value grid and prescription
  text is a native disclosure. This removes the sideways-scroll dependency
  without changing the source table or its field labels.
- Added the announced-future section and browser evaluator to the paid reader.
  The still-current official full clause remains below it. The future tool is
  opt-in and browser-memory only; it does not place user values in the URL,
  localStorage or sessionStorage.
- Paid-site tests passed 138/138, Astro built 69 routes and final artifact audit
  passed. Commit `daacfdb` deployed as Pages production
  `cb91c1ba-ee45-402e-a0e9-c3601a0af4e0`. Authenticated live JSON exact SHA-256
  parity passed. The production 390px page measured `scrollWidth=390`,
  `clientWidth=390`, eight row cards, zero visible wide tables and zero
  overflowing elements. Live Table-2 canary `AC46402100` returned
  `requires_table2_assessment` and repeated the 115/9/1 effective date.
- Extended the existing 15-minute subscriber sync rather than creating a
  second schedule. It now materializes the hash-locked supported patch
  idempotently and fingerprints five API contracts. PG task 276 was updated
  with deployment and fingerprint receipts; a full controller replay returned
  `status=up_to_date`.
- Submitted
  `docs/audits/2026-07-29-dyslipidemia-future-version-r3-post-audit-prompt.md`
  to the same GPT Pro conversation after deterministic and live verification.
  Final audit reconciliation remains pending at this log point.

## 2026-07-29 — R3 remediation, mobile-card release and final re-audit

- Added append-only release-control and patch-resolution state in v22. The
  public decision model now fails closed after the announced date until a
  reviewed `effective_unconsolidated` or `reconciled` receipt exists. Correction,
  withdrawal, conflict, supersession and unresolved states suppress the tool.
- Loaded and activated run `12484a94-7275-5199-97d1-d1876c45715f`; the sealed
  fingerprint is
  `3e3c299f0561cae600612a74d08e7a7cc5248b3945692ef03d55ce5e964e0cc8`.
  The live API commit is `5cf97d9`; current lifecycle/resolution is
  `future`/`verified_scheduled`.
- Replayed 34/34 source-bound predicates and 21/21 branches across true,
  false and unknown fixtures. Contradictory facts fail closed; all LDL
  boundaries and declared edge cases were sealed in
  `docs/audits/2026-07-29-dyslipidemia-r3-model-release-receipt.json`.
- Deployed paid-site commit `b0be75c` as production
  `1ed7f4a7-bf50-4fbd-8d0f-5daac9199321`. At a 390px viewport it renders eight
  vertical row cards, no visible wide table and no horizontal overflow. A
  separate production DOM audit reconstructed both tables with rowspans and
  proved exact card parity for row order, labels and values.
- The authenticated privacy canary entered product `ZZ99999999` and LDL
  `987.6`. Browser-local evaluation emitted zero post-interaction requests,
  console errors, URL mutation or web-storage entries; neither sentinel reached
  telemetry or replay.
- GPT Pro re-audit returned `REPAIR`, while explicitly accepting the responsive
  layout, semantic parity, lifecycle gate, executable coverage and privacy.
  The sole remaining blocker is operational proof: the earlier deactivate and
  reactivate events were committed together, so no independent session could
  observe the disabled state. The next authorized remediation must perform a
  committed deactivate, fresh API/subscriber projection verification, then a
  separately committed reactivate and exact restoration verification. No schema
  redesign, reparse or model rebuild is indicated. Full response:
  `docs/audits/2026-07-29-dyslipidemia-future-version-r3-reaudit-response.md`.

## 2026-07-29 — Mechanical version promotion, shared rendering and audit loop

- Recorded Copper's governance directive as an executable contract:
  official publication acquisition triggers a deterministic single-clause
  version transaction; the previous latest text version becomes the immediate
  predecessor; the adjacent diff is generated in the same run; an audit agent
  may identify boundary cases but may not edit clause text or add frontend
  exceptions.
- Added v24 append-only tables for composed-block tagging inputs, exact
  terminology occurrences and adjacent diff hunks. Loader 1.3.0 activated run
  `b190b59e-6812-55d8-b5da-1ce64c13d5ee`: 406 source blocks, 406 scan
  receipts, six admitted terminology occurrences, one adjacent diff hunk and
  609 reimbursement links. Sealed fingerprint:
  `07518caac5b71bee1157c2d4a17773526ee3e4ab23d6b0a0847a1fd3e0878040`.
- Exported the same render plan and adjacent-version diff through Copper Panel.
  The API compiler accepts both current split-file and announced-ODT locator
  shapes. Condition parsing now covers measurement thresholds and durations
  such as `LDL-C≧55mg/dL`, `6~8週`, `每6個月` and `1~3個月內`.
  `scripts/doctor.py` verified live commit `d884e092bd0e`.
- Removed the paid reader's clause-specific condition regex. The exporter and
  browser now require exact source block identity, order and text parity before
  consuming the shared render plan. Addition-only transitions reject an
  invented removed side. The newest published version is titled
  `最新條文 2026.09.01`; the prior 2019.02.01 version and adjacent diff are
  collapsed historical disclosures.
- The adversarial browser audit found a rendering-boundary defect: Astro's
  scoped selectors did not apply to JavaScript-created nodes, so compound
  conditions fell back to the browser's yellow `mark` style and the closed
  116-product directory remained visually expanded. Converted the page reader
  stylesheet to page-local global CSS, added an explicit closed-details rule
  and regression assertion, then replayed all 145 access tests and the 69-route
  production build. At 390px the reader has one search field, a floating island,
  red compound-condition styling, closed product/history disclosures and
  `scrollWidth=clientWidth=390`.
- Pushed paid-site commit
  `a2ff58d3726399fbb8b2fc2a38ad50f12645b8d2`. The canonical deploy completed,
  and the subscriber sync performed a second independent deployment and
  authenticated artifact comparison. Production deployment:
  `b32fd9ff-4885-447f-9c68-0470893e5026`; projection fingerprint:
  `fcde763092b63cfe47315c33971549254abe96d015701f7873445a4e3c3a92b8`;
  live subscriber JSON SHA-256:
  `eb3a04288c8d9c3394b27634335b5a216155008f373e632f0ced387c6eb07aeb`.
- Updated the public workflow and agentic lessons: audit findings must be
  converted to parser/schema policy plus a regression test and whole-corpus
  replay. Unsupported source layouts remain visible as acquired notices and
  queued rule findings; they are never laundered into a successful projection
  by site-only code.

## 2026-07-29 — v25 clause-document normalization and exact diff repair

- Captured the first GPT Pro decision unchanged and reconciled every finding.
  The methodology now separates persistent Work identity from expression-local
  nodes, full expressions from patches, exact source text from display
  projections, physical table cells from logical carried values, and
  deterministic promotion from agentic anomaly review.
- Applied the additive v25 migration to production and activated sealed
  normalization run `16d5abd5-a8aa-5d35-8a4d-3e3edabb7598` plus exact-diff run
  `cc4acbaf-559d-5148-9773-f5f023e36561`. The normalized projection contains
  two expressions, 478 source blocks, 87 nodes, six tables and 486 cells.
- Replaced misleading one-sided component hunks with one Work-level exact
  expression diff. Node lineage stays separate: 83 of 85 lineage rows are
  explicitly unresolved instead of being labeled deletion or insertion.
  The exact expression diff replays both sides and contains seven segments;
  its material changes are insertion-only, so the display classification is
  `本版新增`.
- Ran the production mutation matrix. UPDATE, DELETE, INSERT, UPSERT, COPY,
  TRUNCATE and control-event mutation probes all failed with `P0001`; no probe
  wrote state. Then committed deactivation, observed a fresh API 503, committed
  reactivation in a separate transaction and proved byte-identical API
  restoration. Receipts are preserved under `docs/audits/`.
- Replayed all 495 Python tests: 488 passed and seven environment-gated tests
  skipped. The remaining release work is subscriber deployment/live visual
  verification followed by a second GPT Pro decision over the actual evidence.
- Added a lossless portable exporter. The active 20-table PG projection emitted
  2,238 canonical JSONL logical rows. A fresh SQLite 3.50.4 rebuild passed
  integrity check and exact per-table count/fingerprint parity; only JSONL and
  the builder are tracked, while the binary SQLite artifact remains
  reproducible output.

## 2026-07-29 — v25 post-verification closure

- Deployed and browser-verified the normalized reader through paid-site commit
  `3a4eb25ed7bc320b0d356c9388b342ca20ecb497`, production deployment
  `bafa486d-0854-4796-b833-27ac94f87381`. The authenticated artifact SHA-256 is
  `e00acb98c25b96ac5791c92ee4cab4616c63522601673fed083806c6f9c4b9d4`.
- Captured the full GPT Pro post-verification response unchanged. Pro accepted
  Work/Expression separation, source-span conservation, physical/logical table
  state, the Work-level exact diff, unresolved-node boundaries, mutation
  protection, committed recovery and portable parity. Verdict was `REPAIR`
  solely because the packet had not exposed the future Expression composition
  provenance.
- Inspected the sealed API and portable rows rather than changing canonical
  clause content. They already contained `source_complete` for the current
  Expression, `verified_composite` for the future Expression, composition hash,
  336 amendment blocks and 70 predecessor blocks.
- Added
  `src/nhi_rule_history/clause_document_composition.py`, a deterministic
  fail-closed verifier. It recomputes the content-addressed manifest, assembly
  ranges, source spans, omitted-remainder exclusion, predecessor binding,
  complete text, exact diff and API/JSONL/SQLite parity. The generated receipt
  is
  `docs/audits/2026-07-29-clause-normalization-v25-composition-verification.json`.
- Added explicit SQLite `foreign_key_check` to the portable builder and a
  supplementary-plane／combining-mark offset fixture. Replayed 496 tests:
  489 passed, seven environment-gated skips, zero failures.
- Sent the single evidence delta to the same GPT Pro conversation. Pro stated
  the sole Major was closed and returned `PASS`. Captured the response and
  disposition in
  `docs/audits/2026-07-29-clause-normalization-v25-post-verification-reconciliation.md`.
- Updated `docs/clause-normalization-and-diff.md`: a verified composite now has
  an explicit content-addressed manifest identity, versioned separator,
  scalar/UTF-8 assembly ranges, omitted-marker boundary, predecessor block
  proof and cross-projection verification command.
- Scope remained bounded. No claim was made that all historical NHI clauses are
  reconstructed; the PASS applies to the 2.6.1 v25 canary and method.

- 2026-10-30 (card #3686): diff cards fold nested 「下表所列項目」 product lists into their comparison cell (表列品項 rows); PG generator_version nhi-rule-history/diff-cards-pg/1.1.0; committed publications byte-identical; 1150671962 now 15 cards (its lists are new, all + rows), no cap.
