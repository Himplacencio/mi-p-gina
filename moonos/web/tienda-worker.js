/*
 * Tienda de moonoslinux.com con Mercado Pago: la persona paga y descarga AL INSTANTE, sin que el
 * dueño tenga que mandar nada a mano.
 *
 * Es un «Worker» de Cloudflare (gratis). Cómo funciona:
 *   1. El botón «Comprar» de la página abre  https://tienda.moonoslinux.com/comprar?p=<producto>
 *   2. El Worker le pide a Mercado Pago un pago con el precio de PRODUCTOS (el precio lo pone el
 *      Worker, no la página: nadie lo puede cambiar) y manda a la persona a pagar.
 *   3. Al terminar, Mercado Pago la devuelve a  /listo?payment_id=…  El Worker le pregunta a Mercado
 *      Pago si ese pago está APROBADO, es de ese producto y por el precio completo. Si sí, muestra el
 *      botón de descarga (un enlace firmado que dura 1 hora).
 *   4. /descargar revisa la firma y manda a la persona al archivo, guardado en un repositorio PRIVADO
 *      de GitHub (así nadie lo baja sin pagar).
 *   Si la persona cierra la página antes de tiempo, en /recuperar escribe el «número de operación»
 *   que le llega en el comprobante de Mercado Pago y vuelve a descargar (hasta DIAS_PARA_DESCARGAR).
 *
 * Variables del Worker (Cloudflare → el Worker → Settings → Variables and Secrets):
 *   MP_ACCESS_TOKEN  (Secret)  «Access Token» de PRODUCCIÓN de la aplicación de Mercado Pago.
 *   GITHUB_TOKEN     (Secret)  token «fine-grained» SOLO del repositorio privado de los archivos, con
 *                              «Contents: Read-only» y nada más.
 *   FIRMA            (Secret)  una clave larga inventada (sirve para firmar los enlaces de descarga).
 *   ARCHIVOS_REPO    (Text)    el repositorio privado, por ejemplo  Himplacencio/moonos-tienda-archivos
 *   MP_MODO_PRUEBA   (Text, opcional)  «1» mientras se prueba con el Access Token de prueba.
 *   LICENCIA_PRIVADA (Secret)  llave privada para firmar las claves de Perigeo (JSON «JWK» que da
 *                              moonos/web/llaves-licencia.html). Solo hace falta para vender Perigeo.
 * Los archivos van en una «release» con la etiqueta «tienda» de ese repositorio privado.
 * Guía paso a paso: moonos/web/GUIA-TIENDA.md
 */

// ----- Lo que se vende (precio en pesos chilenos; «archivo» es el nombre en la release «tienda») -----
const PRODUCTOS = {
  "tema-kde": {
    nombre: "Tema MoonOS para KDE Plasma",
    descripcion: "Tema de vidrio, fondos (con la Luna animada), dock e isla de MoonOS para cualquier Linux con KDE Plasma 6",
    precio: 2000,
    archivo: "MoonOS-Tema-KDE.zip",
  },
  // Perigeo: el archivo es el mismo para todos; lo que cambia es la clave («licencia»: 1 Gamer, 2 Avanzado)
  "perigeo-gamer": {
    nombre: "Perigeo Gamer",
    descripcion: "Perigeo para Windows: privacidad, limpieza y los ajustes para jugar. Un solo pago.",
    precio: 2990,
    archivo: "Perigeo.exe",
    licencia: 1,
  },
  "perigeo-avanzado": {
    nombre: "Perigeo Avanzado",
    descripcion: "Perigeo para Windows: todo lo de Gamer más los servicios y tareas de telemetría. Un solo pago.",
    precio: 4990,
    archivo: "Perigeo.exe",
    licencia: 2,
  },
};

// Descargas gratis (sin pago): /gratis/<nombre>
const GRATIS = { perigeo: "Perigeo.exe" };

// solo los productos de la lista (no nombres especiales como «__proto__», que existen en todo objeto)
const producto = (id) => (typeof id === "string" && Object.hasOwn(PRODUCTOS, id) ? PRODUCTOS[id] : null);

const TIENDA = "https://tienda.moonoslinux.com";
const PAGINA = "https://moonoslinux.com";
const ETIQUETA_RELEASE = "tienda";
const MINUTOS_ENLACE = 60;            // cuánto dura un enlace de descarga
const DIAS_PARA_DESCARGAR = 30;       // hasta cuándo se puede volver a descargar con el número de operación
const MP = "https://api.mercadopago.com";

// ---------------------------------------------------------------- utilidades
const texto = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function pagina(titulo, cuerpo, estado = 200) {
  const html = `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>${texto(titulo)} · MoonOS</title>
<style>
  body{margin:0;min-height:100vh;display:grid;place-items:center;background:linear-gradient(160deg,#0a0920,#3a2a7a);
       font-family:system-ui,sans-serif;color:#eee}
  main{max-width:520px;margin:24px;padding:32px;border-radius:20px;background:rgba(255,255,255,.07);
       border:1px solid rgba(255,255,255,.12);text-align:center}
  h1{margin-top:0;color:#c3b1ff} a.boton,button{display:inline-block;margin-top:16px;padding:12px 22px;border-radius:12px;
       background:#a996ff;color:#120f2e;font-weight:700;text-decoration:none;border:0;font-size:1rem;cursor:pointer}
  input{padding:10px;border-radius:10px;border:1px solid #6c5fc7;background:#120f2e;color:#fff;font-size:1rem;width:70%}
  p.chico{font-size:.85rem;opacity:.75}
</style></head><body><main>${cuerpo}<p class="chico"><a href="${PAGINA}" style="color:#c3b1ff">Volver a moonoslinux.com</a></p></main></body></html>`;
  return new Response(html, { status: estado, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" } });
}

const error = (msg, estado = 400) => pagina("Ups", `<h1>Ups</h1><p>${texto(msg)}</p>`, estado);

async function hmac(clave, datos) {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(clave), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const firma = await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(datos));
  return [...new Uint8Array(firma)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function igual(a, b) {   // comparación que tarda lo mismo aunque difieran (no da pistas de la firma)
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

// ---------------------------------------------------------------- Mercado Pago
async function crearPago(env, id, p) {
  const r = await fetch(`${MP}/checkout/preferences`, {
    method: "POST",
    headers: { Authorization: `Bearer ${env.MP_ACCESS_TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      items: [{ id, title: p.nombre, description: p.descripcion, quantity: 1, unit_price: p.precio, currency_id: "CLP" }],
      external_reference: id,
      back_urls: { success: `${TIENDA}/listo`, pending: `${TIENDA}/listo`, failure: `${PAGINA}/#tienda` },
      auto_return: "approved",
      statement_descriptor: "MOONOS",
    }),
  });
  if (!r.ok) throw new Error(`Mercado Pago respondió ${r.status}`);
  const d = await r.json();
  return env.MP_MODO_PRUEBA === "1" ? d.sandbox_init_point : d.init_point;
}

// Devuelve { ok, id, producto, motivo } revisando el pago directo con Mercado Pago (nunca se cree lo
// que dice la dirección de la página: eso lo puede escribir cualquiera)
async function revisarPago(env, idPago) {
  if (!/^\d{5,20}$/.test(String(idPago || ""))) return { ok: false, motivo: "Ese número de operación no es válido." };
  const r = await fetch(`${MP}/v1/payments/${idPago}`, { headers: { Authorization: `Bearer ${env.MP_ACCESS_TOKEN}` } });
  if (r.status === 404) return { ok: false, motivo: "No encontré ese pago. Revisa el número de operación del comprobante." };
  if (!r.ok) throw new Error(`Mercado Pago respondió ${r.status}`);
  const pago = await r.json();
  const id = pago.external_reference;
  const p = producto(id);
  if (!p) return { ok: false, motivo: "Ese pago no es de un producto de esta tienda." };
  if (pago.status === "pending" || pago.status === "in_process")
    return { ok: false, motivo: "Tu pago todavía se está procesando. Vuelve a esta página en unos minutos (guarda el número de operación del comprobante)." };
  if (pago.status !== "approved") return { ok: false, motivo: "Ese pago no fue aprobado." };
  if (pago.currency_id !== "CLP" || Number(pago.transaction_amount) < p.precio)
    return { ok: false, motivo: "El monto de ese pago no corresponde al producto." };
  const dias = (Date.now() - Date.parse(pago.date_approved || pago.date_created)) / 86400000;
  if (!(dias <= DIAS_PARA_DESCARGAR))
    return { ok: false, motivo: `Ese pago tiene más de ${DIAS_PARA_DESCARGAR} días. Escríbenos en el Discord de MoonOS y te ayudamos.` };
  return { ok: true, id, producto: p };
}

// ---------------------------------------------------------------- claves de Perigeo
// Formato (igual que src/Nucleo/Licencia.cs de Perigeo): «PRG1-» + base32 de
//   contenido (14 bytes) = 1 · nivel · número de operación (8 bytes) · fecha (segundos Unix, 4 bytes)
//   firma (64 bytes)     = ECDSA P-256 SHA-256 de "PERIGEO-LICENCIA-1" + contenido
// La firma de ECDSA cambia cada vez (lleva un número al azar), así que la misma compra puede dar claves
// distintas: todas sirven.
const DOMINIO_LICENCIA = "PERIGEO-LICENCIA-1";

function base32(bytes) {
  const abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  let bits = 0, valor = 0, s = "";
  for (const b of bytes) {
    valor = (valor << 8) | b; bits += 8;
    while (bits >= 5) { s += abc[(valor >>> (bits - 5)) & 31]; bits -= 5; }
    valor &= (1 << bits) - 1;
  }
  if (bits > 0) s += abc[(valor << (5 - bits)) & 31];
  return s;
}

export async function firmarLicencia(jwkPrivada, nivel, idPago, ahora = Date.now()) {
  if (nivel !== 1 && nivel !== 2) throw new Error("nivel de licencia inválido");
  const contenido = new Uint8Array(14);
  const v = new DataView(contenido.buffer);
  v.setUint8(0, 1);
  v.setUint8(1, nivel);
  v.setBigUint64(2, BigInt(idPago));
  v.setUint32(10, Math.floor(ahora / 1000));
  const dominio = new TextEncoder().encode(DOMINIO_LICENCIA);
  const datos = new Uint8Array(dominio.length + 14);
  datos.set(dominio); datos.set(contenido, dominio.length);
  const llave = await crypto.subtle.importKey("jwk", typeof jwkPrivada === "string" ? JSON.parse(jwkPrivada) : jwkPrivada,
    { name: "ECDSA", namedCurve: "P-256" }, false, ["sign"]);
  const firma = new Uint8Array(await crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, llave, datos));
  const todo = new Uint8Array(78);
  todo.set(contenido); todo.set(firma, 14);
  return "PRG1-" + base32(todo).match(/.{1,5}/g).join("-");
}

// ---------------------------------------------------------------- GitHub (archivos privados)
async function enlaceArchivo(env, nombre) {
  const gh = { Authorization: `Bearer ${env.GITHUB_TOKEN}`, "User-Agent": "moonos-tienda", "X-GitHub-Api-Version": "2022-11-28" };
  const r = await fetch(`https://api.github.com/repos/${env.ARCHIVOS_REPO}/releases/tags/${ETIQUETA_RELEASE}`, { headers: gh });
  if (!r.ok) throw new Error(`GitHub respondió ${r.status} al buscar la release`);
  const asset = (await r.json()).assets?.find((a) => a.name === nombre);
  if (!asset) throw new Error(`Falta el archivo ${nombre} en la release «${ETIQUETA_RELEASE}»`);
  // GitHub responde con una dirección temporal (unos minutos) para bajar el archivo: se le pasa a la persona
  const d = await fetch(asset.url, { headers: { ...gh, Accept: "application/octet-stream" }, redirect: "manual" });
  const destino = d.headers.get("Location");
  if (d.status < 300 || d.status >= 400 || !destino) throw new Error(`GitHub respondió ${d.status} al pedir el archivo`);
  return destino;
}

// ---------------------------------------------------------------- páginas
async function paginaDescarga(env, idPago, estado) {
  const v = await revisarPago(env, idPago);
  if (!v.ok) return error(v.motivo, estado);
  const vence = Date.now() + MINUTOS_ENLACE * 60000;
  const firma = await hmac(env.FIRMA, `${idPago}.${v.id}.${vence}`);
  const url = `${TIENDA}/descargar?pago=${idPago}&p=${encodeURIComponent(v.id)}&v=${vence}&f=${firma}`;
  let clave = "";
  if (v.producto.licencia) {
    if (!env.LICENCIA_PRIVADA) throw new Error("falta LICENCIA_PRIVADA para firmar la clave de Perigeo");
    const c = await firmarLicencia(env.LICENCIA_PRIVADA, v.producto.licencia, idPago);
    clave = `<p style="margin-top:22px">Tu clave de <b>${texto(v.producto.nombre)}</b>:</p>
<textarea id="clave" readonly rows="5" style="width:100%;box-sizing:border-box;padding:10px;border-radius:10px;background:#120f2e;color:#fff;border:1px solid #6c5fc7;font:14px ui-monospace,Consolas,monospace">${texto(c)}</textarea>
<button type="button" onclick="navigator.clipboard.writeText(document.getElementById('clave').value).then(()=>this.textContent='Copiada ✓')">Copiar la clave</button>
<p class="chico">Abre Perigeo, entra a «Activar», pega la clave y listo. No necesita internet.</p>`;
  }
  return pagina("¡Gracias!", `<h1>¡Gracias por tu compra! 🌙</h1>
<p>Tu pago de <b>${texto(v.producto.nombre)}</b> está aprobado.</p>
<a class="boton" href="${url}">Descargar ${texto(v.producto.archivo)}</a>${clave}
<p class="chico">Guarda el <b>número de operación ${texto(idPago)}</b> (también está en el comprobante de Mercado Pago):
con él puedes volver a descargar durante ${DIAS_PARA_DESCARGAR} días en <a href="${TIENDA}/recuperar" style="color:#c3b1ff">${TIENDA.replace("https://", "")}/recuperar</a>.</p>`);
}

export default {
  async fetch(pedido, env) {
    const u = new URL(pedido.url);
    try {
      if (!env.MP_ACCESS_TOKEN || !env.GITHUB_TOKEN || !env.FIRMA || !env.ARCHIVOS_REPO)
        return error("La tienda todavía no está configurada. Vuelve pronto.", 503);

      if (u.pathname === "/comprar") {
        const id = u.searchParams.get("p");
        const p = producto(id);
        if (!p) return error("Ese producto no existe.", 404);
        return Response.redirect(await crearPago(env, id, p), 302);
      }

      if (u.pathname === "/listo") {
        // Mercado Pago agrega payment_id (o collection_id en algunos casos)
        const idPago = u.searchParams.get("payment_id") || u.searchParams.get("collection_id");
        if (!idPago || idPago === "null") return error("No se completó el pago. Puedes volver a intentarlo desde moonoslinux.com.");
        return await paginaDescarga(env, idPago, 402);
      }

      if (u.pathname === "/recuperar") {
        const idPago = (u.searchParams.get("operacion") || "").replace(/\D/g, "");
        if (idPago) return await paginaDescarga(env, idPago, 404);
        return pagina("Volver a descargar", `<h1>Volver a descargar</h1>
<p>Escribe el <b>número de operación</b> que aparece en tu comprobante de Mercado Pago.</p>
<form method="get"><input name="operacion" inputmode="numeric" placeholder="Número de operación" required>
<br><button type="submit">Buscar mi compra</button></form>`);
      }

      if (u.pathname === "/descargar") {
        const idPago = u.searchParams.get("pago") || "", id = u.searchParams.get("p") || "";
        const vence = Number(u.searchParams.get("v")), firma = u.searchParams.get("f") || "";
        const p = producto(id);
        if (!p || !/^\d{5,20}$/.test(idPago) || !Number.isFinite(vence)) return error("Ese enlace de descarga no es válido.");
        if (!igual(firma, await hmac(env.FIRMA, `${idPago}.${id}.${vence}`))) return error("Ese enlace de descarga no es válido.", 403);
        if (Date.now() > vence)
          return error(`El enlace venció. Vuelve a abrirlo con tu número de operación en ${TIENDA}/recuperar`, 410);
        return Response.redirect(await enlaceArchivo(env, p.archivo), 302);
      }

      if (u.pathname.startsWith("/gratis/")) {
        const nombre = u.pathname.slice("/gratis/".length);
        if (!Object.hasOwn(GRATIS, nombre)) return error("Esa descarga no existe.", 404);
        return Response.redirect(await enlaceArchivo(env, GRATIS[nombre]), 302);
      }

      if (u.pathname === "/" || u.pathname === "") return Response.redirect(`${PAGINA}/#tienda`, 302);
      return error("Esa página no existe.", 404);
    } catch (e) {
      console.log("tienda:", e && e.message);   // se ve en Cloudflare → el Worker → Logs
      return error("Algo falló de nuestro lado. Inténtalo de nuevo en unos minutos; si sigue, avísanos en el Discord de MoonOS.", 502);
    }
  },
};
