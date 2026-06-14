import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export const getTestData = async (filters: Record<string, unknown>, token: string) => {
  const response = await axios.get(`${API_URL}/test-data/`, {
    headers: { Authorization: `Bearer ${token}` },
    params: filters,
  });

  return response.data;
};

export const getAuditLogs = async (token: string) => {
  const response = await axios.get(`${API_URL}/logs/`, {
    headers: { Authorization: `Bearer ${token}` },
  });

  return response.data;
};

export const downloadTestReport = async (token: string) => {
  const response = await axios.get(`${API_URL}/test-data/report`, {
    headers: { Authorization: `Bearer ${token}` },
    responseType: "blob",
  });

  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", "test_report.pdf");
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
};
