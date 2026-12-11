// DESCRIPCIÓN: Cliente HTTP centralizado para consumir la API de VetCare.
//              Adjunta automáticamente el token JWT en el encabezado
//              Authorization y traduce errores HTTP a mensajes legibles.

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api/v1";

/**
 * Ejecuta una petición fetch contra el backend de VetCare.
 * @param {string} endpoint - Ruta relativa (ej. "/auth/login", "/mascotas").
 * @param {object} options - Opciones estándar de fetch (method, body, headers).
 */
export async function apiFetch(endpoint, options = {}) {
  // Recupera el token JWT guardado tras iniciar sesión
  const token = localStorage.getItem("vetcare_token");

  // Construye las cabeceras enviando JSON y el token Bearer si existe
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers,
  });

  // Intenta parsear la respuesta JSON; si viene vacía, devuelve null
  const data = await response.json().catch(() => null);

  // Si el backend responde 400, 401, 403, 404, etc., lanza un Error con el detalle
  if (!response.ok) {
    const mensaje = data?.detail || `Error HTTP ${response.status}`;
    throw new Error(typeof mensaje === "string" ? mensaje : JSON.stringify(mensaje));
  }

  return data;
}