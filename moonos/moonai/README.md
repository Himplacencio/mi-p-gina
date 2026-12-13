# MoonAI experimental

Motor local opcional, independiente de Luna y de Cenit (el navegador).

Modelo predeterminado: Qwen2.5-1.5B-Instruct Q4_K_M, Apache-2.0.
Fuente: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF
Motor requerido: llama-cli de llama.cpp (instalar por separado).
No se incluye el modelo en la ISO. No se inicia ningún servicio automático.

Desde moonos/moonai en Linux:

    python3 model.py
    printf '%s' 'Explícame qué es Linux' | python3 core.py

Pruebas unitarias sin descargar pesos:

    python3 -m unittest test_core

La descarga requiere consentimiento, aproximadamente 1.12 GB de almacenamiento
y verifica SHA-256. El perfil ligero comprueba la RAM disponible antes de ejecutar.
El umbral es preventivo, no una garantía contra falta de memoria.

Pendiente: inferencia real, evaluación en español, consumo de RAM/CPU,
integración gráfica, búsqueda web consentida y pruebas de gaming.
