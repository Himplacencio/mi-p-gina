// Prueba de Gravity: un programa de Windows de 32 bits (como muchos programas y juegos antiguos).
// Usa el registro de Windows, crea una ventana y escribe «OK32 <argumento>» en resultado32.txt,
// junto al .exe. Sirve para probar el lanzador «gravity» con .exe de 32 bits y con .bat.
#include <windows.h>
#include <stdio.h>

int main(int argc, char **argv) {
    HKEY k; DWORD v = 42, n = sizeof v, leido = 0;
    RegCreateKeyExA(HKEY_CURRENT_USER, "Software\\MoonOS\\Gravity", 0, 0, 0, KEY_ALL_ACCESS, 0, &k, 0);
    RegSetValueExA(k, "prueba", 0, REG_DWORD, (BYTE *)&v, sizeof v);
    RegQueryValueExA(k, "prueba", 0, 0, (BYTE *)&leido, &n); RegCloseKey(k);
    HWND w = CreateWindowA("STATIC", "Gravity 32 bits", WS_OVERLAPPEDWINDOW | WS_VISIBLE, 0, 0, 320, 200, 0, 0, 0, 0);
    char ruta[MAX_PATH]; GetModuleFileNameA(0, ruta, MAX_PATH);
    char *barra = strrchr(ruta, '\\'); if (barra) strcpy(barra + 1, "resultado32.txt");
    FILE *r = fopen(ruta, "w");
    if (!r) return 2;
    if (leido != 42 || !w) { fprintf(r, "FALLO: registro=%lu ventana=%p\n", leido, (void *)w); fclose(r); return 1; }
    fprintf(r, "OK32 %s\n", argc > 1 ? argv[1] : "-"); fclose(r);
    DestroyWindow(w);
    return 0;
}
