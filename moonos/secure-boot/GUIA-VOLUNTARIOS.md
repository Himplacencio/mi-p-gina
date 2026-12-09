# Ayúdanos a probar Secure Boot en MoonOS

En máquinas virtuales MoonOS ya arranca con Secure Boot encendido, solo y junto a Windows. Ahora falta lo más
importante: **probarlo en PCs de verdad**, porque cada marca de placa madre se porta un poco distinto.

Esto es una **versión de prueba**. No es Fortnite ni el antitrampas (eso es otra etapa que todavía no
empieza): solo es que MoonOS arranque con Secure Boot encendido.

## Antes de empezar (importante)

- **Respalda tus archivos importantes.** Esta prueba no borra nada, pero es una versión de prueba.
- **Si tienes Windows con BitLocker** (muy común en laptops con Windows 11): antes de tocar la BIOS, guarda tu
  **clave de recuperación de BitLocker** (en Windows: Configuración → Privacidad y seguridad → Cifrado del
  dispositivo, o en la página de tu cuenta Microsoft). Al encender o apagar Secure Boot, Windows a veces la
  pide al arrancar. Sin esa clave no podrías entrar a Windows.
- Tu PC tiene que arrancar en modo **UEFI** (casi todos los PCs desde 2012). En modo BIOS antiguo (Legacy)
  Secure Boot no existe y no hace falta probar nada.
- Lo ideal es un PC o un disco que puedas usar para probar sin preocuparte.

## Pasos

1. **Descarga la ISO de prueba** desde el enlace que pasamos en el Discord, en el canal de pruebas. Es una
   ISO distinta de la normal de la página.
2. **Instala MoonOS** como siempre. Si la BIOS no deja arrancar la memoria USB, apaga Secure Boot solo para
   instalar (la ISO todavía no arranca con Secure Boot).
3. Ya en MoonOS, abre la **Terminal** y escribe:
   ```
   sudo moonos-secureboot preparar
   ```
   Crea las llaves de tu PC, pone shim (el cargador firmado por Microsoft) delante de GRUB y firma GRUB y el
   kernel.
4. Después:
   ```
   sudo moonos-secureboot mok
   ```
   Te pide inventar una **contraseña de un solo uso** (dos veces). Anótala: la vas a escribir una sola vez en
   el paso siguiente. No uses una contraseña que uses en otro lado.
5. **Reinicia.** Aparece una **pantalla azul** que dice «Press any key to perform MOK management». Tienes
   **10 segundos** para tocar una tecla (si se pasa, reinicia y repite el paso 4). Luego elige:
   **Enroll MOK** → **Continue** → **Yes** → escribe la contraseña → **Reboot**.
6. Entra a la **BIOS** (o en la Terminal: `sudo moonos-secureboot bios`) y **enciende Secure Boot**. No
   borres las llaves de la BIOS: con las de fábrica basta. Guarda y sal.
7. MoonOS debería arrancar normal. Abre la Terminal y revisa:
   ```
   mokutil --sb-state
   ```
   Si dice **SecureBoot enabled**, funcionó.

## Si algo sale mal

- **MoonOS no arranca con Secure Boot encendido:** entra a la BIOS, **apaga Secure Boot** y vuelve a todo
  como estaba. Cuéntanos qué mensaje apareció (una foto de la pantalla con el celular ayuda mucho).
- **Windows pide la clave de BitLocker:** escríbela (por eso había que guardarla). Después Windows arranca
  normal.
- **Para quitar la llave de MoonOS de shim:** `sudo mokutil --reset`, reinicia y confírmalo en la pantalla azul.

## Qué contarnos

Copia esto en el canal de pruebas del Discord y rellénalo. **No pongas datos personales** (nombre, correo,
número de serie del PC, nada de eso).

```
Placa madre o modelo del PC:            (ej.: ASUS TUF B550, Lenovo IdeaPad 5)
Tarjeta de video:                       (ej.: NVIDIA RTX 3060, AMD RX 6600, Intel integrada)
¿Tiene Windows en el mismo PC?          sí / no
¿Apareció la pantalla azul (paso 5)?    sí / no
¿MoonOS arrancó con Secure Boot?        sí / no
Resultado de «mokutil --sb-state»:
¿Windows arrancó desde el menú de GRUB con Secure Boot?   sí / no / no tengo Windows
¿Funciona la tarjeta de video? (si es NVIDIA: resultado de «lsmod | grep nvidia»)
Si algo falló, qué mensaje salió:
```

Y si te animas: **graba la prueba con el celular** (la pantalla azul y el arranque). Con permiso tuyo nos
serviría para mostrarle a la gente que funciona en un PC real, sin mostrar tu cara ni datos tuyos.

## Comandos para ver más detalles (opcional)

```
sudo moonos-secureboot estado
uname -r
journalctl -k -b | grep -iE "secure ?boot|lockdown|nvidia"
```

¡Gracias por ayudar! Cada PC que se prueba nos acerca a tener Secure Boot listo para todos.
