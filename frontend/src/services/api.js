import axios from "axios";

const API = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
});

export const sendMessage = async (message) => {
  const response = await API.get("/chat", {
    params: {
      query: message,
    },
  });

  return response.data.answer;
};

export const clearChatMemory = async () => {
  await API.post("/clear-chat");
};

export const uploadDocument = async (file) => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await API.post("/upload", formData);
  return response.data;
};

export const listUploadedDocuments = async () => {
  const response = await API.get("/uploads");
  return response.data.files;
};

export const removeUploadedDocument = async (filename) => {
  const response = await API.delete("/uploads", {
    params: { filename },
  });
  return response.data;
};