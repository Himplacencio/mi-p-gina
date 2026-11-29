/*
 * Reportes de fallas de moonoslinux.com SIN cuenta de GitHub.
 *
 * Es un «Worker» de Cloudflare (gratis). La página le manda el reporte y él lo guarda como un
 * «issue» de GitHub con la etiqueta «revisar». Así:
 *   - la gente no necesita cuenta ni iniciar sesión;
 *   - la llave de GitHub (GITHUB_TOKEN) queda escondida en Cloudflare, nunca en la página;
 *   - nada aparece en la página hasta que el dueño lo revise y le ponga la etiqueta «falla».
 *
 * Variables del Worker (Cloudflare → el Worker → Settings → Variables and Secrets):
 *   GITHUB_TOKEN  (tipo Secret)  token «fine-grained» SOLO para Himplacencio/mi-p-gina con permiso
 *                                «Issues: Read and write» y nada más.
 * Guía paso a paso: moonos/web/GUIA-REPORTES.md
 */
const REPO = "Himplacencio/mi-p-gina";
const ORIGENES = ["https://moonoslinux.com", "https://www.moonoslinux.com", "https://himplacencio.github.io"];
const CATEGORIAS = ["Instalación", "Arranque o pantalla negra", "Drivers gráficos", "Juegos o Steam", "Escritorio",
  "Wi-Fi, Bluetooth o sonido", "Página web", "Otra"];
const LIMITE_POR_HORA = 5;            // reportes por persona (IP) por hora
const recientes = new Map();          // IP → [horas de envío]  (memoria simple del Worker)

function cors(origen) {
  return {
    "Access-Control-Allow-Origin": ORIGENES.includes(origen) ? origen : ORIGENES[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Vary": "Origin",
  };
}

function responder(datos, estado, origen) {
  return new Response(JSON.stringify(datos), {
    status: estado, headers: { "Content-Type": "application/json; charset=utf-8", ...cors(origen) },
  });
}

// Quita correos, teléfonos y enlaces raros por si alguien los escribe sin querer
function limpiar(texto, max) {
  return String(texto || "")
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "")
    .replace(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi, "[correo quitado]")
    .replace(/\+?\d[\d\s().-]{7,}\d/g, "[número quitado]")
    .replace(/@(\w)/g, "@​$1")             // sin menciones de GitHub
    .trim()
    .slice(0, max);
}

export default {
  async fetch(pedido, env) {
    const origen = pedido.headers.get("Origin") || "";
    if (pedido.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(origen) });
    const url = new URL(pedido.url);
    if (pedido.method !== "POST" || url.pathname !== "/falla") return responder({ error: "No encontrado" }, 404, origen);
    if (!ORIGENES.includes(origen)) return responder({ error: "Origen no permitido" }, 403, origen);

    // límite por persona
    const ip = pedido.headers.get("CF-Connecting-IP") || "?";
    const ahora = Date.now();
    const lista = (recientes.get(ip) || []).filter(t => ahora - t < 3600_000);
    if (lista.length >= LIMITE_POR_HORA) return responder({ error: "Enviaste muchos reportes seguidos. Prueba en una hora." }, 429, origen);

    let d;
    try { d = await pedido.json(); } catch { return responder({ error: "Datos no válidos" }, 400, origen); }
    if (d.sitio) return responder({ ok: true }, 200, origen);          // trampa para robots: se ignora en silencio
    const titulo = limpiar(d.titulo, 120);
    const que = limpiar(d.descripcion, 4000);
    const equipo = limpiar(d.equipo, 200);
    const version = limpiar(d.version, 60);
    const categoria = CATEGORIAS.includes(d.categoria) ? d.categoria : "Otra";
    if (titulo.length < 5 || que.length < 10) return responder({ error: "Escribe un poco más sobre la falla." }, 400, origen);

    const cuerpo = [
      "### ¿Dónde está la falla?", "", categoria, "",
      "### ¿Qué pasó?", "", que, "",
      "### Equipo", "", equipo || "_No lo dijo_", "",
      "### Versión de MoonOS", "", version || "_No la dijo_", "",
      "---", "_Enviado desde moonoslinux.com sin cuenta. Revisar y ponerle la etiqueta «falla» para que se vea en la página._",
    ].join("\n");

    const r = await fetch(`https://api.github.com/repos/${REPO}/issues`, {
      method: "POST",
      headers: {
        "Authorization": `Bearer ${env.GITHUB_TOKEN}`,
        "Accept": "application/vnd.github+json",
        "User-Agent": "moonos-reportes",
        "X-GitHub-Api-Version": "2022-11-28",
      },
      body: JSON.stringify({ title: `[Falla] ${titulo}`, body: cuerpo, labels: ["revisar"] }),
    });
    if (!r.ok) return responder({ error: "No se pudo guardar el reporte ahora. Prueba más tarde." }, 502, origen);
    lista.push(ahora); recientes.set(ip, lista);
    return responder({ ok: true }, 200, origen);
  },
};
