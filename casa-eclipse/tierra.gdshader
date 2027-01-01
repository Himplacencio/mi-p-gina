shader_type spatial;
render_mode unshaded;
uniform vec3 sol = vec3(0.6, 0.35, 0.7);
varying vec3 n;
float azar(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float ruido(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(azar(i), azar(i + vec3(1,0,0)), f.x), mix(azar(i + vec3(0,1,0)), azar(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(azar(i + vec3(0,0,1)), azar(i + vec3(1,0,1)), f.x), mix(azar(i + vec3(0,1,1)), azar(i + vec3(1,1,1)), f.x), f.y), f.z);
}
float capas(vec3 p) { float s = 0.0; float a = 0.5; for (int i = 0; i < 5; i++) { s += a * ruido(p); p = p * 2.03 + 1.7; a *= 0.5; } return s; }
void vertex() { n = normalize(VERTEX); }
void fragment() {
	vec3 d = normalize(n);
	float t = TIME * 0.004;
	vec3 g = vec3(d.x * cos(t) - d.z * sin(t), d.y, d.x * sin(t) + d.z * cos(t));
	float suelo = smoothstep(0.50, 0.54, capas(g * 2.1 + 3.0));
	vec3 mar = mix(vec3(0.01, 0.07, 0.22), vec3(0.03, 0.22, 0.42), capas(g * 5.0));
	vec3 campo = mix(vec3(0.10, 0.26, 0.09), vec3(0.42, 0.34, 0.18), smoothstep(0.35, 0.65, capas(g * 4.0 + 9.0)));
	vec3 col = mix(mar, campo, suelo);
	col = mix(col, vec3(0.86, 0.92, 0.97), smoothstep(0.80, 0.90, abs(d.y) + 0.10 * capas(g * 6.0)));
	float nube = smoothstep(0.50, 0.72, capas(g * 3.4 + vec3(TIME * 0.006, 0.0, 5.0)));
	col = mix(col, vec3(0.95), nube * 0.85);
	float dia = smoothstep(-0.12, 0.35, dot(d, normalize(sol)));
	col = col * (0.03 + 1.05 * dia);
	float borde = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.6);
	ALBEDO = col + vec3(0.22, 0.48, 1.0) * borde * (0.15 + dia);
}
