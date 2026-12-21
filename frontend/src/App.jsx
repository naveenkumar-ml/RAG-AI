import { useEffect, useState } from "react";
import { toast, ToastContainer } from "react-toastify";
import { FaRobot } from "react-icons/fa";
import "react-toastify/dist/ReactToastify.css";
import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";
import { clearChatMemory } from "./services/api";
import { clearStoredChatData } from "./utils/chatSessions";

function App() {

  const [chatKey, setChatKey] = useState(0);

  const resetBackendChat = () => {
    clearChatMemory().catch((error) => {
      console.error("Failed to clear backend chat history:", error);
      toast.error("Could not clear previous chat history.");
    });
  };

  useEffect(() => {
    resetBackendChat();
  }, []);

  const clearChatView = () => {
    clearStoredChatData();
    setChatKey((prev) => prev + 1);
  };

  const clearChat = () => {
    clearChatView();
    resetBackendChat();
  };

  return (
    <div className="app-shell">
      <Sidebar
        clearChat={clearChat}
        onWebsiteChanged={clearChatView}
      />

      <main className="workspace">
        <header className="workspace-header">
          <div className="breadcrumbs">
            <strong>RAG AI</strong>
          </div>
          <div className="profile-badge" aria-hidden="true">
            <FaRobot />
          </div>
        </header>

        <section className="chat-stage">
        <ChatWindow
          key={chatKey}
        />
        </section>
      </main>
      <ToastContainer
        position="bottom-right"
        autoClose={3000}
      />
    </div>
  );
}

export default App;