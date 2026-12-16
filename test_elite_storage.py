import tempfile
import unittest
from pathlib import Path
from elite_storage import ExportVault, message_chunks, classify_http_status, decode_uploaded_txt, parse_inline_txt_command

class VaultTests(unittest.TestCase):
    def test_private_history_and_deduplication(self):
        with tempfile.TemporaryDirectory() as directory:
            vault = ExportVault(Path(directory) / "test.sqlite3")
            digest = vault.save(1, "sample", "Authorized sample text")
            vault.save(1, "sample", "Authorized sample text")
            self.assertEqual(len(vault.history(1)), 1)
            self.assertEqual(vault.history(2), [])
            self.assertIsNone(vault.retrieve(2, "sample", digest))
            self.assertEqual(vault.retrieve(1, "sample", digest), "Authorized sample text")
            with self.assertRaises(ValueError):
                vault.save(1, "sample", " ")

    def test_chunks(self):
        original = "a" * 8000
        chunks = message_chunks(original)
        self.assertEqual("".join(chunks), original)
        self.assertTrue(all(len(chunk) <= 3500 for chunk in chunks))

    def test_user_txt_import_validation(self):
        sample = decode_uploaded_txt("notes.TXT", b"\xef\xbb\xbfOriginal notes")
        self.assertEqual(sample, "Original notes")
        for name, data in [
            ("notes.pdf", b"Example"), ("notes.txt", b""),
            ("notes.txt", b"\x00binary"), ("notes.txt", b"not valid \xff"),
            ("notes.txt", b"a" * (1_048_576 + 1)),
        ]:
            with self.subTest(name=name, size=len(data)):
                with self.assertRaises(ValueError):
                    decode_uploaded_txt(name, data)

    def test_one_message_txt_save_command(self):
        self.assertEqual(
            parse_inline_txt_command("Test Notes | Hello Test TXT"),
            ("Test Notes", "Hello Test TXT")
        )
        self.assertIsNone(parse_inline_txt_command("Test Notes"))
        self.assertEqual(
            parse_inline_txt_command("Math | formula 1 | formula 2"),
            ("Math", "formula 1 | formula 2")
        )
        for invalid in ["| text", "Course | ", "Course | " + "a" * (1_048_576 + 1)]:
            with self.subTest(invalid=invalid[:30]):
                with self.assertRaises(ValueError):
                    parse_inline_txt_command(invalid)

    def test_errors(self):
        self.assertEqual(classify_http_status(401), "TOKEN_EXPIRED_OR_INVALID")
        self.assertEqual(classify_http_status(403), "ACCESS_DENIED")
        self.assertEqual(classify_http_status(429), "RATE_LIMIT")

if __name__ == "__main__":
    unittest.main()
