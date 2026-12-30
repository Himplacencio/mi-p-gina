shader_type canvas_item;
// el círculo del telescopio

void fragment() {
	vec2 p = (UV - 0.5) * vec2(SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x, 1.0);
	COLOR = vec4(0.0, 0.0, 0.0, smoothstep(0.40, 0.445, length(p)));
}
