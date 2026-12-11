// ============================================================================
// ARCHIVO: frontend/src/pages/DashboardPage.jsx
// DESCRIPCIÓN: Panel principal de VetCare con navegación lateral (Sidebar),
//              tarjetas de métricas (KPIs), buscador en vivo y vistas
//              organizadas según el rol (SUPER_ADMIN, VETERINARIO, PROPIETARIO).
// ============================================================================

import { useEffect, useState } from "react";
import { apiFetch } from "../api/client";

export default function DashboardPage({ sesion, onLogout }) {
  const { rol, usuario } = sesion;

  // Banderas para identificar el rol activo
  const esSuperAdmin = rol === "SUPER_ADMIN";
  const esVeterinario = rol === "VETERINARIO";
  const esPropietario = rol === "PROPIETARIO";

  // Pestaña activa en la barra lateral ('mascotas', 'veterinarios', 'usuarios')
  const [vistaActiva, setVistaActiva] = useState("mascotas");

  // Texto de búsqueda rápida para filtrar tablas
  const [busqueda, setBusqueda] = useState("");

  // Datos obtenidos del backend
  const [mascotas, setMascotas] = useState([]);
  const [veterinarios, setVeterinarios] = useState([]);
  const [usuarios, setUsuarios] = useState([]);
  const [soloAsignadas, setSoloAsignadas] = useState(false);

  // Alerta global de éxito o error
  const [feedback, setFeedback] = useState({ tipo: "", texto: "" });

  // Formularios
  const [mascotaForm, setMascotaForm] = useState({
    nombre: "",
    especie: "",
    raza: "",
    fecha_nacimiento: "",
    veterinario_id: "",
  });

  const [vetForm, setVetForm] = useState({
    nombre: "",
    correo: "",
    password: "",
    especialidad: "",
  });

  const [propForm, setPropForm] = useState({
    nombre: "",
    correo: "",
    password: "",
  });

  // Iniciales del usuario para el avatar circular
  const iniciales = usuario
    .split(" ")
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase())
    .join("");

  // Carga los recursos permitidos para el rol actual
  const cargarDatos = async () => {
    try {
      if (esPropietario) {
        const data = await apiFetch("/mascotas/mis-mascotas");
        setMascotas(data);
      } else if (esVeterinario) {
        const data = await apiFetch(`/mascotas?solo_asignadas=${soloAsignadas}`);
        setMascotas(data);
      } else if (esSuperAdmin) {
        const [listaMascotas, listaVets, listaUsers] = await Promise.all([
          apiFetch("/mascotas"),
          apiFetch("/usuarios/veterinarios"),
          apiFetch("/usuarios"),
        ]);
        setMascotas(listaMascotas);
        setVeterinarios(listaVets);
        setUsuarios(listaUsers);
      }
    } catch (err) {
      setFeedback({ tipo: "error", texto: err.message });
    }
  };

  useEffect(() => {
    cargarDatos();
  }, [soloAsignadas]);

  // Crea una mascota nueva
  const handleCrearMascota = async (e) => {
    e.preventDefault();
    setFeedback({ tipo: "", texto: "" });
    try {
      await apiFetch("/mascotas", {
        method: "POST",
        body: JSON.stringify({
          nombre: mascotaForm.nombre,
          especie: mascotaForm.especie,
          raza: mascotaForm.raza || null,
          fecha_nacimiento: mascotaForm.fecha_nacimiento || null,
          veterinario_id: mascotaForm.veterinario_id ? Number(mascotaForm.veterinario_id) : null,
        }),
      });
      setMascotaForm({ nombre: "", especie: "", raza: "", fecha_nacimiento: "", veterinario_id: "" });
      setFeedback({ tipo: "success", texto: "Mascota registrada exitosamente." });
      cargarDatos();
    } catch (err) {
      setFeedback({ tipo: "error", texto: err.message });
    }
  };

  // Crea un veterinario (SUPER_ADMIN)
  const handleCrearVeterinario = async (e) => {
    e.preventDefault();
    setFeedback({ tipo: "", texto: "" });
    try {
      await apiFetch("/usuarios/veterinarios", {
        method: "POST",
        body: JSON.stringify({
          ...vetForm,
          especialidad: vetForm.especialidad || null,
        }),
      });
      setVetForm({ nombre: "", correo: "", password: "", especialidad: "" });
      setFeedback({ tipo: "success", texto: "Veterinario creado correctamente." });
      cargarDatos();
    } catch (err) {
      setFeedback({ tipo: "error", texto: err.message });
    }
  };

  // Crea un propietario desde administración (SUPER_ADMIN)
  const handleCrearPropietario = async (e) => {
    e.preventDefault();
    setFeedback({ tipo: "", texto: "" });
    try {
      await apiFetch("/usuarios/propietarios", {
        method: "POST",
        body: JSON.stringify(propForm),
      });
      setPropForm({ nombre: "", correo: "", password: "" });
      setFeedback({ tipo: "success", texto: "Propietario registrado correctamente." });
      cargarDatos();
    } catch (err) {
      setFeedback({ tipo: "error", texto: err.message });
    }
  };

  // Filtros de búsqueda en tiempo real
  const termino = busqueda.toLowerCase().trim();
  const mascotasFiltradas = mascotas.filter(
    (m) =>
      m.nombre.toLowerCase().includes(termino) ||
      m.especie.toLowerCase().includes(termino) ||
      (m.raza || "").toLowerCase().includes(termino) ||
      (m.propietario?.nombre || "").toLowerCase().includes(termino)
  );

  const vetsFiltrados = veterinarios.filter(
    (v) =>
      v.nombre.toLowerCase().includes(termino) ||
      v.correo.toLowerCase().includes(termino) ||
      (v.especialidad || "").toLowerCase().includes(termino)
  );

  const usuariosFiltrados = usuarios.filter(
    (u) =>
      u.nombre.toLowerCase().includes(termino) ||
      u.correo.toLowerCase().includes(termino) ||
      u.rol.toLowerCase().includes(termino)
  );

  return (
    <div className="app-shell">
      {/* Barra lateral izquierda de navegación */}
      <aside className="sidebar">
        <div>
          <div className="sidebar-brand">
            <div className="sidebar-brand-icon">🐾</div>
            <div>
              <strong>VetCare</strong>
              <span>Gestión Veterinaria</span>
            </div>
          </div>

          <nav className="nav-menu">
            <button
              className={`nav-item ${vistaActiva === "mascotas" ? "active" : ""}`}
              onClick={() => {
                setVistaActiva("mascotas");
                setBusqueda("");
              }}
            >
              <span>🐶</span>
              <span>{esPropietario ? "Mis Mascotas" : "Mascotas"}</span>
            </button>

            {esSuperAdmin && (
              <>
                <button
                  className={`nav-item ${vistaActiva === "veterinarios" ? "active" : ""}`}
                  onClick={() => {
                    setVistaActiva("veterinarios");
                    setBusqueda("");
                  }}
                >
                  <span>🩺</span>
                  <span>Veterinarios</span>
                </button>

                <button
                  className={`nav-item ${vistaActiva === "usuarios" ? "active" : ""}`}
                  onClick={() => {
                    setVistaActiva("usuarios");
                    setBusqueda("");
                  }}
                >
                  <span>👥</span>
                  <span>Propietarios y Usuarios</span>
                </button>
              </>
            )}
          </nav>
        </div>

        {/* Perfil activo y cierre de sesión */}
        <div className="sidebar-footer">
          <div className="user-card">
            <div className="avatar">{iniciales || "VC"}</div>
            <div className="user-meta">
              <strong>{usuario}</strong>
              <span className={`badge ${rol.toLowerCase()}`}>{rol}</span>
            </div>
          </div>
          <button className="btn ghost full" onClick={onLogout}>
            Cerrar sesión
          </button>
        </div>
      </aside>

      {/* Área principal de contenido */}
      <main className="main-area">
        <header className="page-header">
          <div>
            <h1>
              {vistaActiva === "mascotas" && (esPropietario ? "Mis Mascotas" : "Gestión de Mascotas")}
              {vistaActiva === "veterinarios" && "Equipo Veterinario"}
              {vistaActiva === "usuarios" && "Propietarios y Administradores"}
            </h1>
            <p>
              {esSuperAdmin && "Control total de registros clínicos, veterinarios y propietarios."}
              {esVeterinario && "Consulta clínica de pacientes y propietarios asignados."}
              {esPropietario && "Registra tus mascotas y consulta su veterinario asignado."}
            </p>
          </div>
        </header>

        {/* Alerta de retroalimentación */}
        {feedback.texto && (
          <div className={`alert ${feedback.tipo}`}>
            <span>{feedback.texto}</span>
            <button
              className="alert-close"
              onClick={() => setFeedback({ tipo: "", texto: "" })}
            >
              ×
            </button>
          </div>
        )}

        {/* Tarjetas de métricas rápidas */}
        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon">🐾</div>
            <div className="stat-info">
              <span>{esPropietario ? "Mis Mascotas" : "Total Mascotas"}</span>
              <strong>{mascotas.length}</strong>
            </div>
          </div>

          {esSuperAdmin && (
            <>
              <div className="stat-card">
                <div className="stat-icon">🩺</div>
                <div className="stat-info">
                  <span>Veterinarios Activos</span>
                  <strong>{veterinarios.length}</strong>
                </div>
              </div>
              <div className="stat-card">
                <div className="stat-icon">👤</div>
                <div className="stat-info">
                  <span>Usuarios Registrados</span>
                  <strong>{usuarios.length}</strong>
                </div>
              </div>
            </>
          )}
        </section>

        {/* ==================== VISTA 1: MASCOTAS ==================== */}
        {vistaActiva === "mascotas" && (
          <>
            {(esPropietario || esSuperAdmin) && (
              <section className="card">
                <div className="card-header">
                  <h2>Registrar Nueva Mascota</h2>
                </div>
                <form onSubmit={handleCrearMascota} className="form-grid">
                  <div className="field">
                    <label>Nombre *</label>
                    <input
                      value={mascotaForm.nombre}
                      onChange={(e) => setMascotaForm({ ...mascotaForm, nombre: e.target.value })}
                      placeholder="Ej. Toby"
                      required
                    />
                  </div>

                  <div className="field">
                    <label>Especie *</label>
                    <input
                      value={mascotaForm.especie}
                      onChange={(e) => setMascotaForm({ ...mascotaForm, especie: e.target.value })}
                      placeholder="Perro, Gato, Ave..."
                      required
                    />
                  </div>

                  <div className="field">
                    <label>Raza</label>
                    <input
                      value={mascotaForm.raza}
                      onChange={(e) => setMascotaForm({ ...mascotaForm, raza: e.target.value })}
                      placeholder="Ej. Golden Retriever"
                    />
                  </div>

                  <div className="field">
                    <label>Fecha de nacimiento</label>
                    <input
                      type="date"
                      value={mascotaForm.fecha_nacimiento}
                      onChange={(e) =>
                        setMascotaForm({ ...mascotaForm, fecha_nacimiento: e.target.value })
                      }
                    />
                  </div>

                  <div className="field">
                    <label>Veterinario asignado</label>
                    {esSuperAdmin && veterinarios.length > 0 ? (
                      <select
                        value={mascotaForm.veterinario_id}
                        onChange={(e) =>
                          setMascotaForm({ ...mascotaForm, veterinario_id: e.target.value })
                        }
                      >
                        <option value="">Sin asignar</option>
                        {veterinarios.map((v) => (
                          <option key={v.id} value={v.id}>
                            #{v.id} · {v.nombre} ({v.especialidad || "General"})
                          </option>
                        ))}
                      </select>
                    ) : (
                      <input
                        type="number"
                        value={mascotaForm.veterinario_id}
                        onChange={(e) =>
                          setMascotaForm({ ...mascotaForm, veterinario_id: e.target.value })
                        }
                        placeholder="ID opcional (ej. 1)"
                      />
                    )}
                  </div>

                  <div className="field" style={{ justifyContent: "flex-end" }}>
                    <button className="btn primary" type="submit">
                      + Guardar Mascota
                    </button>
                  </div>
                </form>
              </section>
            )}

            <section className="card">
              <div className="card-header">
                <h2>Listado de Mascotas ({mascotasFiltradas.length})</h2>
                <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap" }}>
                  {esVeterinario && (
                    <label className="checkbox-pill">
                      <input
                        type="checkbox"
                        checked={soloAsignadas}
                        onChange={(e) => setSoloAsignadas(e.target.checked)}
                      />
                      Solo mis pacientes
                    </label>
                  )}
                  <input
                    className="search-input"
                    type="search"
                    placeholder="Buscar por nombre, especie o dueño..."
                    value={busqueda}
                    onChange={(e) => setBusqueda(e.target.value)}
                  />
                </div>
              </div>

              {mascotasFiltradas.length === 0 ? (
                <div className="empty-state">
                  <span>🐕</span>
                  <p>No se encontraron mascotas con ese criterio.</p>
                </div>
              ) : (
                <div className="table-wrapper">
                  <table>
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Mascota</th>
                        <th>Especie</th>
                        <th>Raza</th>
                        <th>Nacimiento</th>
                        <th>Propietario</th>
                        <th>Veterinario</th>
                      </tr>
                    </thead>
                    <tbody>
                      {mascotasFiltradas.map((m) => (
                        <tr key={m.id}>
                          <td>#{m.id}</td>
                          <td><strong>{m.nombre}</strong></td>
                          <td><span className="badge especie">{m.especie}</span></td>
                          <td>{m.raza || "—"}</td>
                          <td>{m.fecha_nacimiento || "—"}</td>
                          <td>{m.propietario?.nombre || `Usuario #${m.propietario_id}`}</td>
                          <td>{m.veterinario_id ? `Vet #${m.veterinario_id}` : "Sin asignar"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          </>
        )}

        {/* ==================== VISTA 2: VETERINARIOS ==================== */}
        {vistaActiva === "veterinarios" && esSuperAdmin && (
          <>
            <section className="card">
              <div className="card-header">
                <h2>Registrar Nuevo Veterinario</h2>
              </div>
              <form onSubmit={handleCrearVeterinario} className="form-grid">
                <div className="field">
                  <label>Nombre completo *</label>
                  <input
                    value={vetForm.nombre}
                    onChange={(e) => setVetForm({ ...vetForm, nombre: e.target.value })}
                    placeholder="Dra. Laura Gómez"
                    required
                  />
                </div>
                <div className="field">
                  <label>Correo electrónico *</label>
                  <input
                    type="email"
                    value={vetForm.correo}
                    onChange={(e) => setVetForm({ ...vetForm, correo: e.target.value })}
                    placeholder="laura.vet@vetcare.com"
                    required
                  />
                </div>
                <div className="field">
                  <label>Contraseña *</label>
                  <input
                    type="password"
                    value={vetForm.password}
                    onChange={(e) => setVetForm({ ...vetForm, password: e.target.value })}
                    placeholder="Mínimo 4 caracteres"
                    required
                  />
                </div>
                <div className="field">
                  <label>Especialidad</label>
                  <input
                    value={vetForm.especialidad}
                    onChange={(e) => setVetForm({ ...vetForm, especialidad: e.target.value })}
                    placeholder="Cirugía, Dermatología..."
                  />
                </div>
                <div className="field" style={{ justifyContent: "flex-end" }}>
                  <button className="btn primary" type="submit">
                    + Crear Veterinario
                  </button>
                </div>
              </form>
            </section>

            <section className="card">
              <div className="card-header">
                <h2>Veterinarios Registrados ({vetsFiltrados.length})</h2>
                <input
                  className="search-input"
                  type="search"
                  placeholder="Buscar veterinario o especialidad..."
                  value={busqueda}
                  onChange={(e) => setBusqueda(e.target.value)}
                />
              </div>

              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Nombre</th>
                      <th>Correo</th>
                      <th>Especialidad</th>
                    </tr>
                  </thead>
                  <tbody>
                    {vetsFiltrados.map((v) => (
                      <tr key={v.id}>
                        <td>#{v.id}</td>
                        <td><strong>{v.nombre}</strong></td>
                        <td>{v.correo}</td>
                        <td>{v.especialidad || "Medicina General"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}

        {/* ==================== VISTA 3: PROPIETARIOS Y USUARIOS ==================== */}
        {vistaActiva === "usuarios" && esSuperAdmin && (
          <>
            <section className="card">
              <div className="card-header">
                <h2>Registrar Nuevo Propietario</h2>
              </div>
              <form onSubmit={handleCrearPropietario} className="form-grid">
                <div className="field">
                  <label>Nombre completo *</label>
                  <input
                    value={propForm.nombre}
                    onChange={(e) => setPropForm({ ...propForm, nombre: e.target.value })}
                    placeholder="Carlos Ramírez"
                    required
                  />
                </div>
                <div className="field">
                  <label>Correo electrónico *</label>
                  <input
                    type="email"
                    value={propForm.correo}
                    onChange={(e) => setPropForm({ ...propForm, correo: e.target.value })}
                    placeholder="carlos@cliente.com"
                    required
                  />
                </div>
                <div className="field">
                  <label>Contraseña *</label>
                  <input
                    type="password"
                    value={propForm.password}
                    onChange={(e) => setPropForm({ ...propForm, password: e.target.value })}
                    placeholder="Mínimo 4 caracteres"
                    required
                  />
                </div>
                <div className="field" style={{ justifyContent: "flex-end" }}>
                  <button className="btn primary" type="submit">
                    + Crear Propietario
                  </button>
                </div>
              </form>
            </section>

            <section className="card">
              <div className="card-header">
                <h2>Usuarios del Sistema ({usuariosFiltrados.length})</h2>
                <input
                  className="search-input"
                  type="search"
                  placeholder="Buscar por nombre, correo o rol..."
                  value={busqueda}
                  onChange={(e) => setBusqueda(e.target.value)}
                />
              </div>

              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Nombre</th>
                      <th>Correo</th>
                      <th>Rol</th>
                    </tr>
                  </thead>
                  <tbody>
                    {usuariosFiltrados.map((u) => (
                      <tr key={u.id}>
                        <td>#{u.id}</td>
                        <td><strong>{u.nombre}</strong></td>
                        <td>{u.correo}</td>
                        <td>
                          <span className={`badge ${u.rol.toLowerCase()}`}>{u.rol}</span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}
      </main>
    </div>
  );
}