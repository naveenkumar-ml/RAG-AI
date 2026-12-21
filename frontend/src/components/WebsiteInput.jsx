import { useState } from "react";
import { ingestWebsite } from "../services/websiteApi";
import { toast } from "react-toastify";
function WebsiteInput({ onWebsiteChanged }) {
  const [url, setUrl] = useState("");
  const [status, setStatus] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async () => {
    if (!url.trim() || isSubmitting) return;

    try {
      setIsSubmitting(true);
      setStatus("Indexing website...");

      const result = await ingestWebsite(url);

      toast.success(result.message);
      setStatus(result.message);

      setUrl("");
      onWebsiteChanged();
    } catch (error) {
      toast.error("Failed to index website");
      setStatus("Failed to index website");
      console.error(error);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <section className="website-ingest">
      <h3>Add a website</h3>
      <div className="website-box">
        <input
          type="url"
          placeholder="https://example.com"
          value={url}
          onChange={(event) => setUrl(event.target.value)}
          aria-label="Website URL"
        />
        <button
          onClick={handleSubmit}
          disabled={!url.trim() || isSubmitting}
          type="button"
        >
          {isSubmitting ? "Adding..." : "Add website"}
        </button>
      </div>
      {status && (
        <p className="website-status">{status}</p>
      )}
    </section>
  );
}

export default WebsiteInput;