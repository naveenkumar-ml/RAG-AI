import { useState, useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";
import { sendMessage } from "../services/api";
import LoadingDots from "./LoadingDots";
import ExportChatButton from "./ExportChatButton";
import { typeWriter } from "../utils/typewriter";
import { FaArrowUp } from "react-icons/fa";

export default function ChatWindow() {

  const [messages, setMessages] = useState(() => {

    try {

      const saved =
        localStorage.getItem(
          "chat_history"
        );

      return saved
        ? JSON.parse(saved)
        : [];

    } catch {

      return [];

    }

  });

  const [input, setInput] = useState("");

  const [loading, setLoading] = useState(false);

  const messagesEndRef = useRef(null);

  useEffect(() => {

    localStorage.setItem(
      "chat_history",
      JSON.stringify(messages)
    );

  }, [messages]);

  useEffect(() => {

    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });

  }, [messages, loading]);

  const handleSend = async () => {

    const userMessage = input;

    if (!userMessage.trim()) return;

    setMessages((prev) => [
      ...prev,
      {
        sender: "user",
        text: userMessage,
      },
    ]);

    setInput("");

    setLoading(true);

    try {

      const answer =
        await sendMessage(
          userMessage
        );

      let botMessageIndex;

      setMessages((prev) => {

        botMessageIndex =
          prev.length;

        return [
          ...prev,
          {
            sender: "bot",
            text: "",
          },
        ];

      });

      await typeWriter(
        answer,
        (currentText) => {

          setMessages((prev) => {

            const updated =
              [...prev];

            if (
              updated[
                botMessageIndex
              ]
            ) {

              updated[
                botMessageIndex
              ] = {
                sender: "bot",
                text: currentText,
              };

            }

            return updated;

          });

        },
        5
      );

    } catch (error) {

      console.error(
        "Frontend Error:",
        error
      );

      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text:
            "Error connecting to backend.",
        },
      ]);

    } finally {

      setLoading(false);

    }
  };

  const composer = (
    <form
      className="chat-composer"
      onSubmit={(event) => {
        event.preventDefault();
        handleSend();
      }}
    >
      <input
        type="text"
        value={input}
        onChange={(event) => setInput(event.target.value)}
        placeholder="New chat in RAG AI"
        aria-label="Ask RAG AI"
      />
      <button type="submit" aria-label="Send message">
        <FaArrowUp aria-hidden="true" />
      </button>
    </form>
  );

  return (
    <section className="chat-panel">
      <div className="chat-toolbar">
        {messages.length > 0 && (
          <ExportChatButton messages={messages} />
        )}
      </div>

      {messages.length === 0 ? (
        <div className="welcome-state">
          <div className="welcome-content">
            <div className="assistant-avatar">
              <img
                src="/industry-ai-logo.jpg"
                alt="RAG AI assistant"
              />
            </div>
            <p>How can I help you today?</p>
            {composer}
          </div>
        </div>
      ) : (
        <>
          <div className="chat-conversation">
            {messages.map((msg, index) => (
              <MessageBubble
                key={index}
                message={msg.text}
                sender={msg.sender}
              />
            ))}

            {loading && (
              <div className="my-4 flex justify-start">
                <div className="bg-white border border-gray-200 rounded-2xl px-4 py-3 shadow-sm">
                  <div className="text-xs font-semibold text-blue-600 mb-2">
                    RAG AI
                  </div>
                  <LoadingDots />
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
          {composer}
        </>
      )}
    </section>
  );
}