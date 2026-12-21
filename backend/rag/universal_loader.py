import json
import os

import pandas as pd
from langchain_community.document_loaders import (
    Docx2txtLoader,
    PyPDFLoader,
    TextLoader,
)
from langchain_core.documents import Document


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".docx", ".json", ".csv"}


def load_document_file(file_path, uploaded=False):
    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        documents = PyPDFLoader(file_path).load()
    elif extension == ".txt":
        documents = TextLoader(file_path).load()
    elif extension == ".docx":
        documents = Docx2txtLoader(file_path).load()
    elif extension == ".json":
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        documents = [
            Document(
                page_content=json.dumps(data, indent=2),
                metadata={},
            )
        ]
    elif extension == ".csv":
        dataframe = pd.read_csv(file_path)
        documents = [
            Document(
                page_content=dataframe.to_string(),
                metadata={},
            )
        ]
    else:
        return []

    for document in documents:
        document.metadata["source"] = os.path.basename(file_path)
        if uploaded:
            document.metadata["uploaded"] = True

    return documents


def load_all_documents():
    documents = []

    folders = {
        "pdfs": "knowledge_base/pdfs",
        "txt": "knowledge_base/txt",
        "docx": "knowledge_base/docx",
        "jsons": "knowledge_base/jsons",
        "csvs": "knowledge_base/csvs",
        "uploads": "knowledge_base/uploads",
    }

    for folder in folders.values():
        os.makedirs(folder, exist_ok=True)

    for category, folder in folders.items():
        for filename in sorted(os.listdir(folder)):
            file_path = os.path.join(folder, filename)
            extension = os.path.splitext(filename)[1].lower()

            if (
                not os.path.isfile(file_path)
                or extension not in SUPPORTED_EXTENSIONS
            ):
                continue

            documents.extend(
                load_document_file(
                    file_path,
                    uploaded=category in {"docx", "uploads"},
                )
            )

    print("\n========== DOCUMENTS LOADED ==========")

    for document in documents:
        print(document.metadata)

    print("======================================\n")

    return documents
