# MoonAI Community

Bot de la comunidad de MoonOS. En servidores habilitados, cualquier miembro puede usar menciones explícitas o comandos. Solo el usuario identificado por `MOONAI_OWNER_ID` puede consultar al bot por mensaje directo. `/moon_proyecto` muestra los datos públicos del proyecto.

## FadeHost

Usa Python 3.10 o superior, comando de inicio `python bot.py` y deja vacío el comando de compilación. FadeHost instala `requirements.txt` automáticamente cuando está en la raíz. El token procede del campo Discord bot token de FadeHost. El bot reconoce `DISCORD_TOKEN`, `DISCORD_BOT_TOKEN` y `BOT_TOKEN`. Configura `GROQ_API_KEY` en las variables privadas de FadeHost.

| Variable | Valor |
| --- | --- |
| `MOONAI_OWNER_ID` | Obligatoria: ID numérico de la cuenta personal de Discord del administrador. No es el ID del bot ni su token. Si falta, el bot no inicia. | 
| `DISCORD_GUILD_IDS` | ID del servidor MoonOS. Hasta cinco IDs separados por comas. Con esta opción los comandos se registran para esos servidores y el bot responde solo allí. |
| `MOONOS_GITHUB_REPO` | Repositorio público oficial de MoonOS en formato `propietario/repositorio`. |
| `ANNOUNCEMENT_CHANNEL_IDS` | IDs explícitos de hasta cinco canales de texto separados por comas. Requiere configurar las dos opciones anteriores. |
| `MOONAI_DB` | Ruta de SQLite. Por defecto usa `/data/moonai.sqlite3` si existe `/data` y un archivo local en los demás entornos. |

Invita al bot con los ámbitos `bot` y `applications.commands`. Concede **Ver canal** y **Enviar mensajes** en los canales necesarios, además de **Enviar mensajes en hilos** si quieres usar menciones allí. Los comandos y las menciones funcionan sin habilitar el intent privilegiado Message Content. Sin lista de servidores, responde a los miembros en los servidores donde se instale. En mensajes directos, escribe normalmente. Para publicar un anuncio literal, envía `!anuncio Texto del anuncio` por mensaje directo; requiere exactamente un canal en `ANNOUNCEMENT_CHANNEL_IDS`, el servidor permitido y permisos de envío. No se permiten pings automáticos. El bot no ejecuta instrucciones del modelo.

## Sincronización y límites

Consulta la API pública de GitHub cada 15 minutos y verifica que el repositorio coincida con la fuente configurada y sea público. Solo usa metadatos y versiones estables publicadas. En el primer sondeo por repositorio y canal registra las versiones existentes sin anunciarlas. Consulta hasta 20 versiones por sondeo, por lo que una interrupción prolongada podría dejar versiones fuera de esa ventana. SQLite conserva el registro entre reinicios en el almacenamiento persistente. Un envío de resultado incierto queda registrado para evitar duplicados, aunque puede perderse ese aviso.

El modelo `openai/gpt-oss-20b` procesa el texto de las preguntas activadas y el resumen público de GitHub. El bot nunca ejecuta comandos generados por el modelo. Evita pegar secretos en las consultas. Permite una consulta concurrente, una cada diez segundos en total, una cada veinte segundos por usuario y hasta cien intentos por día UTC. También respeta la pausa que devuelve Groq ante un HTTP 429.

Para ejecutarlo localmente, instala las dependencias con `python -m pip install -r requirements.txt`, configura las variables en tu entorno y ejecuta `python bot.py`.

## Memoria conversacional

MoonAI conserva hasta seis intercambios recientes por usuario y canal (o por conversación privada del propietario), durante un máximo de siete días de contexto activo. El historial se guarda en SQLite y se mantiene tras reinicios si el almacenamiento es persistente; no se mezclan usuarios, canales ni mensajes privados. Solo se guardan preguntas dirigidas al bot y respuestas generadas correctamente, no conversaciones ambientales, anuncios ni mensajes rechazados. Se limita a 1200 intercambios en total y se purgan los vencidos al iniciar y consultar la memoria. Los datos se envían a Groq para responder. No compartas contraseñas ni datos sensibles. Escribe `!olvidar` en privado, `@MoonAI !olvidar` en el canal, o usa `/moon` con `!olvidar` como pregunta para eliminar ese contexto local (no los mensajes de Discord). La base de conocimiento del proyecto se mantiene aparte de lo que dicen los usuarios; una conversación no modifica los hechos oficiales.
