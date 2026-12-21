import { FaComments } from "react-icons/fa";
import UploadPanel from "./UploadPanel";
import WebsiteInput from "./WebsiteInput";

export default function Sidebar({
  clearChat,
  onWebsiteChanged,
}) {
  return (
    <aside className="app-sidebar">
      <div className="brand">
        <span className="brand-mark">
          <img src="/industry-ai-logo.jpg" alt="" />
        </span>
        <span>RAG AI</span>
      </div>

      <nav className="sidebar-nav" aria-label="Main navigation">
        <button
          className="sidebar-nav-item is-active"
          onClick={clearChat}
          type="button"
        >
          <FaComments aria-hidden="true" />
          <span>New chat</span>
        </button>
      </nav>

      <div className="sidebar-divider" />

      <section className="knowledge-tools">
        <h2>Knowledge sources</h2>
        <UploadPanel />
        <WebsiteInput onWebsiteChanged={onWebsiteChanged} />
      </section>

      <p className="sidebar-footer">Ask questions about your knowledge base</p>
    </aside>
  );
}