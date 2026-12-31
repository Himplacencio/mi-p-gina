# De dónde sale la voz

- Motor: [BlueTTS](https://github.com/maxmelichov/BlueTTS) (`blue-onnx`) y sus modelos BlueV3, de Maxim Melichov y colaboradores, licencia MIT.
- El decodificador de audio (`modelos/vocoder.onnx`) viene de Supertonic 3, de Supertone Inc., licencia BigScience OpenRAIL-M: no se puede usar para dañar, engañar ni hacerse pasar por alguien. Texto completo: https://huggingface.co/notmax123/BlueV3-onnx/blob/main/LICENSE.OpenRAIL-M
- polyg2p (cómo se pronuncia cada palabra): Apache 2.0. ONNX Runtime: MIT. NumPy: BSD.
- Voces de Chispa, Bulón, Cobre, Pixel y Nona: `emma`, `adam`, `daniel`, `ethan` y `maya` de BlueV3, hechas con grabaciones de LibriTTS-R (Y. Koizumi y otros, Interspeech 2023), licencia CC BY 4.0.
- La voz de Eclipse es una prueba personal del dueño de MoonOS: no está en el repositorio ni se publica.
