import os
from urllib.parse import urlsplit

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document


def build_vector_store(chunks, embeddings):

    index_path = os.path.join("vector_store", "index.faiss")

    if os.path.exists(index_path):
        db = FAISS.load_local(
            "vector_store",
            embeddings,
            allow_dangerous_deserialization=True
        )

        db.add_documents(chunks)

    else:

        db = FAISS.from_documents(
            chunks,
            embeddings
        )

    db.save_local("vector_store")

    return db


def replace_website_documents(chunks, embeddings):
    if not chunks:
        raise ValueError("Website contains no indexable content.")

    index_path = os.path.join("vector_store", "index.faiss")
    if os.path.exists(index_path):
        db = FAISS.load_local(
            "vector_store",
            embeddings,
            allow_dangerous_deserialization=True,
        )

        website_ids = []
        for document_id in db.index_to_docstore_id.values():
            document = db.docstore.search(document_id)
            if not isinstance(document, Document):
                continue

            source = document.metadata.get("source")
            if (
                isinstance(source, str)
                and urlsplit(source).scheme.lower() in {"http", "https"}
                and document.metadata.get("uploaded") is not True
            ):
                website_ids.append(document_id)

        if website_ids:
            db.delete(ids=website_ids)

        db.add_documents(chunks)
    else:
        db = FAISS.from_documents(chunks, embeddings)

    db.save_local("vector_store")
    return db


def remove_uploaded_document(filename, embeddings, include_legacy=False):
    index_path = os.path.join("vector_store", "index.faiss")
    if not os.path.exists(index_path):
        return 0

    db = FAISS.load_local(
        "vector_store",
        embeddings,
        allow_dangerous_deserialization=True,
    )

    ids_to_delete = []
    for document_id in db.index_to_docstore_id.values():
        document = db.docstore.search(document_id)
        if (
            isinstance(document, Document)
            and document.metadata.get("source") == filename
            and (
                document.metadata.get("uploaded") is True
                or include_legacy
            )
        ):
            ids_to_delete.append(document_id)

    if ids_to_delete:
        db.delete(ids=ids_to_delete)
        db.save_local("vector_store")

    return len(ids_to_delete)