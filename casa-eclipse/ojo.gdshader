shader_type spatial;
render_mode unshaded, shadows_disabled;
// un ojo que se recorta como con párpados: arriba y abajo van de 0 a 1
uniform float arriba = 0.0;
uniform float abajo = 0.0;
uniform float ladeo = 0.0;
varying vec3 p;
void vertex() { p = VERTEX / 0.05; }
void fragment() {
	if (p.y > 1.02 - arriba * 1.9 + ladeo * p.x) discard;
	if (p.y < -1.02 + abajo * 1.75 - p.x * p.x * 0.55 * step(0.01, abajo)) discard;
	ALBEDO = vec3(1.0, 0.93, 0.80) * 1.7;
}
