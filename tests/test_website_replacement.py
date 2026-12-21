import os
import tempfile
import unittest

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from backend.rag.vector_store import replace_website_documents


class TestEmbeddings(Embeddings):
    def embed_documents(self, texts):
        return [
            [
                float(len(text) or 1),
                float(sum(map(ord, text)) or 1),
            ]
            for text in texts
        ]

    def embed_query(self, text):
        return self.embed_documents([text])[0]


class WebsiteReplacementTests(unittest.TestCase):
    def test_replaces_websites_and_preserves_other_sources(self):
        embeddings = TestEmbeddings()
        initial_documents = [
            Document(
                page_content="Old website content",
                metadata={"source": "https://first.example"},
            ),
            Document(
                page_content="Company content",
                metadata={"source": "company.txt"},
            ),
            Document(
                page_content="Uploaded content",
                metadata={"source": "resume.docx", "uploaded": True},
            ),
        ]
        new_website = Document(
            page_content="New website content",
            metadata={"source": "https://second.example"},
        )

        with tempfile.TemporaryDirectory() as directory:
            previous_directory = os.getcwd()
            try:
                os.chdir(directory)
                FAISS.from_documents(
                    initial_documents,
                    embeddings,
                ).save_local("vector_store")

                replace_website_documents([new_website], embeddings)

                store = FAISS.load_local(
                    "vector_store",
                    embeddings,
                    allow_dangerous_deserialization=True,
                )
                sources = {
                    store.docstore.search(document_id).metadata["source"]
                    for document_id in store.index_to_docstore_id.values()
                }
            finally:
                os.chdir(previous_directory)

        self.assertIn("https://second.example", sources)
        self.assertNotIn("https://first.example", sources)
        self.assertIn("company.txt", sources)
        self.assertIn("resume.docx", sources)


if __name__ == "__main__":
    unittest.main()
