# Migración a repositorio firmado

Estado: preparación y prueba, no migración de producción.

El script `moonos/paquete/preparar-repo-firmado.sh` construye un snapshot en un directorio nuevo, firma cada paquete, las bases de datos y el manifiesto SHA-256. No sube archivos ni cambia la confianza de los usuarios.

## Preparación por el responsable de publicación

1. Crear una clave de firma dedicada, con una copia de seguridad cifrada fuera de GitHub. No pegar claves privadas, contraseñas ni tokens en el repositorio o en chats.
2. Verificar y publicar la huella completa por un canal independiente y autenticado. Preparar un keyring distribuido por un medio de confianza.
3. Reunir los paquetes existentes y nuevos (incluido Calamares) en un directorio de staging; comprobar su procedencia antes de firmar.
4. Ejecutar en Arch Linux, con la clave disponible en un GNUPGHOME privado:
   `bash moonos/paquete/preparar-repo-firmado.sh ./paquetes ./snapshot-firmado HUELLA_COMPLETA`.
5. Verificar el snapshot con el keyring público independiente. Probar instalación limpia y actualización de una instalación previa en un entorno desechable; verificar que los paquetes y las bases manipulados se rechacen.
6. Publicar el snapshot en un destino de prueba independiente. No sustituir los activos actuales del release `repo` hasta comprobar la migración y una estrategia de rollback.
7. Distribuir el keyring validado a usuarios existentes. Solo entonces cambiar ambas configuraciones de pacman a `SigLevel = Required DatabaseRequired TrustedOnly` para [moonos].
8. Probar que siguen funcionando el instalador, la compilación de ISO y el actualizador. Revisar procedimiento de rotación, revocación y recuperación antes de activar la publicación firmada.

El keyring debe autenticarse fuera del propio repositorio que se intenta proteger. No aceptar una clave solo porque se descargó junto a los paquetes. No usar claves efímeras de CI en producción.
