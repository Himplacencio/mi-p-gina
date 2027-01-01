shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// la corona del eclipse: siempre mira a la cámara
uniform float fuerza = 1.0;
uniform vec3 dentro : source_color = vec3(1.0, 0.78, 0.45);
uniform vec3 fuera : source_color = vec3(0.62, 0.32, 1.0);
void vertex() {
	mat4 m = mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = VIEW_MATRIX * m;
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	float rayos = 0.85 + 0.15 * sin(a * 7.0 + TIME * 0.35) * sin(a * 11.0 - TIME * 0.22);
	float c = smoothstep(0.34, 0.43, r) * pow(max(0.0, 1.0 - (r - 0.40) / 0.60), 2.3) * rayos;
	ALBEDO = mix(dentro * 1.7, fuera * 1.15, smoothstep(0.42, 0.72, r));
	ALPHA = clamp(c * fuerza, 0.0, 1.0);
}
