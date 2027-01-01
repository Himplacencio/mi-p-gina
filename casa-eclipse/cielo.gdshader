shader_type sky;
// estrellas fijas: en la Luna no hay aire, así que no titilan
uniform float claridad = 0.0;
float azar(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
void sky() {
	vec3 d = normalize(EYEDIR);
	vec3 col = mix(vec3(0.006, 0.008, 0.022), vec3(0.02, 0.022, 0.05), smoothstep(-0.1, 0.6, 1.0 - abs(d.y)) * (0.5 + claridad));
	float via = exp(-pow(dot(d, normalize(vec3(0.5, 0.55, 0.67))), 2.0) * 9.0);
	col += vec3(0.030, 0.026, 0.055) * via;
	for (int k = 0; k < 2; k++) {
		vec3 q = d * (k == 0 ? 90.0 : 190.0);
		vec3 c = floor(q);
		float h = azar(c + float(k) * 7.0);
		float corte = k == 0 ? 0.988 : 0.984 - via * 0.012;
		if (h > corte) {
			vec3 centro = c + 0.3 + 0.4 * vec3(azar(c + 1.3), azar(c + 2.7), azar(c + 4.1));
			float r = length(q - centro);
			float b = smoothstep(k == 0 ? 0.20 : 0.28, 0.0, r) * (0.7 + 1.6 * azar(c + 9.0));
			col += b * mix(vec3(0.75, 0.85, 1.0), vec3(1.0, 0.88, 0.72), azar(c + 5.5));
		}
	}
	COLOR = col;
}
