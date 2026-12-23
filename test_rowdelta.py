import csv
import tempfile
import unittest
from pathlib import Path
from rowdelta import compare


class ComparisonTests(unittest.TestCase):
    def test_inventory(self):
        root = Path(__file__).parent
        self.assertEqual(compare(root / "before.csv", root / "after.csv", "sku"),
                         {"added": ["004"], "removed": ["002"],
                          "changed": {"001": {"stock": {"from": "12", "to": "10"}}}})

    def test_reordering_and_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder) / "a", Path(folder) / "b"
            a.write_text('id,name\n1,"a,b"\n2,c', encoding="utf8")
            b.write_text('name,id\nc,2\n"a,b",1', encoding="utf-8-sig")
            self.assertFalse(any(compare(a, b, "id").values()))
            for data in ["id,name\n1,x\n1,y", "id,name\n,x", "id,id", "id,name\n1",
                         "id,name\n1,c,d", "id,other", "other,name", 'id,name\n1,"x']:
                error = csv.Error if '"' in data else ValueError
                with self.subTest(data=data), self.assertRaises(error):
                    b.write_text(data, encoding="utf8")
                    compare(a, b, "id")
