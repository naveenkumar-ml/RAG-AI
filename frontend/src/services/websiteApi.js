import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export const ingestWebsite = async (url) => {
  const response = await axios.post(
    `${API_URL}/ingest-website`,
    null,
    {
      params: { url }
    }
  );

  return response.data;
};