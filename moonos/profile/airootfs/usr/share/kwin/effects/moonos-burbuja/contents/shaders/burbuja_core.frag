#version 140

// MoonOS: muestra la ventana dentro de un círculo que crece. Cerca del borde la imagen se dobla, como en una burbuja.
#include "colormanagement.glsl"

uniform sampler2D sampler;
uniform int textureWidth;
uniform int textureHeight;
uniform vec4 modulation;
uniform float progreso;

in vec2 texcoord0;
out vec4 color;

void main()
{
    vec2 tam = vec2(float(textureWidth), float(textureHeight));
    vec2 v = (texcoord0 - 0.5) * tam;
    float d = length(v);
    float total = length(tam) * 0.5 + 24.0;
    float r = progreso * total;
    float queda = 1.0 - progreso;
    float grueso = 26.0 + 120.0 * queda;                      // ancho de la zona que se dobla
    float k = clamp((d - (r - grueso)) / grueso, 0.0, 1.0);   // 0 adentro, 1 en el borde
    vec2 dir = v / max(d, 1.0);
    vec2 uv = (v - dir * k * k * k * 95.0 * queda) / tam + 0.5;
    vec4 c = texture(sampler, uv);
    float dentro = 1.0 - smoothstep(r - 1.5, r + 1.0, d);
    c.rgb += vec3(1.0, 1.0, 1.0) * c.a * pow(k, 10.0) * 0.55 * queda;   // filo de luz
    c *= dentro * smoothstep(0.0, 0.10, progreso);
    c = sourceEncodingToNitsInDestinationColorspace(c);
    color = nitsToDestinationEncoding(c * modulation);
}
