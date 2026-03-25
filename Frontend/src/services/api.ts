import { AxiosInstance } from "axios";

// Payload type for waste submissions
export interface WasteSubmissionPayload {
  waste_type: string;
  weight_kg: number;
}

// ✅ Submit waste
export const submitWaste = async (
  payload: WasteSubmissionPayload,
  authAxios: AxiosInstance
) => {
  const response = await authAxios.post("/submissions/", payload);
  return response.data;
};

// ✅ Fetch user stats (dashboard info)
export const getUserStats = async (userId: number, authAxios: AxiosInstance) => {
  const response = await authAxios.get(`/dashboard/${userId}/`);
  return response.data; // { totalPoints, totalWeight, progress, currentGoal, ... }
};

// ✅ Fetch leaderboard
export const getLeaderboard = async (authAxios: AxiosInstance) => {
  const response = await authAxios.get("/leaderboard/");
  return response.data; // [{ userId, name, totalPoints, totalWeight, rank }]
};

// ✅ Fetch current user info
export const getMe = async (authAxios: AxiosInstance) => {
  const response = await authAxios.get("/me/");
  return response.data; // { id, username, email, date_joined }
};

// ✅ Download certificate (with correct filename)
export const downloadCertificate = async (authAxios: AxiosInstance) => {
  const response = await authAxios.get("/certificate/", {
    responseType: "blob", // PDF comes as binary
  });

  // Extract filename from headers
  const contentDisposition = response.headers["content-disposition"];
  let filename = "certificate.pdf";
  if (contentDisposition) {
    const match = contentDisposition.match(/filename="(.+)"/);
    if (match?.[1]) filename = match[1];
  }

  // Trigger file download
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", filename);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url); // cleanup
};
