"""Offline tests for scripts/fetch_notion_db.py (no network). Run: python3 -m unittest discover tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "shukatsu-radar", "scripts"))
import fetch_notion_db as f  # noqa: E402

COLL = "coll-1"
SCHEMA = {
    "title": {"name": "イベント名", "type": "title"},
    "a": {"name": "対象者", "type": "multi_select"},
    "b": {"name": "締め切り", "type": "date"},
    "c": {"name": "募集状況", "type": "select"},
    "d": {"name": "作成日時", "type": "created_time"},
}


def block(props, parent=COLL):
    return {"parent_id": parent, "properties": props}


class MatchesGrad(unittest.TestCase):
    def test_accepts(self):
        for target in ["", "28卒", "27卒,28卒,29卒", "全学年", "学年不問", "2028年卒", "2028年3月卒",
                       "26卒以降", "大学院生", "28卒,大学生、大学院生"]:
            self.assertTrue(f.matches_grad(target, "28"), target)

    def test_rejects(self):
        for target in ["27卒", "29卒,30卒", "2027年卒", "128卒", "29卒以降"]:
            self.assertFalse(f.matches_grad(target, "28"), target)


class BlockToRow(unittest.TestCase):
    def test_normal_row(self):
        row = f.block_to_row(block({
            "title": [["冬インターン"]],
            "a": [["28卒"]],
            "b": [["‣", [["d", {"start_date": "2026-11-01"}]]]],
            "d": [["ignored"]],
        }), SCHEMA, COLL)
        self.assertEqual(row, {"イベント名": "冬インターン", "対象者": "28卒", "締め切り": "2026-11-01"})

    def test_untitled_row_dropped(self):
        self.assertIsNone(f.block_to_row(block({"c": [["募集中"]]}), SCHEMA, COLL))

    def test_unknown_properties_dropped(self):
        # 2026 incident: a résumé stored in properties that are not in the schema
        self.assertIsNone(f.block_to_row(block({"a[KT": [["someone@example.com"]], "|;OP": [["090-0000-0000"]]}),
                                         SCHEMA, COLL))
        row = f.block_to_row(block({"title": [["x"]], "zz": [["secret"]]}), SCHEMA, COLL)
        self.assertEqual(row, {"イベント名": "x"})

    def test_other_collection_dropped(self):
        self.assertIsNone(f.block_to_row(block({"title": [["x"]]}, parent="other"), SCHEMA, COLL))


class FilterRows(unittest.TestCase):
    ROWS = [
        {"イベント名": "late", "締め切り": "2026-12-01", "募集状況": "募集中", "_notion": "https://n/1"},
        {"イベント名": "past", "締め切り": "2026-01-01", "募集状況": "募集中", "_notion": "https://n/2"},
        {"イベント名": "closed", "締め切り": "2026-12-01", "募集状況": "終了", "_notion": "https://n/3"},
        {"イベント名": "27", "対象者": "27卒", "_notion": "https://n/4"},
        {"イベント名": "rolling", "募集状況": "通年", "_notion": "https://n/5",
         "エントリーはこちらから": "https://co.example/entry"},
        {"イベント名": "soon", "締め切り": "2026-10-25", "_notion": "https://n/6"},
    ]

    def names(self, rows):
        return [r["イベント名"] for r in rows]

    def test_filters_and_sort(self):
        rows = f.filter_rows(self.ROWS, "締め切り", grad="28", open_only=True, deadline_after="2026-10-19")
        self.assertEqual(self.names(rows), ["soon", "late", "rolling"])

    def test_seen_matches_any_link(self):
        seen = "https://n/1\n| x | [entry](https://co.example/entry) |"
        rows = f.filter_rows(self.ROWS, "締め切り", grad="28", open_only=True,
                             deadline_after="2026-10-19", seen_text=seen)
        self.assertEqual(self.names(rows), ["soon"])


class Compact(unittest.TestCase):
    def test_trims(self):
        row = f.compact({"イベント名": "a" * 300, "内容": "dropped", "_notion": "u", "場所": ""})
        self.assertEqual(set(row), {"イベント名", "_notion"})
        self.assertEqual(len(row["イベント名"]), f.COMPACT_TEXT_LIMIT + 1)


if __name__ == "__main__":
    unittest.main()
