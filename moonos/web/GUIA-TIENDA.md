# Tienda con Mercado Pago (guía paso a paso)

Con esto, quien compra algo en **moonoslinux.com** paga con Mercado Pago y **descarga al instante**.
Tú no tienes que mandar nada a mano.

Cómo funciona:

1. La persona aprieta **Comprar** en la página y paga en Mercado Pago (débito, crédito o su saldo).
2. Mercado Pago la devuelve a **tienda.moonoslinux.com**, un pequeño programa en Cloudflare (un *Worker*,
   gratis). Antes de dar nada, el Worker le pregunta a Mercado Pago si ese pago está **aprobado** y es
   por el **precio completo**.
3. Si todo está bien, aparece el botón **Descargar**. El enlace dura 1 hora y solo sirve para esa compra.
4. Si la persona cierra la página, en **tienda.moonoslinux.com/recuperar** escribe el *número de
   operación* de su comprobante y vuelve a descargar durante 30 días.

Los archivos que vendes quedan en un repositorio **privado** de GitHub, así que nadie los puede
bajar sin pagar. El precio lo pone el Worker, no la página, así que nadie lo puede cambiar.

> **Hazlo con tu papá o tu mamá al lado.** Mercado Pago pide que la cuenta que recibe la plata sea de
> una persona adulta, con su RUT. Son unos 20 minutos.
> **Las llaves no se comparten con nadie**: no las pegues en el chat, ni en mensajes, ni en archivos.
> Solo van en Cloudflare (paso D).
> **Impuestos:** en Chile, vender puede requerir boletas. Pregúntenlo antes de vender en serio.

---

## A. La llave de Mercado Pago

1. Con la cuenta de Mercado Pago (la de la persona adulta), entra a
   **mercadopago.cl/developers** y abre **Tus integraciones**.
2. Aprieta **Crear aplicación**:
   - **Nombre:** `MoonOS Tienda`
   - **Qué tipo de pago vas a integrar:** *Pagos online* → **Checkout Pro**.
3. Dentro de la aplicación verás dos tipos de **credenciales**:
   - **de prueba**: para probar sin plata de verdad (paso E);
   - **de producción**: para vender de verdad. Para activarlas, Mercado Pago pide completar unos datos.
4. De cada una solo necesitas el **Access Token** (empieza con `APP_USR-` o `TEST-`). Cópialo cuando
   llegues al paso D.

## B. Dónde guardar lo que vendes (repositorio privado)

1. En **github.com**, aprieta **+ → New repository**:
   - **Repository name:** `moonos-tienda-archivos`
   - Marca **Private**. Esto es importante.
2. Dentro del repositorio nuevo, entra a **Releases → Create a new release**:
   - **Tag:** `tienda` (exactamente así)
   - **Title:** `Tienda`
   - Arrastra el archivo que vendes. Para el tema de KDE se llama `MoonOS-Tema-KDE.zip`: tiene que
     llamarse igual que el `archivo` del producto en `tienda-worker.js`.
3. Aprieta **Publish release**.

## C. La llave de GitHub (solo puede leer ese repositorio)

1. En GitHub: tu foto → **Settings → Developer settings → Personal access tokens → Fine-grained
   tokens → Generate new token**.
2. Llénalo así:
   - **Token name:** `moonos-tienda`
   - **Expiration:** 1 año. Cuando venza, haces una nueva igual.
   - **Repository access:** *Only select repositories* → elige **moonos-tienda-archivos**.
   - **Permissions:** en *Repository permissions*, **Contents → Read-only**. **No actives nada más.**
3. Aprieta **Generate token**. GitHub la muestra una sola vez: déjala lista para el paso D.

## D. Crear el Worker en Cloudflare

1. Entra a **dash.cloudflare.com** → **Workers & Pages** → **Create** → **Start with Hello World**.
   Nómbralo `moonos-tienda` y aprieta **Deploy**.
2. Aprieta **Edit code**, borra todo y pega el contenido de [`tienda-worker.js`](tienda-worker.js)
   (en GitHub, botón «Copy raw file»). Aprieta **Deploy**.
3. En **Settings → Variables and Secrets → Add**, agrega estas cuatro:

   | Type   | Variable name     | Value |
   |--------|-------------------|-------|
   | Secret | `MP_ACCESS_TOKEN` | el Access Token del paso A (primero el **de prueba**) |
   | Secret | `GITHUB_TOKEN`    | la llave del paso C |
   | Secret | `FIRMA`           | una clave larga inventada, por ejemplo 40 letras y números al azar (no tienes que recordarla) |
   | Text   | `ARCHIVOS_REPO`   | `Himplacencio/moonos-tienda-archivos` |

   Mientras pruebas, agrega también **Text** `MP_MODO_PRUEBA` con valor `1`. Guarda con **Deploy**.
4. En **Settings → Domains & Routes → Add → Custom domain**, escribe `tienda.moonoslinux.com` y
   aprieta **Add domain**.

## D2. Las claves de Perigeo (solo si vas a vender Perigeo)

Perigeo se activa con una clave que la tienda firma al aprobarse el pago. Para eso:

1. Abre en tu PC la página `moonos/web/llaves-licencia.html` (doble clic al archivo, o
   moonoslinux.com/moonos/web/llaves-licencia.html). Todo pasa en tu navegador: no se manda nada.
2. Aprieta «Crear las llaves».
3. Copia la **llave privada** y pégala en Cloudflare → el Worker → Settings → Variables and Secrets →
   **Secret** llamado `LICENCIA_PRIVADA`. Guarda otra copia en un lugar seguro. **No la mandes por chat.**
4. Copia la **llave pública** (esa no es secreta) y mándala para ponerla dentro de Perigeo.
5. Sube `Perigeo.exe` a la release «tienda» del repositorio privado, igual que los otros archivos.
   La versión gratis se baja en `https://tienda.moonoslinux.com/gratis/perigeo`.

Al comprar, la página de «¡Gracias!» muestra el botón de descarga y la clave con un botón «Copiar».
Con el número de operación, en `/recuperar` se vuelve a ver la clave.

## E. Probar sin plata de verdad

1. Abre `https://tienda.moonoslinux.com/comprar?p=tema-kde`. Te tiene que llevar a pagar con
   Mercado Pago, en modo de prueba.
2. Paga con una **tarjeta de prueba**: Mercado Pago las muestra en *Tus integraciones → tu aplicación →
   Tarjetas de prueba*. Para que el pago salga aprobado, el nombre del titular tiene que ser `APRO`.
3. Al terminar tiene que aparecer **«¡Gracias por tu compra!»** con el botón **Descargar**, y el
   archivo se tiene que bajar.
4. Prueba también **tienda.moonoslinux.com/recuperar** con el número de operación de esa compra.

Si algo falla, en Cloudflare → `moonos-tienda` → **Logs** aparece el motivo.

## F. Empezar a vender de verdad

1. En Cloudflare, cambia `MP_ACCESS_TOKEN` por el Access Token **de producción**.
2. Borra la variable `MP_MODO_PRUEBA` y guarda con **Deploy**.
3. Avísale a Claude (o a quien ayude con el repositorio) para que ponga el botón **Comprar** en
   moonoslinux.com. Es un enlace a `https://tienda.moonoslinux.com/comprar?p=tema-kde`.

## Cambiar precios o agregar productos

Todo está al comienzo de `tienda-worker.js`, en `PRODUCTOS`:

```js
"tema-kde": {
  nombre: "Tema MoonOS para KDE Plasma",
  descripcion: "…",
  precio: 2000,                    // en pesos chilenos
  archivo: "MoonOS-Tema-KDE.zip",  // el nombre en la release «tienda» del repositorio privado
},
```

Para un producto nuevo, se copia ese bloque con otro nombre (por ejemplo `"fondos-animados"`), se sube
su archivo a la release `tienda`, se pega el código nuevo en el Worker y se aprieta **Deploy**.
