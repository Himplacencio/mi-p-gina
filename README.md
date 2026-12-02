# MoonAI Community

Bot privado de administración de MoonOS. Solo acepta consultas del usuario identificado por `MOONAI_OWNER_ID`. Responde a mensajes directos sin mención y a menciones explícitas y comandos en servidores habilitados. `/moon_proyecto` muestra los datos públicos del proyecto.

## FadeHost

Usa Python 3.10 o superior, comando de inicio `python bot.py` y deja vacío el comando de compilación. FadeHost instala `requirements.txt` automáticamente cuando está en la raíz. El token procede del campo Discord bot token de FadeHost. El bot reconoce `DISCORD_TOKEN`, `DISCORD_BOT_TOKEN` y `BOT_TOKEN`. Configura `GROQ_API_KEY` en las variables privadas de FadeHost.

| Variable | Valor |
| --- | --- |
| `MOONAI_OWNER_ID` | Obligatoria: ID numérico de la cuenta personal de Discord del administrador. No es el ID del bot ni su token. Si falta, el bot no inicia. | 
| `DISCORD_GUILD_IDS` | ID del servidor MoonOS. Hasta cinco IDs separados por comas. Con esta opción los comandos se registran para esos servidores y el bot responde solo allí. |
| `MOONOS_GITHUB_REPO` | Repositorio público oficial de MoonOS en formato `propietario/repositorio`. |
| `ANNOUNCEMENT_CHANNEL_IDS` | IDs explícitos de hasta cinco canales de texto separados por comas. Requiere configurar las dos opciones anteriores. |
| `MOONAI_DB` | Ruta de SQLite. Por defecto usa `/data/moonai.sqlite3` si existe `/data` y un archivo local en los demás entornos. |

Invita al bot con los ámbitos `bot` y `applications.commands`. Concede **Ver canal** y **Enviar mensajes** en los canales necesarios, además de **Enviar mensajes en hilos** si quieres usar menciones allí. Los comandos y las menciones funcionan sin habilitar el intent privilegiado Message Content. Sin lista de servidores, solo responde al propietario en los servidores donde se instale. En mensajes directos, escribe normalmente. Para publicar un anuncio literal, envía `!anuncio Texto del anuncio` por mensaje directo; requiere exactamente un canal en `ANNOUNCEMENT_CHANNEL_IDS`, el servidor permitido y permisos de envío. No se permiten pings automáticos. El bot no ejecuta instrucciones del modelo.

## Sincronización y límites

Consulta la API pública de GitHub cada 15 minutos y verifica que el repositorio coincida con la fuente configurada y sea público. Solo usa metadatos y versiones estables publicadas. En el primer sondeo por repositorio y canal registra las versiones existentes sin anunciarlas. Consulta hasta 20 versiones por sondeo, por lo que una interrupción prolongada podría dejar versiones fuera de esa ventana. SQLite conserva el registro entre reinicios en el almacenamiento persistente. Un envío de resultado incierto queda registrado para evitar duplicados, aunque puede perderse ese aviso.

El modelo `openai/gpt-oss-20b` procesa el texto de las preguntas activadas y el resumen público de GitHub. El bot nunca ejecuta comandos generados por el modelo. Evita pegar secretos en las consultas. Permite una consulta concurrente, una cada diez segundos en total, una cada veinte segundos por usuario y hasta cien intentos por día UTC. También respeta la pausa que devuelve Groq ante un HTTP 429.

Para ejecutarlo localmente, instala las dependencias con `python -m pip install -r requirements.txt`, configura las variables en tu entorno y ejecuta `python bot.py`.
