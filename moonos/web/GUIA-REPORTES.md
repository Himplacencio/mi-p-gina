# Reportes de fallas sin cuenta (guía paso a paso)

La página **moonoslinux.com** tiene un formulario en «Fallas → Reportar una falla». La gente escribe la
falla y aprieta **Enviar reporte**, sin cuenta y sin iniciar sesión.

Cómo funciona:

1. La página manda el reporte a un pequeño programa en **Cloudflare** (un *Worker*, gratis).
2. El Worker lo guarda en GitHub como un *issue* con la etiqueta **revisar**. Usa una llave
   (token) que queda **escondida en Cloudflare**: nadie la puede ver desde la página.
3. **Tú lo revisas.** Solo aparece en la lista de la página cuando le pones la etiqueta **falla**.

Además, el Worker:

- quita correos y números de teléfono si alguien los escribe;
- deja enviar como máximo 5 reportes por hora por persona;
- ignora a los robots.

Mientras no hagas estos pasos, el botón dice que no se pudo enviar y ofrece mandarlo por GitHub,
como antes.

> **Hazlo con tu papá o tu mamá al lado.** Son unos 10 minutos.
> **La llave no se comparte con nadie**: no la pegues en el chat, ni en mensajes, ni en archivos.
> Solo va en Cloudflare (paso B4).

---

## A. Crear la llave en GitHub (solo puede crear reportes)

1. Entra a **github.com** con tu cuenta.
2. Arriba a la derecha toca tu foto y entra a **Settings**.
3. Abajo del todo, a la izquierda, entra a **Developer settings**.
4. Entra a **Personal access tokens → Fine-grained tokens** y aprieta **Generate new token**.
5. Llena el formulario así:
   - **Token name:** `moonos-reportes`
   - **Expiration:** 1 año. Cuando venza, haces una nueva igual.
   - **Repository access:** *Only select repositories* → elige **mi-p-gina**.
   - **Permissions:** en *Repository permissions*, busca **Issues** y elige **Read and write**.
     **No actives nada más.**
6. Aprieta **Generate token** y **cópiala**. GitHub la muestra una sola vez.

## B. Crear el Worker en Cloudflare

1. Entra a **dash.cloudflare.com**, donde está tu dominio.
2. En el menú de la izquierda entra a **Workers & Pages** (a veces dice **Compute**) y aprieta
   **Create**. Elige **Start with Hello World**, ponle de nombre `moonos-reportes` y aprieta
   **Deploy**.
3. Aprieta **Edit code**. Borra todo lo que hay y pega el contenido del archivo
   [`fallas-worker.js`](fallas-worker.js). En GitHub, ábrelo y usa el botón «Copy raw file».
   Después aprieta **Deploy**.
4. Vuelve al Worker y entra a **Settings → Variables and Secrets → Add**:
   - **Type:** Secret
   - **Variable name:** `GITHUB_TOKEN`
   - **Value:** pega la llave del paso A6.

   Guarda con **Deploy**.
5. En **Settings → Domains & Routes → Add → Custom domain**, escribe `api.moonoslinux.com` y
   aprieta **Add domain**. Cloudflare crea solo lo que necesita.

## C. Probarlo

1. Abre **moonoslinux.com → Fallas → Reportar una falla**. Escribe un reporte de prueba y aprieta
   **Enviar reporte**.
2. Tiene que decir **«¡Gracias! Tu reporte llegó»**.
3. En GitHub, entra a **Issues** de mi-p-gina. Tiene que estar el reporte con la etiqueta
   **revisar**. Ciérralo, porque era de prueba.

## D. Revisar los reportes (lo de todos los días)

Abre los *Issues* con la etiqueta **revisar**. Lo puedes hacer desde la app de GitHub en el celular.

- **Si es una falla de verdad:** en *Labels*, ponle **falla** y quítale **revisar**. Desde ese
  momento aparece en la página.
  - Cuando la estés arreglando, ponle **en proceso**.
  - Cuando esté arreglada, ponle **solucionado** y ciérrala.
- **Si es spam, una grosería o tiene datos personales:** ciérralo sin ponerle **falla** y nunca se
  muestra. Si tiene datos personales, mejor bórralo: abajo a la derecha, **Delete issue**.

## Si algo sale mal

- **La llave se filtró** (alguien la vio): en GitHub → Settings → Developer settings → Fine-grained
  tokens, bórrala (**Delete**). Después crea otra (paso A) y cámbiala en Cloudflare (paso B4).
- **Llega mucho spam:** en Cloudflare se puede agregar *Turnstile*, una verificación gratis de
  «no soy un robot». Pídeselo a Claude.
