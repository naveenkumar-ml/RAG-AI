export function clearStoredChatData() {
  localStorage.removeItem("chat_history");
  localStorage.removeItem("chat_sessions");
  localStorage.removeItem("active_session");
}