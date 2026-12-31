import tempfile
import unittest
from pathlib import Path

from depwitness import AuditError, audit


class MessageTests(unittest.TestCase):
    def fail_with(self, data, expected, name="x.csv", determinant=("a",)):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root, name)
            if data is not None:
                path.write_bytes(data)
            with self.assertRaises(AuditError) as caught:
                audit(path, determinant=list(determinant), dependent=["b"])
            self.assertEqual(str(caught.exception), expected)

    def test_missing_file_says_so(self):
        self.fail_with(None, "unreadable CSV input: No such file or directory")

    def test_bad_encoding(self):
        self.fail_with(b"a,b\n1,\xff\n", "invalid UTF-8 CSV input")

    def test_bad_quoting_names_the_line_and_no_cell(self):
        self.fail_with(b'a,b\n1,2\n"secret,3\n', "malformed CSV at line 3: unexpected end of data")

    def test_missing_columns_are_named(self):
        self.fail_with(
            b"b,c\n1,2\n",
            "selected column missing from header: 'a', 'z'",
            determinant=("a", "z"),
        )


if __name__ == "__main__":
    unittest.main()
