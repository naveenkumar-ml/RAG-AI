import tempfile
import unittest
from pathlib import Path

from backend.main import clear_persisted_project_data


class StartupCleanupTests(unittest.TestCase):
    def test_clears_knowledge_and_index_files_but_preserves_folders(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            project_root = Path(temporary_directory)
            company_file = project_root / "knowledge_base" / "txt" / "company.txt"
            upload_file = project_root / "knowledge_base" / "uploads" / "file.pdf"
            index_file = project_root / "vector_store" / "index.faiss"
            documentation_file = project_root / "docs" / "screenshots" / "home.png"

            for path in (
                company_file,
                upload_file,
                index_file,
                documentation_file,
            ):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("test data", encoding="utf-8")

            clear_persisted_project_data(project_root)

            self.assertFalse(company_file.exists())
            self.assertFalse(upload_file.exists())
            self.assertFalse(index_file.exists())
            self.assertTrue((project_root / "knowledge_base" / "txt").is_dir())
            self.assertTrue((project_root / "vector_store").is_dir())
            self.assertTrue(documentation_file.exists())


if __name__ == "__main__":
    unittest.main()
