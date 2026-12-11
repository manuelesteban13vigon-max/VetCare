// DESCRIPCIÓN: Componente raíz de VetCare. Solicita iniciar sesión primero
//              (sin autologueo silencioso con sesiones viejas) y muestra el
//              panel correspondiente una vez autenticado.

import { useEffect, useState } from "react";
import AuthPage from "./pages/AuthPage";
import DashboardPage from "./pages/DashboardPage";

export default function App() {
  // Inicia en null para que siempre pida con qué usuario entrar primero
  const [sesion, setSesion] = useState(null);

  // Limpia cualquier token residual del navegador al cargar la pantalla inicial
  useEffect(() => {
    localStorage.removeItem("vetcare_token");
    localStorage.removeItem("vetcare_rol");
    localStorage.removeItem("vetcare_usuario");
  }, []);

  // Cierra la sesión activa y vuelve a la pantalla de login
  const handleLogout = () => {
    localStorage.removeItem("vetcare_token");
    localStorage.removeItem("vetcare_rol");
    localStorage.removeItem("vetcare_usuario");
    setSesion(null);
  };

  // Mientras no haya iniciado sesión, muestra siempre AuthPage
  if (!sesion) {
    return <AuthPage onLoginSuccess={setSesion} />;
  }

  // Una vez que el usuario ingresa su correo y contraseña, muestra el panel
  return <DashboardPage sesion={sesion} onLogout={handleLogout} />;
}