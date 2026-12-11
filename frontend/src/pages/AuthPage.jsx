// ============================================================================
// ARCHIVO: frontend/src/pages/AuthPage.jsx
// DESCRIPCIÓN: Pantalla de autenticación con diseño dividido (split-screen),
//              pestañas para alternar entre Iniciar Sesión y Registro de
//              Propietarios, y opción para mostrar/ocultar contraseña.
// ============================================================================

import { useState } from "react";
import { apiFetch } from "../api/client";

export default function AuthPage({ onLoginSuccess }) {
  // Controla si está activa la pestaña de registro (true) o de login (false)
  const [modoRegistro, setModoRegistro] = useState(false);

  // Controla la visibilidad en texto plano de la contraseña
  const [verPassword, setVerPassword] = useState(false);

  // Campos del formulario
  const [nombre, setNombre] = useState("");
  const [correo, setCorreo] = useState("");
  const [password, setPassword] = useState("");

  // Mensajes de estado y bandera de envío
  const [error, setError] = useState("");
  const [mensaje, setMensaje] = useState("");
  const [cargando, setCargando] = useState(false);

  // Cambia de pestaña limpiando alertas previas
  const cambiarTab = (esRegistro) => {
    setModoRegistro(esRegistro);
    setError("");
    setMensaje("");
  };

  // Procesa el envío hacia /auth/registro o /auth/login
  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setMensaje("");
    setCargando(true);

    try {
      if (modoRegistro) {
        await apiFetch("/auth/registro", {
          method: "POST",
          body: JSON.stringify({ nombre, correo, password }),
        });
        setMensaje("Cuenta de propietario creada. Ya puedes iniciar sesión.");
        setModoRegistro(false);
        setPassword("");
      } else {
        const data = await apiFetch("/auth/login", {
          method: "POST",
          body: JSON.stringify({ correo, password }),
        });
        localStorage.setItem("vetcare_token", data.access_token);
        localStorage.setItem("vetcare_rol", data.rol);
        localStorage.setItem("vetcare_usuario", data.usuario);
        onLoginSuccess(data);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setCargando(false);
    }
  };

  return (
    <div className="auth-wrapper">
      {/* Panel izquierdo informativo con identidad de la clínica */}
      <section className="auth-hero">
        <div className="brand-logo">
          <div className="brand-icon">🐾</div>
          <span>VetCare Clínica</span>
        </div>

        <div className="hero-copy">
          <h2>El cuidado integral de tus mascotas en un solo lugar.</h2>
          <p>
            Gestiona pacientes, propietarios y médicos veterinarios con control
            de acceso seguro por roles.
          </p>

          <div className="hero-features">
            <div className="hero-feature-item">
              <span>🩺</span>
              <span>Seguimiento clínico organizado por veterinario asignado</span>
            </div>
            <div className="hero-feature-item">
              <span>🐶</span>
              <span>Registro rápido de mascotas y consulta privada por dueño</span>
            </div>
            <div className="hero-feature-item">
              <span>🔐</span>
              <span>Sesiones protegidas con autenticación JWT</span>
            </div>
          </div>
        </div>

        <small style={{ opacity: 0.8 }}>
          VetCare Management System · FastAPI + React
        </small>
      </section>

      {/* Panel derecho con pestañas y formulario */}
      <section className="auth-panel">
        <div className="auth-box">
          <div className="auth-tabs">
            <button
              type="button"
              className={`auth-tab ${!modoRegistro ? "active" : ""}`}
              onClick={() => cambiarTab(false)}
            >
              Iniciar Sesión
            </button>
            <button
              type="button"
              className={`auth-tab ${modoRegistro ? "active" : ""}`}
              onClick={() => cambiarTab(true)}
            >
              Soy Propietario
            </button>
          </div>

          <h1>{modoRegistro ? "Crea tu cuenta" : "Bienvenido de nuevo"}</h1>
          <p className="auth-subtitle">
            {modoRegistro
              ? "Regístrate como propietario para administrar tus mascotas."
              : "Ingresa tus credenciales para acceder a tu panel."}
          </p>

          {error && (
            <div className="alert error">
              <span>{error}</span>
              <button className="alert-close" onClick={() => setError("")}>×</button>
            </div>
          )}

          {mensaje && (
            <div className="alert success">
              <span>{mensaje}</span>
              <button className="alert-close" onClick={() => setMensaje("")}>×</button>
            </div>
          )}

          <form onSubmit={handleSubmit}>
            {modoRegistro && (
              <div className="field">
                <label>Nombre completo</label>
                <input
                  type="text"
                  value={nombre}
                  onChange={(e) => setNombre(e.target.value)}
                  placeholder="Ej. María Fernanda López"
                  required
                />
              </div>
            )}

            <div className="field">
              <label>Correo electrónico</label>
              <input
                type="email"
                value={correo}
                onChange={(e) => setCorreo(e.target.value)}
                placeholder="correo@vetcare.com"
                required
              />
            </div>

            <div className="field">
              <label>Contraseña</label>
              <div className="input-wrapper">
                <input
                  type={verPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Mínimo 4 caracteres"
                  required
                />
                <button
                  type="button"
                  className="toggle-pass"
                  onClick={() => setVerPassword(!verPassword)}
                >
                  {verPassword ? "Ocultar" : "Ver"}
                </button>
              </div>
            </div>

            <button type="submit" className="btn primary full" disabled={cargando}>
              {cargando
                ? "Procesando..."
                : modoRegistro
                ? "Registrarme como Propietario"
                : "Ingresar al Panel"}
            </button>
          </form>
        </div>
      </section>
    </div>
  );
}