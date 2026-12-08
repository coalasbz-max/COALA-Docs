
const API_URL = "https://coala-docs.onrender.com";

export const api = {
    async getUsers(accessToken) {
    const response = await fetch(`${API_URL}/users/`, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(
        result.detail || "Impossible de récupérer les utilisateurs."
      );
    }

    return result;
  },
  async createUser(userData, accessToken) {
    const response = await fetch(`${API_URL}/users/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${accessToken}`,
      },
      body: JSON.stringify(userData),
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(
        result.detail || "Une erreur est survenue."
      );
    }

       return result;
  },

  async updateUser(userId, userData, accessToken) {
    const response = await fetch(`${API_URL}/users/${userId}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${accessToken}`,
      },
      body: JSON.stringify(userData),
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(
        result.detail || "Impossible de modifier l'utilisateur."
      );
    }

       return result;
  },

  async previewDocumentPdf(documentId, accessToken) {
    const response = await fetch(`${API_URL}/documents/preview-pdf`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${accessToken}`,
      },
      body: JSON.stringify({
        document_id: documentId,
      }),
    });

    if (!response.ok) {
      let message = "Impossible de convertir le document Word en PDF.";

      try {
        const result = await response.json();
        message = result.detail || message;
      } catch {
        // Conserver le message par défaut.
      }

      throw new Error(message);
    }

    return await response.blob();
  },
};