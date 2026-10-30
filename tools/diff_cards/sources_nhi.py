"""NHI 藥品給付規定 修訂對照表 → comparison-card documents.

Input: one official ODT 修訂對照表 per announcement (table 0: row 0 = 修訂後給付規定 |
原給付規定 header, the revised one optionally printed 建議修訂後給付規定; each later row = one
clause; cell 0 = after, cell 1 = before, "無" = new clause; a 通則 row, whose two cells open with the
藥品給付規定通則 heading, is one clause block per point it amends: 0.N). Later tables with a 修訂後X規定 |
原X規定 header (e.g. a revised 附表 form) are compared the same way; other tables are
multi-column forms and are only noted. A product list nested in a clause cell (columns 成分名稱 |
健保代碼 | 藥品名稱, or 健保代碼 | 藥品名稱: the 「下表所列項目」 table) is read as rows of that cell, one
paragraph per product, so the clause is compared with its list (see `list_rows`). Paragraphs come from the
owner block extractor (`nhi_rule_history.update.odt.extract_odt_blocks`), so the text is the same
deterministic source layer used for corpus admission.
"""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from nhi_rule_history.comparison_grammar import (
    GENERAL_PRINCIPLE_LABEL,
    is_general_principle_heading,
    is_none_cell,
    split_general_principle,
)
from nhi_rule_history.update.odt import extract_odt_blocks

from .core import (
    Block,
    Row,
    align,
    elide,
    hanging_indent_em,
    inline_changes,
    key,
    nfkc,
    para_range,
    verify_block,
)

CTX_FULL_MAX = 28  # unchanged paragraphs up to this length are shown in full on cards
EFFECTIVE_RE = re.compile(r"\(自(\d+)年(\d+)月(\d+)日生效\)")
CLAUSE_RE = re.compile(r"^(\d+(?:\.\d+)*)\.")
HEADER_RE = re.compile(r"^(?:建議)?修訂後(.+)規定$")  # the 2.6.1 notice prints 建議修訂後給付規定
LIST_LABEL = "表列品項"  # opens the paragraph made of each row of a nested product list
# Header cells (white space removed) of a nested product list -> the columns that hold (ingredient, code, name);
# None = the table has no such column.  Any other nested table is not read: it stays an extra table.
LIST_COLUMNS: dict[tuple[str, ...], tuple[int | None, int, int]] = {
    ("成分名稱", "健保代碼", "藥品名稱"): (0, 1, 2),
    ("健保代碼", "藥品名稱"): (None, 0, 1),
}


def squash(paragraphs: list[str]) -> str:
    """A cell on one line: its paragraphs joined, every run of white space (a tab or a line break too) one space."""
    return " ".join(" ".join(paragraphs).split())


def list_rows(grid: dict[tuple[int, int], list[str]]) -> list[str] | None:
    """One paragraph per product row of a nested list table: ``表列品項`` + ingredient + code + name.

    ``grid`` maps (row, cell) of the nested table to its paragraphs.  The header row must read one of
    ``LIST_COLUMNS`` and every body cell must lie inside those columns; any other table is no product list and
    gives None (it then stays an extra table).  The ingredient cell of a group is printed on its first row only
    (the later rows' cell is merged and empty), so a row without one takes the last ingredient seen; a table
    without that column has none.  White space inside a cell collapses to one space and nothing else changes:
    the displayed row is the source text, and the diff (``core.key``) ignores the spacing that the extraction
    leaves between the words of one notice and not of the other.  A row with neither code nor name makes no
    paragraph.
    """
    by_row: dict[int, dict[int, list[str]]] = defaultdict(dict)
    for (row, cell), paragraphs in grid.items():
        by_row[row][cell] = paragraphs
    header = by_row.get(0, {})
    names = tuple(re.sub(r"\s+", "", nfkc(squash(header[c]))) for c in sorted(header))
    columns = LIST_COLUMNS.get(names)
    if columns is None or sorted(header) != list(range(len(names))):
        return None
    ingredient_col, code_col, name_col = columns
    rows, ingredient = [], ""
    for row in sorted(r for r in by_row if r > 0):
        cells = by_row[row]
        if max(cells) >= len(names):
            return None
        if ingredient_col is not None:
            ingredient = squash(cells.get(ingredient_col, [])) or ingredient
        code, name = squash(cells.get(code_col, [])), squash(cells.get(name_col, []))
        if code or name:
            rows.append(" ".join(part for part in (LIST_LABEL, ingredient, code, name) if part))
    return rows


def nested_owners(payload: bytes, sha: str) -> dict[int, tuple[int, int, int]]:
    """(table, row, cell) of the top-level cell that holds each nested table.

    This is the announced overlay's own attribution of the nested table's paragraphs (its independent traversal
    of the ODT).  The block locators cannot say: in document order the end of one cell and the start of the next
    look alike.  A table whose paragraphs name two cells is left out, and so is every table when the overlay
    cannot read the file; those tables then stay extra tables, as they were before lists were read.
    """
    from nhi_rule_history.announced_notice import (
        AnnouncedNoticeError,
        read_odt_document,
    )

    try:
        document = read_odt_document(payload, artifact_sha256=sha)
    except AnnouncedNoticeError:
        return {}
    found: dict[int, set[tuple[int, int, int]]] = defaultdict(set)
    for paragraph in document.paragraphs:
        if paragraph.nested and paragraph.top_table_index is not None:
            found[paragraph.locator["table_index"]].add(
                (paragraph.top_table_index, paragraph.top_row_index, paragraph.top_cell_index))
    return {ti: next(iter(owners)) for ti, owners in found.items() if len(owners) == 1}


def attach_lists(payload: bytes, sha: str, cells: dict[tuple[int, int, int], list[str]],
                 parents: dict[int, int]) -> set[int]:
    """Fold nested product lists into the comparison cells that hold them; returns the tables folded.

    ``parents`` maps each candidate nested table, in document order, to the comparison table it sits in.  A
    candidate is folded when it is a product list (``list_rows``) and the overlay places it in a body-row cell
    of that comparison table's two columns that has text of its own.  Its rows are appended to that cell's
    paragraphs, after the cell's own and in document order, wherever the table sits inside the cell: the cell's
    own paragraphs keep their numbers and stay contiguous, so the overlay's patch text of a clause of this cell
    is still a run of them (the clause that holds the list is held back by the overlay as ``nested_table`` and
    has none).  Every other nested table is left to the caller as an extra table.
    """
    if not parents:
        return set()
    owners = nested_owners(payload, sha)
    folded: set[int] = set()
    for ti, parent in parents.items():
        owner = owners.get(ti)
        rows = list_rows({(r, c): paragraphs for (t, r, c), paragraphs in cells.items() if t == ti})
        if rows is None or owner is None:
            continue
        table, row, cell = owner
        if table != parent or row < 1 or cell not in (0, 1) or owner not in cells:
            continue
        cells[owner].extend(rows)
        folded.add(ti)
    return folded


def read_table(payload: bytes) -> dict[str, Any]:
    sha = hashlib.sha256(payload).hexdigest()
    blocks = extract_odt_blocks(payload, sha)
    paragraphs = [b["raw_text"] for b in blocks if b["locator"]["kind"] != "table_cell"]
    cells: dict[tuple[int, int, int], list[str]] = defaultdict(list)
    for b in blocks:
        loc = b["locator"]
        if loc["kind"] == "table_cell":
            cells[(loc["table_index"], loc["row_index"], loc["cell_index"])].append(b["raw_text"])
    first_order: dict[int, int] = {}
    parent_of: dict[int, int | None] = {}
    for b in blocks:
        loc = b["locator"]
        if loc["kind"] == "table_cell":
            ti = loc["table_index"]
            first_order[ti] = min(first_order.get(ti, loc["document_order"]), loc["document_order"])
            parent_of[ti] = loc["parent_table_index"]
    kinds: dict[int, str] = {}  # comparison table index -> its kind (給付, 附表, ...)
    others: list[int] = []
    for ti in sorted(first_order):
        h0, h1 = cells.get((ti, 0, 0), []), cells.get((ti, 0, 1), [])
        m = HEADER_RE.match(h0[0]) if len(h0) == 1 else None
        if not (m and h1 == [f"原{m.group(1)}規定"]):
            if ti == 0:
                raise ValueError(f"unexpected comparison-table header {(h0, h1)}")
            others.append(ti)
            continue
        kinds[ti] = m.group(1)
    # a product list nested in a clause cell is compared as rows of that cell; the other tables are only noted
    nested = {ti: parent_of[ti] for ti in sorted(others, key=first_order.__getitem__) if parent_of[ti] in kinds}
    folded = attach_lists(payload, sha, cells, nested)
    extra_tables = [ti for ti in others if ti not in folded]
    comparisons = []
    for ti, kind in kinds.items():
        title = None
        if ti:
            before = [b["raw_text"] for b in blocks if b["locator"]["kind"] != "table_cell"
                      and b["locator"]["document_order"] < first_order[ti] and b["raw_text"].startswith("附表")]
            title = before[-1] if before else None
        rows = sorted({k[1] for k in cells if k[0] == ti and k[1] > 0})
        comparisons.append({"index": ti, "kind": kind, "title": title,
                            "rows": [{"new": cells.get((ti, r, 0), []), "old": cells.get((ti, r, 1), [])} for r in rows]})
    if comparisons[0]["kind"] != "給付":
        raise ValueError("table 0 is not a 給付規定 comparison")
    clauses = comparisons[0]["rows"]
    effective = None
    for p in paragraphs:
        m = EFFECTIVE_RE.search(nfkc(p))
        if m:
            effective = f"{m.group(1)}/{int(m.group(2))}/{int(m.group(3))}"
    return {
        "sha256": sha,
        "byte_size": len(payload),
        "paragraphs": paragraphs,
        "clauses": clauses,
        "extra_comparisons": comparisons[1:],
        "extra_tables": extra_tables,
        "effective_roc": effective,
    }


def none_cell(cell: list[str]) -> bool:
    """A cell that only reads 無, (無) or （無）: a new clause in the original column, a deleted one in the revised.

    The announced overlay reads the same cell the same way (``comparison_grammar.is_none_cell``).
    """
    return len(cell) == 1 and is_none_cell(cell[0])


def general_principle_row(new: list[str], old: list[str]) -> bool:
    """A 通則 row: each column opens with the 藥品給付規定通則 heading (the overlay's grammar)."""
    return bool(new) and bool(old) and is_general_principle_heading(new[0]) and is_general_principle_heading(old[0])


def clause_id(first_paragraph: str) -> str:
    m = CLAUSE_RE.match(first_paragraph)
    if not m:
        raise ValueError(f"clause number not found: {first_paragraph[:40]}")
    return m.group(1)


def clause_rows(old: list[str], new: list[str]) -> list[Row]:
    rows: list[Row] = []
    for op in align(old, new):
        if op[0] == "ctx":
            i, j = op[1], op[2]
            text = new[j]
            rows.append(Row("ctx" if len(text) <= CTX_FULL_MAX else "ctxc", text, str(i + 1), str(j + 1),
                            indent_em=hanging_indent_em(text), covers_old=[i], covers_new=[j]))
        elif op[0] == "del":
            i = op[1]
            rows.append(Row("del", old[i], str(i + 1), "", indent_em=hanging_indent_em(old[i]), covers_old=[i]))
        elif op[0] == "add":
            j = op[1]
            rows.append(Row("add", new[j], "", str(j + 1), indent_em=hanging_indent_em(new[j]), covers_new=[j]))
        else:
            i, j = op[1], op[2]
            da, db, aa, ab = inline_changes(old[i], new[j])
            rows.append(Row("del", old[i], str(i + 1), "", da, hanging_indent_em(old[i]), aa, covers_old=[i], pair=i))
            rows.append(Row("add", new[j], "", str(j + 1), db, hanging_indent_em(new[j]), ab, covers_new=[j], pair=i))
    return rows


GENERAL_PRINCIPLE_PATH = f"藥品給付規定/{GENERAL_PRINCIPLE_LABEL}"


def general_principle_points(new: list[str], old: list[str]) -> list[tuple[int, list[str], list[str]]]:
    """(ordinal, original paragraphs, revised paragraphs) of every point a 通則 row amends, in row order.

    Both columns are cut by the announced overlay's own grammar (``comparison_grammar``), so a card is made
    for exactly the points the overlay projects.  The chapter heading and the paragraphs that only name an
    omitted range (``一、~三、(略)``) belong to no point and are shown on no card.  Raises ``ValueError``
    when a column cannot be cut or the two columns hold different points: such a row cannot name the
    patches its cards belong to.
    """
    cuts = {"revised": split_general_principle(new), "original": split_general_principle(old)}
    for name, cut in cuts.items():
        if cut.refusal:
            raise ValueError(f"{GENERAL_PRINCIPLE_LABEL}: the {name} column cannot be cut into points ({cut.refusal})")
    if cuts["revised"].codes != cuts["original"].codes:
        raise ValueError(f"{GENERAL_PRINCIPLE_LABEL}: the columns hold different points "
                         f"({', '.join(cuts['revised'].codes)} against {', '.join(cuts['original'].codes)})")
    return [(ordinal, old[o_start:o_end], new[start:end])
            for (ordinal, start, end), (_, o_start, o_end)
            in zip(cuts["revised"].points, cuts["original"].points, strict=True)]


def _clause_block(cid: str, path: str, old: list[str], new: list[str], fn: str, sort_key: tuple) -> Block:
    rows = clause_rows(old, new)
    block = Block(
        path=path,
        badge="新增" if not old else "修訂",
        badge_kind="a" if not old else "m",
        fn=fn,
        rows=rows,
        adds=sum(1 for r in rows if r.kind == "add"),
        dels=sum(1 for r in rows if r.kind == "del"),
        hunk_old=para_range(list(range(1, len(old) + 1)), "段"),
        hunk_new=para_range(list(range(1, len(new) + 1)), "段"),
        clause_id=cid,
    )
    block.sort_key = sort_key
    verify_block(block, old, new)
    return block


def planned_blocks(table: dict[str, Any], fn_labels: dict[str, str],
                   exclude: tuple = ()) -> list[tuple[Block, list[str], list[str]]]:
    """(block, original paragraphs, revised paragraphs) of every block, in block order.

    Table-0 clauses (minus editorially excluded ids), then the extra comparison tables.  A 通則 row is one
    clause block per point it amends (clause_id ``0.N``, path ``藥品給付規定/通則/0.N``, built from that point's
    original and revised paragraphs alone), in row order and sorted ahead of the numbered clauses on a cover.
    """
    planned: list[tuple[Block, list[str], list[str]]] = []
    parent_key: tuple = ()
    for clause in table["clauses"]:
        new = clause["new"]
        old = [] if none_cell(clause["old"]) else clause["old"]
        if general_principle_row(new, old):
            for ordinal, point_old, point_new in general_principle_points(new, old):
                cid = f"0.{ordinal}"
                if cid in exclude:
                    continue
                planned.append((_clause_block(cid, f"{GENERAL_PRINCIPLE_PATH}/{cid}", point_old, point_new,
                                              fn_labels.get(cid, ""), (0, ordinal)), point_old, point_new))
            continue
        cid = clause_id(new[0])
        parent_key = parent_key or tuple(int(x) for x in cid.split("."))
        if cid in exclude:
            continue
        if old and clause_id(old[0]) != cid:
            raise ValueError(f"clause number differs between columns: {cid} vs {old[0][:20]}")
        planned.append((_clause_block(cid, f"藥品給付規定/{cid}", old, new, fn_labels.get(cid, ""),
                                      tuple(int(x) for x in cid.split("."))), old, new))
    for extra in table.get("extra_comparisons", []):
        title = extra["title"] or f"附表（表{extra['index']}）"
        short, _, rest = title.partition(" ")
        for k, pair in enumerate(extra["rows"]):
            old, new = pair["old"], pair["new"]
            rows = clause_rows(old, new)
            block = Block(path=f"藥品給付規定/{short}", badge="修訂", badge_kind="m", fn=fn_labels.get(short, rest),
                          rows=rows, adds=sum(1 for r in rows if r.kind == "add"),
                          dels=sum(1 for r in rows if r.kind == "del"),
                          hunk_old=para_range(list(range(1, len(old) + 1)), "段"),
                          hunk_new=para_range(list(range(1, len(new) + 1)), "段"), clause_id=short)
            block.sort_key = parent_key + (9999, k)
            verify_block(block, old, new)
            planned.append((block, list(old), list(new)))
    return planned


def build_blocks(table: dict[str, Any], fn_labels: dict[str, str], exclude: tuple = ()) -> list[Block]:
    """Blocks for table-0 clauses (minus editorially excluded ids) and extra comparison tables."""
    return [block for block, _, _ in planned_blocks(table, fn_labels, exclude)]


FOLD_LEVELS = ({"keep": 1, "min_run": 4}, {"keep": 0, "min_run": 2})


def card_view(rows: list[Row], level: int = 0) -> list[Row]:
    """Card rows: folded context plus in-paragraph elision (copies; source rows stay whole).
    Level 1 folds every run of 2+ unchanged paragraphs (like `diff -U0`)."""
    import copy
    out = [copy.copy(r) for r in fold_context(rows, **FOLD_LEVELS[level])]
    elided_pairs = {r.pair for r in out if r.kind in ("del", "add") and elide(r) and r.pair >= 0}
    for r in out:  # an edited paragraph is elided on both sides or neither
        if r.pair in elided_pairs and not r.keep:
            elide(r, min_len=0)
    return out


def fold_context(rows: list[Row], keep: int = 1, min_run: int = 4) -> list[Row]:
    """Card view: collapse long runs of unchanged paragraphs to edge rows + one fold row."""
    out: list[Row] = []
    run: list[Row] = []

    def flush():
        if len(run) >= min_run:
            hidden = run[keep:len(run) - keep] if keep else list(run)
            out.extend(run[:keep])
            out.append(Row("fold", f"未修訂 {len(hidden)} 段",
                           covers_old=[i for r in hidden for i in r.covers_old],
                           covers_new=[j for r in hidden for j in r.covers_new]))
            out.extend(run[len(run) - keep:] if keep else [])
        else:
            out.extend(run)
        run.clear()

    for r in rows:
        if r.kind in ("ctx", "ctxc"):
            run.append(r)
        else:
            flush()
            out.append(r)
    flush()
    return out


def whitespace_only_changes(table: dict[str, Any]) -> int:
    n = 0
    for clause in table["clauses"]:
        old = [] if none_cell(clause["old"]) else clause["old"]
        if general_principle_row(clause["new"], old):  # only the points are compared, as on the cards
            pairs = [(point_old, point_new) for _, point_old, point_new in general_principle_points(clause["new"], old)]
        else:
            pairs = [(old, clause["new"])]
        for pair_old, pair_new in pairs:
            for op in align(pair_old, pair_new):
                if op[0] == "ctx" and pair_old[op[1]] != pair_new[op[2]]:
                    n += 1
    return n


def load_odt(path: Path) -> dict[str, Any]:
    return read_table(path.read_bytes())


__all__ = ["GENERAL_PRINCIPLE_PATH", "LIST_LABEL", "build_blocks", "card_view", "fold_context",
           "general_principle_points", "general_principle_row", "key", "list_rows", "load_odt", "none_cell",
           "planned_blocks", "read_table", "whitespace_only_changes"]
