# Llave de Secure Boot de MoonOS (para el kernel EAC)

Esta llave firma el kernel `linux-moonos-eac`. Es **una sola para toda la distribución** (no una por PC),
porque es la que Epic tendría que reconocer. Quien tenga la parte privada puede firmar kernels que
los PCs con MoonOS aceptarían: hay que cuidarla como una contraseña muy importante.

Mientras no exista, el flujo `moonos-kernel-eac.yml` usa una llave de prueba que se crea y se tira en
cada ejecución (sirve para probar en la máquina virtual, no para PCs reales).

## Crearla (lo hace el dueño, en su PC; nunca en el chat)

En una terminal de Linux (o «Git Bash» en Windows):

```bash
openssl req -new -x509 -newkey rsa:2048 -sha256 -days 3650 -nodes \
  -subj "/CN=MoonOS Secure Boot 2027/" -keyout moonos-eac.key -out moonos-eac.crt
```

- `moonos-eac.crt` es la parte **pública**: se puede publicar y es la que se le manda a Epic.
- `moonos-eac.key` es la parte **privada**: no se sube al repositorio, ni se manda por Discord, ni se
  pega en ningún chat.

## Guardarla en GitHub

GitHub → repositorio → Settings → Secrets and variables → Actions → New repository secret:

1. `MOONOS_EAC_LLAVE`: todo el contenido de `moonos-eac.key` (incluidas las líneas `-----BEGIN…` y `-----END…`).
2. `MOONOS_EAC_CERT`: todo el contenido de `moonos-eac.crt`.

Después, guardar una copia de `moonos-eac.key` en un pendrive que se use solo para eso, y borrarla del PC.
Si se pierde, se puede hacer otra, pero habría que volver a pedirle a Epic que la reconozca y volver a
inscribirla en todos los PCs.

## Más adelante

Lo ideal es que la llave viva en una llave de hardware (por ejemplo una YubiKey) y que la firma se haga
desde ahí, como hace CachyOS con PKCS#11. Para empezar, el secreto de GitHub alcanza.
