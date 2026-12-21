import { useCallback, useEffect, useState } from "react";
import { FaTrash } from "react-icons/fa";
import { useDropzone } from "react-dropzone";
import { toast } from "react-toastify";
import {
  listUploadedDocuments,
  removeUploadedDocument,
  uploadDocument,
} from "../services/api";

export default function UploadPanel() {
  const [status, setStatus] = useState("");
  const [documents, setDocuments] = useState([]);
  const [isLoadingDocuments, setIsLoadingDocuments] = useState(true);
  const [deletingFilename, setDeletingFilename] = useState("");

  const refreshDocuments = useCallback(async () => {
    try {
      setDocuments(await listUploadedDocuments());
    } catch (error) {
      console.error("Could not load uploaded documents:", error);
      toast.error("Could not load uploaded documents.");
    } finally {
      setIsLoadingDocuments(false);
    }
  }, []);

  useEffect(() => {
    let isMounted = true;
    listUploadedDocuments()
      .then((files) => {
        if (isMounted) {
          setDocuments(files);
        }
      })
      .catch((error) => {
        console.error("Could not load uploaded documents:", error);
        toast.error("Could not load uploaded documents.");
      })
      .finally(() => {
        if (isMounted) {
          setIsLoadingDocuments(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  const onDrop = useCallback(async (acceptedFiles) => {
    if (!acceptedFiles || acceptedFiles.length === 0) {
      return;
    }

    const file = acceptedFiles[0];

    try {
      setStatus("Uploading and indexing...");
      const result = await uploadDocument(file);
      toast.success(result.message);
      setStatus(result.message);
      await refreshDocuments();
    } catch (error) {
      console.error("Upload error:", error);
      const message =
        error.response?.data?.detail || "Upload failed.";
      toast.error(message);
      setStatus(`Upload failed: ${message}`);
    }
  }, [refreshDocuments]);

  const removeDocument = async (filename) => {
    const confirmed = window.confirm(
      `Remove "${filename}" from the knowledge base?`,
    );
    if (!confirmed) {
      return;
    }

    try {
      setDeletingFilename(filename);
      const result = await removeUploadedDocument(filename);
      toast.success(result.message);
      setStatus("");
      await refreshDocuments();
    } catch (error) {
      console.error("Could not remove uploaded document:", error);
      const message =
        error.response?.data?.detail || "Could not remove the document.";
      toast.error(message);
    } finally {
      setDeletingFilename("");
    }
  };

  const {
    getRootProps,
    getInputProps,
    isDragActive,
  } = useDropzone({
    onDrop,
    multiple: false,
    accept: {
      "application/pdf": [".pdf"],
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
      "text/plain": [".txt"],
      "text/csv": [".csv"],
      "application/json": [".json"],
    },
  });

  return (
    <div className="upload-panel">
      <div
        {...getRootProps()}
        className={`upload-dropzone ${isDragActive ? "is-dragging" : ""}`}
      >
        <input {...getInputProps()} />
        <div className="upload-icon">📁</div>
        <p className="upload-title">Upload a document</p>
        <p className="upload-help">Drop here or browse</p>
        <p className="upload-formats">PDF · DOCX · TXT · CSV · JSON</p>
      </div>

      {status && (
        <div
          className={`upload-status ${
            status.toLowerCase().includes("failed") ? "is-error" : ""
          }`}
        >
          {status}
        </div>
      )}

      <div className="uploaded-documents">
        <div className="uploaded-documents-heading">
          <span>Uploaded documents</span>
          {!isLoadingDocuments && <span>{documents.length}</span>}
        </div>

        {isLoadingDocuments ? (
          <p className="uploaded-documents-empty">Loading documents...</p>
        ) : documents.length === 0 ? (
          <p className="uploaded-documents-empty">No uploaded documents yet.</p>
        ) : (
          <ul className="uploaded-documents-list">
            {documents.map((document) => (
              <li key={document.name} className="uploaded-document">
                <span className="uploaded-document-icon" aria-hidden="true">
                  📄
                </span>
                <span className="uploaded-document-name" title={document.name}>
                  {document.name}
                </span>
                <button
                  type="button"
                  className="remove-upload-button"
                  onClick={() => removeDocument(document.name)}
                  disabled={deletingFilename === document.name}
                  aria-label={`Remove ${document.name}`}
                  title={`Remove ${document.name}`}
                >
                  <FaTrash aria-hidden="true" />
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
