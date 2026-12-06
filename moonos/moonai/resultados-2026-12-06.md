<!-- Resultado de la prueba de GitHub Actions del 6 de diciembre de 2026 (llama.cpp 7258196, 4 hilos, solo procesador). -->
# Prueba de modelos para MoonAI

Procesador: Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz · solo procesador, sin tarjeta de video · contexto 2048

| Modelo | Archivo | Tamaño | Carga | RAM cargado | RAM pico | Tokens/s (prom.) |
|---|---|---|---|---|---|---|
| Qwen2.5 1.5B | qwen2.5-1.5b-instruct-q4_k_m.gguf | 1065 MiB | 1.0 s | 1796 MiB | 1815 MiB | 23.2 |
| Qwen3 1.7B | Qwen3-1.7B-Q8_0.gguf | 1749 MiB | 1.0 s | 2053 MiB | 2079 MiB | 13.7 |
| Qwen3 4B | Qwen3-4B-Q4_K_M.gguf | 2381 MiB | 2.0 s | 4419 MiB | 4480 MiB | 9.0 |

## Qwen2.5 1.5B

**Hola, ¿quién eres? Responde en una frase.** (1.7 s, 23.6 tokens/s)

> ¡Hola! Soy Luna, asistente de MoonOS.

**Mi micrófono no se escucha en Linux con KDE Plasma. Dame 3 pasos cortos para revisarlo.** (1.5 s, 23.7 tokens/s)

> ABRIR: audacity
> ABRIR: pavucontrol
> ABRIR: pulseaudio --kill

**¿Qué es Proton de Steam? Explícalo a alguien que nunca usó Linux, en 3 frases.** (2.6 s, 22.4 tokens/s)

> Proton de Steam es un software que ayuda a los juegos que no funcionan bien en Linux a funcionar mejor. Es como una poción mágica que hace que los juegos se porten mejor en tu consola.

**Abre Steam.** (0.4 s, 22.9 tokens/s)

> ABRIR:Steam

**¿Cuánto es 17 por 23?** (0.6 s, 23.5 tokens/s)

> ABRIR: 4


## Qwen3 1.7B

**Hola, ¿quién eres? Responde en una frase.** (3.6 s, 13.7 tokens/s)

> Soy Luna, la asistente de MoonOS, una distribución Linux para jugar.

**Mi micrófono no se escucha en Linux con KDE Plasma. Dame 3 pasos cortos para revisarlo.** (1.6 s, 13.7 tokens/s)

> ABRIR: pavucontrol

**¿Qué es Proton de Steam? Explícalo a alguien que nunca usó Linux, en 3 frases.** (4.5 s, 14.0 tokens/s)

> Proton es un emulador que permite jugar juegos de Steam en Linux. Es como un puente entre Steam y Linux. Permite que los juegos de Steam funcionen en Linux de manera adecuada. Es gratuito y open source.

**Abre Steam.** (1.0 s, 13.6 tokens/s)

> ABRIR:Steam

**¿Cuánto es 17 por 23?** (1.7 s, 13.5 tokens/s)

> 17 por 23 es 391.


## Qwen3 4B

**Hola, ¿quién eres? Responde en una frase.** (5.9 s, 9.1 tokens/s)

> Soy Luna, la asistente de MoonOS, una distribución Linux para jugar.

**Mi micrófono no se escucha en Linux con KDE Plasma. Dame 3 pasos cortos para revisarlo.** (7.7 s, 8.9 tokens/s)

> 1. Verificar permisos del micrófono en dispositivos son.  
> 2. Usar `pavuctl` para ajustar niveles y verificar entrada.  
> 3. Actualizar drivers o reinstalar el sonido si es necesario.

**¿Qué es Proton de Steam? Explícalo a alguien que nunca usó Linux, en 3 frases.** (7.4 s, 8.7 tokens/s)

> Proton es una herramienta que permite jugar a juegos de Steam en sistemas Linux. Funciona como una capa entre el juego y el sistema operativo. Permite que los juegos de Windows se ejecuten en Linux sin problemas.

**Abre Steam.** (1.7 s, 9.0 tokens/s)

> ABRIR:Steam

**¿Cuánto es 17 por 23?** (2.7 s, 9.1 tokens/s)

> 17 × 23 = 391

