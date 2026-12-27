"""python3 -m unittest test_generate"""
import contextlib
import copy
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

import docx

import generate

HERE = Path(__file__).parent
EXAMPLE = json.loads((HERE / "example-config.json").read_text(encoding="utf-8"))
# Statements that nobody may find in a report unless the config gives them.
CLAIM = re.compile("無異常|未發現|無未授權|■|PCI DSS|ISO 27|強制啟用|立即啟動")


def report(cfg):
    """Paragraphs and table rows of the generated report, and what the command prints."""
    with tempfile.TemporaryDirectory() as folder:
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            generate.generate_report(generate.deep_merge(generate.DEFAULTS, cfg), f"{folder}/r.docx")
        doc = docx.Document(f"{folder}/r.docx")
    lines = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            lines.append(" | ".join(dict.fromkeys(cell.text for cell in row.cells)))
    return lines, printed.getvalue()


class MissingFacts(unittest.TestCase):
    def test_an_empty_config_claims_nothing(self):
        lines, _ = report({})
        self.assertEqual([line for line in lines if CLAIM.search(line)], [])

    def test_every_missing_fact_is_listed_at_the_top(self):
        lines, printed = report({})
        for _, label in generate.REQUIRED_FACTS:
            self.assertIn(label, lines[0])
        self.assertIn("NOT READY TO SEND", printed)

    def test_the_nine_checks_stay_as_a_to_do_list(self):
        rows = [line for line in report({})[0] if re.match(r"\d \| ", line)]
        self.assertEqual(len(rows), 9)
        self.assertTrue(all("（待查核）" in row for row in rows))

    def test_every_missing_fact_is_marked_in_its_own_place(self):
        lines, _ = report({})
        for row in ("通報人：", "職稱：", "電話：", "Email：", "事件發生時間", "個資侵害之總筆數", "一般個_", "特種個_", "損害狀況", "個資侵害可能結果", "擬採通知當事人"):
            self.assertTrue(any(row in line and generate.UNVERIFIED in line for line in lines[1:]), row)

    def test_no_procedure_is_cited_unless_given(self):
        self.assertFalse(any(line in generate.DEFAULT_PROCEDURES for line in report({})[0]))

    def test_a_complete_config_gives_a_report_without_marks(self):
        lines, printed = report(EXAMPLE)
        self.assertNotIn("待查", " ".join(lines))
        self.assertNotIn("NOT READY", printed)

    def test_only_what_is_missing_is_listed(self):
        cfg = copy.deepcopy(EXAMPLE)
        cfg["damage"] = generate.UNVERIFIED
        del cfg["appendix"]["sections"]["audit_results"]
        lines, _ = report(cfg)
        self.assertEqual(lines[0].split("：")[1], "損害狀況、附錄五、排查結果")

    def test_zero_records_and_not_within_72_hours_are_facts(self):
        lines, _ = report({**EXAMPLE, "general_records": 0, "within_72_hours": False})
        self.assertTrue(any("□一般個_0_筆" in line for line in lines))
        self.assertTrue(any("□是  ■否" in line for line in lines))

    def test_not_within_72_hours_needs_a_reason(self):
        late = {**EXAMPLE, "within_72_hours": False}
        lines, printed = report({**late, "within_72_hours_reason": None})
        self.assertEqual(lines[0].split("：")[1], "超過七十二小時的理由")
        self.assertIn("NOT READY TO SEND", printed)
        self.assertTrue(any("■否" in line and generate.UNVERIFIED in line for line in lines[1:]))
        self.assertNotIn("NOT READY", report({**late, "within_72_hours_reason": "事後才發現"})[1])

    def test_a_kind_of_incident_outside_the_form_is_listed(self):
        lines, printed = report({**EXAMPLE, "incident_type": "外洩"})
        self.assertEqual(lines[0].split("：")[1], "事件發生種類")
        self.assertIn("NOT READY TO SEND", printed)
        for kind in generate.INCIDENT_TYPES:
            self.assertNotIn("NOT READY", report({**EXAMPLE, "incident_type": kind})[1])

    def test_an_unfinished_entry_in_a_list_counts_as_missing(self):
        cases = [
            ("audit_results", ["WAF", "2026/01/12", ""], "附錄五、排查結果"),
            ("audit_results", ["WAF", "2026/01/12", None], "附錄五、排查結果"),
            ("audit_results", ["WAF", "2026/01/12"], "附錄五、排查結果"),
            ("timeline", ["2026/01/12 15:00", ""], "附錄三、事件時間軸"),
            ("audit_procedures", "", "附錄五、內部管理程序"),
            ("conclusions", "", "附錄六、結論"),
            ("follow_up", None, "附錄七、後續措施"),
        ]
        for key, entry, label in cases:
            cfg = copy.deepcopy(EXAMPLE)
            cfg["appendix"]["sections"][key].append(entry)
            with self.subTest(key=key, entry=entry):
                lines, printed = report(cfg)
                self.assertEqual(lines[0].split("：")[1], label)
                self.assertIn("NOT READY TO SEND", printed)
                self.assertTrue(any(generate.UNVERIFIED in line for line in lines[1:]))
                self.assertFalse(any("None" in line for line in lines))

    def test_null_counts_as_missing_for_every_fact(self):
        for path, label in generate.REQUIRED_FACTS:
            cfg = copy.deepcopy(EXAMPLE)
            *parents, last = path.split(".")
            target = cfg
            for key in parents:
                target = target[key]
            target[last] = None
            with self.subTest(path):
                lines, _ = report(cfg)
                self.assertEqual(lines[0].split("：")[1], label)
                self.assertFalse(any("None" in line for line in lines))

    def test_the_ready_made_security_text_needs_a_request(self):
        cfg = copy.deepcopy(EXAMPLE)
        self.assertFalse(any("PCI DSS" in line for line in report(cfg)[0]))
        cfg["appendix"]["sections"]["security_architecture"] = "template"
        self.assertTrue(any("PCI DSS" in line for line in report(cfg)[0]))

    def test_the_sample_in_the_instructions_is_all_marks(self):
        sample = json.loads(re.search(r"```json\n(\{\n.*?\n\})\n```", (HERE / "SKILL.md").read_text(encoding="utf-8"), re.S).group(1))
        self.assertEqual(generate.missing_facts(sample), [label for _, label in generate.REQUIRED_FACTS])


if __name__ == "__main__":
    unittest.main()
