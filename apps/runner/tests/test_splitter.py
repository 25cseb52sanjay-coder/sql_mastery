import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.splitter import split_sql_statements


class TestSplitSqlStatements(unittest.TestCase):
    def test_basic_statements(self) -> None:
        sql = "SELECT 1; SELECT 2;  \n  "
        self.assertEqual(split_sql_statements(sql), ["SELECT 1", "SELECT 2"])

    def test_ignores_semicolon_in_strings_and_identifiers(self) -> None:
        sql = (
            "SELECT 'a;b', \"c;d\", `e;f`;"
            "SELECT 'it''s;still a string';"
            "SELECT 'escaped\\';still string';"
        )
        stmts = split_sql_statements(sql)
        self.assertEqual(len(stmts), 3)
        self.assertEqual(stmts[0], "SELECT 'a;b', \"c;d\", `e;f`")
        self.assertEqual(stmts[1], "SELECT 'it''s;still a string'")
        self.assertEqual(stmts[2], "SELECT 'escaped\\';still string'")

    def test_ignores_comments_and_comment_only_chunks(self) -> None:
        sql = """
        -- leading comment; not a split
        # hash comment; also not a split
        /* block comment;
           still comment */
        SELECT 1;
        -- trailing comment only
        """
        self.assertEqual(len(split_sql_statements(sql)), 1)
        self.assertIn("SELECT 1", split_sql_statements(sql)[0])

    def test_delimiter_for_stored_procedure(self) -> None:
        sql = """
        DELIMITER //
        CREATE PROCEDURE greet()
        BEGIN
          SELECT 'Hello; World';
        END //
        DELIMITER ;
        CALL greet();
        """
        stmts = split_sql_statements(sql)
        self.assertEqual(len(stmts), 2)
        self.assertTrue(stmts[0].startswith("CREATE PROCEDURE greet()"))
        self.assertTrue(stmts[0].endswith("END"))
        self.assertEqual(stmts[1], "CALL greet()")

    def test_handles_missing_trailing_semicolon(self) -> None:
        self.assertEqual(split_sql_statements("SELECT * FROM users"), ["SELECT * FROM users"])

    def test_handles_empty_input(self) -> None:
        self.assertEqual(split_sql_statements("   \n\t  "), [])


if __name__ == "__main__":
    unittest.main()
