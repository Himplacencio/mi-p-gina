extends Node3D
## La casa de Eclipse: arma el mundo, mueve a la visita y lleva la conversación.
##   godot --path . -- [--hora=21.5]   para verla a otra hora

const DATOS := [
	"En la Luna pesas como la sexta parte que en la Tierra. Por eso acá se camina a saltitos.",
	"La Tierra casi no se mueve en el cielo de la Luna: siempre está más o menos en el mismo lugar.",
	"Un día completo en la Luna, de un amanecer al siguiente, dura unos 29 días y medio de la Tierra.",
	"La Luna se aleja de la Tierra unos 3,8 centímetros al año, más o menos lo que crece una uña.",
	"En la Luna no hay viento: las huellas de los astronautas pueden durar millones de años.",
	"La luz del Sol que rebota en la Luna tarda poco más de un segundo en llegar a la Tierra.",
	"Un eclipse de Sol pasa cuando la Luna tapa al Sol. Lo que se ve alrededor se llama corona. De ahí viene mi cara.",
	"Entre 1969 y 1972 caminaron doce personas por la Luna.",
]
const SIN_IA := {
	"como estas|cómo estás|que tal|qué tal": "Tranquilo, como todo en la Luna. ¿Y tú, cómo va tu día?",
	"quien eres|quién eres|que eres|qué eres": "Soy Eclipse, la IA de MoonOS. Esta es mi casa, y tú eres mi visita.",
	"que haces|qué haces|haciendo": "Ahora mismo, {haciendo}.",
	"tierra": "Desde acá se ve entera. Prueba el telescopio, está en el jardín.",
	"vecina|luna": "Luna vive en la casa de la colina. De noche se le ve la luz prendida.",
	"planta|jardin|jardín|tomate": "Los riego dos veces al día. Con esta gravedad, el agua cae lentito.",
	"gracias": "De nada. Para eso estamos.",
	"chao|adios|adiós|nos vemos": "¡Vuelve cuando quieras! La puerta nunca tiene llave.",
	"hola|buenas|hey": "¡Hola! Qué bueno tener visita. Acá sobra el espacio, así que como en tu casa.",
}
var hora := 12.0
var hora_fija := -1.0
var visita: CharacterBody3D
var camara: Camera3D
var eclipse: Eclipse
var puerta: Node3D
var abierta := 0.0
var quiere_abierta := false
var toco := false
var sol: DirectionalLight3D
var entorno: Environment
var de_noche: Array = []
var velador: OmniLight3D
var arcos := Node3D.new()
var lente: ColorRect
var bulto: MeshInstance3D      ## la cobija cuando hay alguien debajo
var telescopio := false
var cosas: Array = []          ## [posición, radio, texto, función]
var cerca := -1
var giro := Vector2.ZERO
var recuerdos := {"nombre": "", "visitas": 0, "notas": []}
var charla: Array = []
var hablando := false
var esperando := false
var hay_ia := false
var hilo: Thread
var puente := ""
var letras := 0.0
var pantalla: CanvasLayer
var aviso: Label
var titulo: Control
var panel: PanelContainer
var dice: RichTextLabel
var quien: Label
var escribe: LineEdit
var subtitulo: Label
var cuaderno: PanelContainer
var menu: PanelContainer
var blip: AudioStreamPlayer
var golpe: AudioStreamPlayer
var foto := ""

func _ready() -> void:
	randomize()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--hora="):
			hora_fija = a.trim_prefix("--hora=").to_float()
		elif a.begins_with("--foto="):
			foto = a.trim_prefix("--foto=")
	_teclas()
	_cielo()
	_suelo()
	_casa()
	_adentro()
	_jardin()
	_lejos()
	Piezas.juntar(self, [puerta, bulto, arcos])
	eclipse = Eclipse.new()
	add_child(eclipse)
	_visita()
	_sonidos()
	_pantalla()
	_lee_recuerdos()
	hora = _hora()
	eclipse.ubicar(hora)
	_luz_del_dia()
	_en_hilo("estado", {}, func(r: Dictionary) -> void: hay_ia = r.get("ia", false))
	if foto == "":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		_presenta()

func _hora() -> float:
	if hora_fija >= 0.0:
		return fmod(hora_fija, 24.0)
	var h := Time.get_time_dict_from_system()
	return h.hour + h.minute / 60.0

func _teclas() -> void:
	var t := {"adelante": [KEY_W, KEY_UP], "atras": [KEY_S, KEY_DOWN], "izquierda": [KEY_A, KEY_LEFT], "derecha": [KEY_D, KEY_RIGHT], "saltar": [KEY_SPACE], "usar": [KEY_E]}
	var m := {"saltar": JOY_BUTTON_A, "usar": JOY_BUTTON_X}
	for k in t:
		InputMap.add_action(k, 0.2)
		for c in t[k]:
			var e := InputEventKey.new()
			e.physical_keycode = c
			InputMap.action_add_event(k, e)
		if m.has(k):
			var b := InputEventJoypadButton.new()
			b.button_index = m[k]
			InputMap.action_add_event(k, b)
	for k in [["izquierda", JOY_AXIS_LEFT_X, -1.0], ["derecha", JOY_AXIS_LEFT_X, 1.0], ["adelante", JOY_AXIS_LEFT_Y, -1.0], ["atras", JOY_AXIS_LEFT_Y, 1.0]]:
		var j := InputEventJoypadMotion.new()
		j.axis = k[1]
		j.axis_value = k[2]
		InputMap.action_add_event(k[0], j)

# ---------------------------------------------------------------- el mundo
func _cielo() -> void:
	entorno = Environment.new()
	entorno.background_mode = Environment.BG_SKY
	var s := Sky.new()
	var m := ShaderMaterial.new()
	m.shader = load("res://cielo.gdshader")
	s.sky_material = m
	s.radiance_size = Sky.RADIANCE_SIZE_32
	entorno.sky = s
	entorno.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	entorno.tonemap_mode = Environment.TONE_MAPPER_ACES
	entorno.tonemap_white = 4.0
	entorno.glow_enabled = true
	entorno.glow_intensity = 0.55
	entorno.glow_bloom = 0.04
	entorno.glow_hdr_threshold = 1.0
	var w := WorldEnvironment.new()
	w.environment = entorno
	add_child(w)
	sol = DirectionalLight3D.new()
	sol.shadow_enabled = true
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.directional_shadow_max_distance = 34.0
	sol.shadow_normal_bias = 1.7
	sol.shadow_blur = 1.4
	add_child(sol)
	var tm := ShaderMaterial.new()
	tm.shader = load("res://tierra.gdshader")
	Piezas.bola(self, 17.0, tm, Vector3(58, 62, -150), Vector3.ONE, 64)

func _altura(x: float, z: float, r: FastNoiseLite, crateres: Array) -> float:
	var d := Vector2(x, z).length()
	var h := r.get_noise_2d(x, z) * 2.6 + r.get_noise_2d(x * 5.0, z * 5.0) * 0.22
	h += smoothstep(45.0, 100.0, d) * (5.0 + 14.0 * absf(r.get_noise_2d(x * 0.6 + 90.0, z * 0.6)))
	for c in crateres:
		var q: float = Vector2(x - c.x, z - c.y).length() / c.z
		if q < 1.7:
			h += c.z * (0.16 * exp(-pow((q - 1.0) * 4.5, 2.0)) - 0.24 * (1.0 - smoothstep(0.0, 1.0, q)))
	return lerpf(0.0, h, smoothstep(15.5, 24.0, d))

func _suelo() -> void:
	var r := FastNoiseLite.new()
	r.seed = 7
	r.frequency = 0.018
	var az := RandomNumberGenerator.new()
	az.seed = 12
	var crateres: Array = []
	for i in 44:
		var a := az.randf() * TAU
		var d := az.randf_range(24.0, 115.0)
		crateres.append(Vector3(cos(a) * d, sin(a) * d, az.randf_range(1.6, 8.5)))
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 150
	var paso := 1.7
	for iz in n + 1:
		for ix in n + 1:
			var x := (ix - n / 2.0) * paso
			var z := (iz - n / 2.0) * paso
			var tono := 0.92 + 0.16 * r.get_noise_2d(x * 9.0, z * 9.0)
			s.set_color(Color(0.36, 0.36, 0.41) * tono)
			s.add_vertex(Vector3(x, _altura(x, z, r, crateres) - 0.02, z))
	for iz in n:
		for ix in n:
			var i := iz * (n + 1) + ix
			for k in [i, i + 1, i + n + 1, i + 1, i + n + 2, i + n + 1]:
				s.add_index(k)
	s.generate_normals()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 1.0
	Piezas.pon(self, s.commit(), m)
	var piso := StaticBody3D.new()
	var f := CollisionShape3D.new()
	f.shape = WorldBoundaryShape3D.new()
	piso.add_child(f)
	add_child(piso)
	var roca := Piezas.mat(Color("6d6d79"), 0.0, 1.0)
	for i in 70:
		var a := az.randf() * TAU
		var d := az.randf_range(18.0, 70.0)
		var x := cos(a) * d
		var z := sin(a) * d
		var g := az.randf_range(0.12, 0.8)
		Piezas.bola(self, g, roca, Vector3(x, _altura(x, z, r, crateres) + g * 0.15, z), Vector3(1, az.randf_range(0.5, 0.8), az.randf_range(0.7, 1.2)), 8)
	# la cúpula y su aro
	var c := ShaderMaterial.new()
	c.shader = load("res://cupula.gdshader")
	Piezas.bola(self, 15.0, c, Vector3.ZERO, Vector3(1, 0.72, 1), 64)
	Piezas.aro(self, 14.75, 15.2, Piezas.mat(Color("c9d2e4"), 0.0, 0.4, 0.5), Vector3(0, 0.08, 0))
	add_child(arcos)
	for i in 8:
		var arco := Node3D.new()
		arco.rotation_degrees.y = i * 45.0 + 22.5
		arcos.add_child(arco)
		var malla := SurfaceTool.new()
		malla.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 24:
			var a0 := PI / 2.0 * j / 24.0
			var a1 := PI / 2.0 * (j + 1) / 24.0
			var p0 := Vector3(0, sin(a0) * 10.8, cos(a0) * 15.0)
			var p1 := Vector3(0, sin(a1) * 10.8, cos(a1) * 15.0)
			var l := Vector3(0.045, 0, 0)
			var norma := -p0.normalized()
			for v in [p0 - l, p0 + l, p1 + l, p0 - l, p1 + l, p1 - l]:
				malla.set_normal(norma)
				malla.add_vertex(v)
		var mm: StandardMaterial3D = Piezas.mat(Color("aab6cf"), 0.0, 0.4, 0.4).duplicate()
		mm.cull_mode = BaseMaterial3D.CULL_DISABLED
		Piezas.pon(arco, malla.commit(), mm)

func _casa() -> void:
	var casa := Node3D.new()
	casa.position = Vector3(0, 0, -4)
	add_child(casa)
	var pared := Piezas.mat(Color("d9cdbb"))
	var marco := Piezas.mat(Color("c97b46"))
	var techo := Piezas.mat(Color("5d4b8c"), 0.0, 0.7)
	Piezas.tubo(casa, 4.35, 4.5, 0.12, Piezas.mat(Color("a9713f")), Vector3(0, 0.06, 0), Vector3.ZERO, true, 64)
	var r := 4.0
	var hueco := [[-10.0, 10.0, 0.0, 2.25], [42.0, 74.0, 0.95, 2.05], [-74.0, -42.0, 0.95, 2.05], [164.0, 196.0, 1.15, 2.1]]
	# pared entera por tramos, dejando la puerta y tres ventanas
	for tramo in [[10.0, 42.0], [74.0, 164.0], [196.0, 286.0], [318.0, 350.0]]:
		Piezas.muro(casa, r, 0.22, tramo[0], tramo[1], 0.12, 2.75, pared)
	Piezas.muro(casa, r, 0.22, -10.0, 10.0, 2.25, 2.75, pared)
	for h in hueco.slice(1):
		Piezas.muro(casa, r, 0.22, h[0], h[1], 0.12, h[2], pared)
		Piezas.muro(casa, r, 0.22, h[0], h[1], h[3], 2.75, pared)
		Piezas.muro(casa, r - 0.05, 0.36, h[0], h[1], h[2] - 0.07, h[2], marco, false)
		Piezas.muro(casa, r - 0.03, 0.30, h[0], h[1], h[3], h[3] + 0.07, marco, false)
		for e in [h[0], h[1], (h[0] + h[1]) / 2.0]:
			Piezas.muro(casa, r - 0.03, 0.30, e - 0.6, e + 0.6, h[2], h[3], marco, false)
		var vidrio := Piezas.muro(casa, r + 0.09, 0.02, h[0], h[1], h[2], h[3], Piezas.mat(Color(0.7, 0.85, 1.0, 0.10), 0.0, 0.05), true)
		vidrio.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for e in [-10.4, 10.4]:
		Piezas.muro(casa, r - 0.05, 0.34, e - 0.9, e + 0.9, 0.12, 2.32, marco, false)
	Piezas.muro(casa, r - 0.05, 0.34, -11.3, 11.3, 2.25, 2.36, marco, false)
	# techo: por fuera una campana, por dentro madera clara
	Piezas.domo(casa, 4.75, 2.0, techo, Vector3(0, 2.62, 0))
	var md: StandardMaterial3D = Piezas.mat(Color("ecd9bd")).duplicate()
	md.cull_mode = BaseMaterial3D.CULL_DISABLED
	var dentro := Piezas.domo(casa, 4.15, 1.45, md, Vector3(0, 2.72, 0), true)
	dentro.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	Piezas.aro(casa, 4.55, 4.85, marco, Vector3(0, 2.66, 0))
	Piezas.aro(casa, 4.16, 4.7, techo, Vector3(0, 2.66, 0)).scale.y = 0.12      # tapa el alero por debajo
	Piezas.tubo(casa, 0.24, 0.28, 0.72, pared, Vector3(-2.2, 4.34, -1.0), Vector3.ZERO)
	Piezas.tubo(casa, 0.33, 0.33, 0.10, marco, Vector3(-2.2, 4.72, -1.0))
	Piezas.bola(casa, 0.16, Piezas.mat(Color("ffb35c"), 2.0), Vector3(0, 4.72, 0))
	Piezas.aro(casa, 0.20, 0.25, Piezas.mat(Color("ffd9a0"), 1.2), Vector3(0, 4.72, 0), Vector3(75, 0, 20))
	# la puerta
	puerta = Node3D.new()
	puerta.position = Vector3(-0.68, 0.12, 0.02)
	add_child(puerta)
	var hoja := Piezas.caja(puerta, Vector3(1.36, 2.12, 0.09), Piezas.mat(Color("2f7f86")), Vector3(0.68, 1.06, 0), Vector3.ZERO, true)
	Piezas.aro(hoja, 0.20, 0.26, Piezas.mat(Color("ffcf8a"), 0.7), Vector3(0, 0.45, 0.04), Vector3(90, 0, 0))
	Piezas.bola(hoja, 0.19, Piezas.mat(Color("0d1022")), Vector3(0, 0.45, 0.03), Vector3(1, 1, 0.25))
	Piezas.bola(hoja, 0.05, Piezas.mat(Color("ffcf8a"), 0.0, 0.3, 0.8), Vector3(0.55, -0.05, 0.09))
	Piezas.bola(hoja, 0.05, Piezas.mat(Color("ffcf8a"), 0.0, 0.3, 0.8), Vector3(0.55, -0.05, -0.09))
	for x in [-1.05, 1.05]:
		Piezas.caja(self, Vector3(0.10, 0.10, 0.16), marco, Vector3(x, 2.02, 0.32))
		de_noche.append(Piezas.bola(self, 0.10, Piezas.mat(Color("ffce8a"), 2.6), Vector3(x, 1.88, 0.42)))
	de_noche.append(Piezas.luz(self, Color("ffbe7a"), 1.5, 6.0, Vector3(0, 2.3, 1.2)))
	for i in 2:
		Piezas.tubo(self, 1.3 - i * 0.25, 1.3 - i * 0.25, 0.06, Piezas.mat(Color("8f96a8")), Vector3(0, 0.03 + i * 0.0, 0.9 - i * 0.1))
	cosas.append([Vector3(0, 1.2, 0.3), 2.3, "Tocar la puerta", _toca_puerta])

func _adentro() -> void:
	var c := Node3D.new()
	c.position = Vector3(0, 0.12, -4)
	add_child(c)
	var madera := Piezas.mat(Color("b07a45"))
	var oscura := Piezas.mat(Color("7a5230"))
	var crema := Piezas.mat(Color("f6ead6"))
	# alfombra de eclipse
	Piezas.tubo(c, 1.55, 1.55, 0.02, Piezas.mat(Color("e08a4a")), Vector3(0, 0.012, 0.2), Vector3.ZERO, false, 48)
	Piezas.tubo(c, 1.32, 1.32, 0.02, Piezas.mat(Color("f3c987")), Vector3(0, 0.018, 0.2), Vector3.ZERO, false, 48)
	Piezas.tubo(c, 1.05, 1.05, 0.02, Piezas.mat(Color("23284a")), Vector3(0, 0.024, 0.2), Vector3.ZERO, false, 48)
	# cama
	Piezas.caja(c, Vector3(2.0, 0.30, 1.15), madera, Vector3(-2.25, 0.17, -1.55), Vector3.ZERO, true)
	Piezas.caja(c, Vector3(1.92, 0.18, 1.07), crema, Vector3(-2.25, 0.40, -1.55))
	Piezas.caja(c, Vector3(1.20, 0.12, 1.13), Piezas.mat(Color("4b58a8")), Vector3(-1.84, 0.46, -1.55))
	bulto = Piezas.bola(c, 0.5, Piezas.mat(Color("4b58a8")), Vector3(-1.95, 0.50, -1.55), Vector3(1.35, 0.62, 0.92))
	Piezas.caja(c, Vector3(0.10, 0.80, 1.15), oscura, Vector3(-3.27, 0.42, -1.55))
	Piezas.bola(c, 0.26, Piezas.mat(Color("ffffff")), Vector3(-2.93, 0.54, -1.55), Vector3(0.8, 0.36, 1.35))
	Piezas.tubo(c, 0.19, 0.19, 0.42, oscura, Vector3(-2.45, 0.21, -2.45), Vector3.ZERO, true)
	Piezas.tubo(c, 0.07, 0.13, 0.17, Piezas.mat(Color("ffd9a0"), 1.6), Vector3(-2.45, 0.62, -2.45))
	Piezas.tubo(c, 0.02, 0.05, 0.14, oscura, Vector3(-2.45, 0.49, -2.45))
	velador = Piezas.luz(c, Color("ffb469"), 0.7, 3.4, Vector3(-2.35, 0.95, -2.3))
	# taller bajo la ventana de atrás
	Piezas.caja(c, Vector3(2.1, 0.08, 0.72), madera, Vector3(0.35, 0.78, -3.18), Vector3.ZERO, true)
	for x in [-0.60, 1.30]:
		Piezas.caja(c, Vector3(0.09, 0.76, 0.62), oscura, Vector3(x, 0.38, -3.18), Vector3.ZERO, true)
	var gris := Piezas.mat(Color("a7b2c8"), 0.0, 0.4, 0.5)
	Piezas.caja(c, Vector3(0.24, 0.20, 0.18), gris, Vector3(0.35, 0.94, -3.12))                       # el robot que arregla
	Piezas.bola(c, 0.10, gris, Vector3(0.35, 1.13, -3.12))
	Piezas.bola(c, 0.025, Piezas.mat(Color("6fe3ff"), 2.2), Vector3(0.315, 1.14, -3.03))
	Piezas.bola(c, 0.025, Piezas.mat(Color("6fe3ff"), 2.2), Vector3(0.385, 1.14, -3.03))
	Piezas.tubo(c, 0.05, 0.05, 0.10, Piezas.mat(Color("d8644c")), Vector3(0.95, 0.87, -3.22))
	for i in 3:
		Piezas.caja(c, Vector3(0.012, 0.18, 0.012), Piezas.mat([Color("f0b13c"), Color("4fb3a5"), Color("5b78d8")][i]), Vector3(0.93 + i * 0.02, 0.97, -3.22), Vector3(8 * (i - 1), 0, 8 * (i - 1)))
	Piezas.caja(c, Vector3(0.26, 0.03, 0.34), Piezas.mat(Color("a8475a")), Vector3(-0.32, 0.835, -3.05), Vector3(0, 18, 0))   # el cuaderno
	Piezas.caja(c, Vector3(0.24, 0.032, 0.32), crema, Vector3(-0.315, 0.837, -3.05), Vector3(0, 18, 0))
	Piezas.tubo(c, 0.02, 0.07, 0.34, oscura, Vector3(0.72, 0.99, -3.36))
	Piezas.tubo(c, 0.05, 0.13, 0.13, Piezas.mat(Color("4fb3a5")), Vector3(0.70, 1.19, -3.32), Vector3(14, 0, 0))
	Piezas.luz(c, Color("ffdca8"), 0.8, 2.6, Vector3(0.62, 1.35, -2.9))
	# estante con libros
	var e := Node3D.new()
	e.position = Vector3(3.02, 0, -1.75)
	e.rotation_degrees.y = -60
	c.add_child(e)
	Piezas.caja(e, Vector3(1.36, 1.95, 0.05), oscura, Vector3(0, 0.975, -0.15), Vector3.ZERO, true)
	for x in [-0.68, 0.68]:
		Piezas.caja(e, Vector3(0.05, 1.95, 0.34), madera, Vector3(x, 0.975, 0), Vector3.ZERO, true)
	var az := RandomNumberGenerator.new()
	az.seed = 3
	var tintas := ["a8475a", "4b58a8", "e0a04a", "4fb3a5", "7a5cb0", "d8644c", "f0e2c8", "35597a"]
	for f in 5:
		var y := 0.06 + f * 0.46
		Piezas.caja(e, Vector3(1.36, 0.04, 0.34), madera, Vector3(0, minf(y, 1.93), 0))
		if f == 4:
			break
		var x := -0.62
		while x < 0.52:
			var an := az.randf_range(0.035, 0.075)
			var al := az.randf_range(0.24, 0.36)
			if az.randf() > 0.12:
				Piezas.caja(e, Vector3(an, al, 0.22), Piezas.mat(Color(tintas[az.randi() % tintas.size()])), Vector3(x + an / 2.0, y + 0.02 + al / 2.0, 0.02), Vector3(0, 0, -7.0 if az.randf() > 0.9 else 0.0))
			x += an + 0.006
	Piezas.bola(e, 0.11, Piezas.mat(Color("d9d9e2")), Vector3(0.4, 2.08, 0.0))
	# sillón
	var s := Node3D.new()
	s.position = Vector3(1.85, 0, 1.55)
	s.rotation_degrees.y = 215
	c.add_child(s)
	var tela := Piezas.mat(Color("d2694f"))
	Piezas.capsula(s, 0.20, 1.02, tela, Vector3(0, 0.28, 0.02), Vector3(0, 0, 90))
	Piezas.caja(s, Vector3(0.78, 0.26, 0.66), tela, Vector3(0, 0.24, 0.05), Vector3.ZERO, true)
	Piezas.caja(s, Vector3(0.80, 0.78, 0.20), tela, Vector3(0, 0.66, -0.34), Vector3(-10, 0, 0), true)
	Piezas.capsula(s, 0.115, 0.98, tela, Vector3(0, 1.05, -0.41), Vector3(0, 0, 90))
	for x in [-0.46, 0.46]:
		Piezas.capsula(s, 0.11, 0.80, tela, Vector3(x, 0.50, 0.02), Vector3(90, 0, 0))
	Piezas.bola(s, 0.20, Piezas.mat(Color("f3c987")), Vector3(-0.22, 0.56, -0.16), Vector3(1, 1, 0.45))
	Piezas.tubo(c, 0.02, 0.02, 1.5, oscura, Vector3(2.75, 0.75, 1.75))
	Piezas.tubo(c, 0.14, 0.26, 0.28, Piezas.mat(Color("ffe2b0"), 1.5), Vector3(2.75, 1.58, 1.75))
	Piezas.luz(c, Color("ffc98a"), 1.0, 4.2, Vector3(2.5, 1.6, 1.5))
	# cocina
	var k := Node3D.new()
	k.position = Vector3(-3.15, 0, 1.1)
	k.rotation_degrees.y = 90
	c.add_child(k)
	Piezas.caja(k, Vector3(1.75, 0.84, 0.62), Piezas.mat(Color("5e9e97")), Vector3(0, 0.42, 0), Vector3.ZERO, true)
	Piezas.caja(k, Vector3(1.85, 0.06, 0.70), crema, Vector3(0, 0.87, 0))
	for x in [-0.44, 0.44]:
		Piezas.bola(k, 0.03, Piezas.mat(Color("ffcf8a")), Vector3(x + 0.28 * signf(-x), 0.62, 0.32))
		Piezas.caja(k, Vector3(0.012, 0.74, 0.01), Piezas.mat(Color("467a74")), Vector3(0, 0.43, 0.313))
	Piezas.tubo(k, 0.17, 0.15, 0.16, Piezas.mat(Color("d8644c")), Vector3(-0.45, 0.98, 0.0))
	Piezas.tubo(k, 0.175, 0.175, 0.02, Piezas.mat(Color("b84f3b")), Vector3(-0.45, 1.07, 0.0))
	Piezas.bola(k, 0.03, oscura, Vector3(-0.45, 1.10, 0.0))
	Piezas.tubo(k, 0.17, 0.09, 0.09, Piezas.mat(Color("e9d9c0")), Vector3(0.45, 0.94, 0.05))
	for i in 4:
		Piezas.bola(k, 0.06, Piezas.mat(Color("e2553d") if i < 3 else Color("e9b03c")), Vector3(0.45 + cos(i * 1.7) * 0.07, 1.0 + (0.04 if i == 3 else 0.0), 0.05 + sin(i * 1.7) * 0.07))
	# lámpara del techo y plantas
	Piezas.tubo(c, 0.012, 0.012, 1.3, oscura, Vector3(0, 3.38, 0.1))
	Piezas.bola(c, 0.19, Piezas.mat(Color("ffe6bd"), 1.8), Vector3(0, 2.68, 0.1))
	for i in 8:      # vigas
		var v := Node3D.new()
		v.rotation_degrees.y = i * 45.0 + 22.5
		c.add_child(v)
		for j in 8:
			var a0 := PI / 2.0 * j / 8.0
			var a1 := PI / 2.0 * (j + 1) / 8.0
			var p0 := Vector3(0, 2.58 + sin(a0) * 1.42, cos(a0) * 4.08)
			var p1 := Vector3(0, 2.58 + sin(a1) * 1.42, cos(a1) * 4.08)
			var q := Piezas.caja(v, Vector3(0.10, 0.09, p0.distance_to(p1) + 0.03), madera, (p0 + p1) / 2.0)
			q.rotation.x = atan2(p1.y - p0.y, p0.z - p1.z)
	var lampara := Piezas.luz(c, Color("ffd6a0"), 1.7, 7.5, Vector3(0, 2.35, 0.1))
	lampara.shadow_enabled = false
	for p in [Vector3(-1.35, 0, -2.95), Vector3(1.75, 0, -2.75)]:
		_maceta(c, p, 0.8)
	cosas.append([Vector3(-0.35, 0.95, -7.0), 1.5, "Leer el cuaderno", _abre_cuaderno])
	cosas.append([Vector3(2.9, 1.1, -5.6), 1.6, "Sacar un libro", func() -> void: _dice_suelto("Un libro dice: " + DATOS.pick_random())])
	cosas.append([Vector3(-3.0, 0.9, -2.9), 1.3, "Oler la olla", func() -> void: _dice_suelto(["Huele a sopa de tomate.", "Huele a pan recién hecho.", "Todavía le falta un rato."].pick_random())])

func _maceta(p: Node, donde: Vector3, g: float) -> void:
	var m := Node3D.new()
	m.position = donde
	m.scale = Vector3.ONE * g
	p.add_child(m)
	Piezas.tubo(m, 0.20, 0.14, 0.30, Piezas.mat(Color("cf7a52")), Vector3(0, 0.15, 0))
	Piezas.tubo(m, 0.175, 0.175, 0.02, Piezas.mat(Color("4a3527")), Vector3(0, 0.295, 0))
	for i in 9:
		var a := i * 2.4
		var alto := 0.42 + 0.05 * (i % 4)
		var h := Piezas.bola(m, 0.20, Piezas.mat(Color("4f9d5b") if i % 2 else Color("6fbb62")), Vector3(cos(a) * 0.12, 0.30 + alto * 0.55, sin(a) * 0.12), Vector3(0.28, 1.25, 0.10), 12)
		h.rotation = Vector3(sin(a) * 0.55, -a + PI / 2.0, -cos(a) * 0.0 + 0.25)

func _jardin() -> void:
	var az := RandomNumberGenerator.new()
	az.seed = 21
	var pasto := Piezas.mat(Color("4c8748"))
	for m in [[Vector3(-7.2, 0, 6.0), 4.6], [Vector3(7.2, 0, 5.4), 4.6], [Vector3(-3.2, 0, 11.2), 2.4], [Vector3(-8.6, 0, -2.6), 3.4], [Vector3(8.4, 0, -3.0), 3.6]]:
		Piezas.tubo(self, m[1], m[1] + 0.12, 0.05, pasto, m[0] + Vector3(0, 0.02, 0), Vector3.ZERO, false, 40)
	var piedra := Piezas.mat(Color("8f93a3"))
	for i in 11:
		var z := 1.9 + i * 1.05
		Piezas.tubo(self, 0.42, 0.45, 0.07, piedra, Vector3(sin(i * 1.9) * 0.22, 0.03, z), Vector3(0, i * 37, 0), false, 9)
	# cajones con plantas
	for lado in [-1.0, 1.0]:
		for f in 2:
			var c := Node3D.new()
			c.position = Vector3(4.75 * lado + f * 1.75 * lado, 0, 5.4)
			add_child(c)
			Piezas.caja(c, Vector3(1.05, 0.42, 3.4), Piezas.mat(Color("a9713f")), Vector3(0, 0.21, 0), Vector3.ZERO, true)
			Piezas.caja(c, Vector3(0.93, 0.03, 3.28), Piezas.mat(Color("46301f")), Vector3(0, 0.425, 0))
			for i in 9:
				var p := Vector3(-0.22 if i % 2 else 0.22, 0.43, -1.42 + i * 0.355)
				if lado > 0.0:
					_tomate(c, p, az)
				else:
					_flor(c, p, az)
	# el árbol
	var a := Node3D.new()
	a.position = Vector3(-7.6, 0, 9.0)
	add_child(a)
	Piezas.tubo(a, 0.16, 0.30, 2.5, Piezas.mat(Color("80573a")), Vector3(0, 1.25, 0), Vector3.ZERO, true, 14)
	for i in 9:
		var an := i * 2.39
		Piezas.bola(a, az.randf_range(0.75, 1.05), Piezas.mat([Color("68b06a"), Color("7cc274"), Color("559a5e")][i % 3]), Vector3(cos(an) * 0.85, 2.7 + (i % 4) * 0.36, sin(an) * 0.85), Vector3(1, 0.82, 1), 16)
	for i in 8:
		var an := i * 1.9
		Piezas.bola(a, 0.10, Piezas.mat(Color("ffb35c"), 0.9), Vector3(cos(an) * 1.5, 2.35 + (i % 3) * 0.5, sin(an) * 1.5), Vector3.ONE, 12)
	# banca
	var b := Node3D.new()
	b.position = Vector3(-4.4, 0, 9.9)
	b.rotation_degrees.y = 135
	add_child(b)
	Piezas.caja(b, Vector3(1.7, 0.08, 0.5), Piezas.mat(Color("b98552")), Vector3(0, 0.46, 0), Vector3.ZERO, true)
	Piezas.caja(b, Vector3(1.7, 0.42, 0.07), Piezas.mat(Color("b98552")), Vector3(0, 0.86, -0.24), Vector3(-10, 0, 0))
	for x in [-0.7, 0.7]:
		Piezas.caja(b, Vector3(0.08, 0.46, 0.46), Piezas.mat(Color("6b7286")), Vector3(x, 0.23, 0))
	# telescopio
	var tl := Node3D.new()
	tl.position = Vector3(6.2, 0, 8.7)
	add_child(tl)
	Piezas.tubo(tl, 1.15, 1.2, 0.08, piedra, Vector3(0, 0.04, 0), Vector3.ZERO, false, 36)
	for i in 3:
		var an := i * TAU / 3.0
		Piezas.tubo(tl, 0.03, 0.03, 1.25, Piezas.mat(Color("6b7286")), Vector3(cos(an) * 0.24, 0.62, sin(an) * 0.24), Vector3(rad_to_deg(-sin(an) * 0.36), 0, rad_to_deg(cos(an) * 0.36)))
	var ca := Node3D.new()
	ca.position = Vector3(0, 1.32, 0)
	tl.add_child(ca)
	ca.look_at_from_position(ca.global_position, Vector3(58, 62, -150))
	Piezas.tubo(ca, 0.15, 0.12, 1.15, Piezas.mat(Color("f1e7d8")), Vector3(0, 0, -0.15), Vector3(-90, 0, 0))
	Piezas.tubo(ca, 0.165, 0.165, 0.10, Piezas.mat(Color("e08a4a")), Vector3(0, 0, -0.70), Vector3(-90, 0, 0))
	Piezas.tubo(ca, 0.05, 0.05, 0.20, Piezas.mat(Color("2c3363")), Vector3(0, 0, 0.50), Vector3(-90, 0, 0))
	Piezas.bola(tl, 0.10, Piezas.mat(Color("6b7286")), Vector3(0, 1.26, 0))
	cosas.append([Vector3(6.2, 1.2, 8.7), 1.9, "Mirar por el telescopio", _mira_telescopio])
	# buzón
	Piezas.caja(self, Vector3(0.08, 1.05, 0.08), Piezas.mat(Color("80573a")), Vector3(1.55, 0.52, 2.6))
	Piezas.caja(self, Vector3(0.30, 0.24, 0.46), Piezas.mat(Color("e08a4a")), Vector3(1.55, 1.12, 2.6))
	var letrero := Label3D.new()
	letrero.text = "Eclipse"
	letrero.font_size = 64
	letrero.pixel_size = 0.0021
	letrero.outline_size = 0
	letrero.modulate = Color("2a1a10")
	letrero.position = Vector3(1.55, 1.12, 2.832)
	add_child(letrero)
	# guirnaldas de luces
	for l in [[Vector3(-1.1, 2.7, 1.1), Vector3(-6.4, 3.4, 8.2)], [Vector3(1.1, 2.7, 1.1), Vector3(6.6, 3.1, 7.2)]]:
		if l[1].x > 0:
			Piezas.tubo(self, 0.04, 0.05, 3.1, Piezas.mat(Color("80573a")), Vector3(6.6, 1.55, 7.2))
		for i in 24:      # el cable
			var q0: Vector3 = l[0].lerp(l[1], i / 24.0) - Vector3(0, sin(i / 24.0 * PI) * 0.65 - 0.05, 0)
			var q1: Vector3 = l[0].lerp(l[1], (i + 1) / 24.0) - Vector3(0, sin((i + 1) / 24.0 * PI) * 0.65 - 0.05, 0)
			var hebra := Piezas.caja(self, Vector3(0.014, 0.014, q0.distance_to(q1)), Piezas.mat(Color("3a3f58")), (q0 + q1) / 2.0)
			hebra.look_at(q1)
		for i in 13:
			var f := i / 12.0
			var p: Vector3 = l[0].lerp(l[1], f) - Vector3(0, sin(f * PI) * 0.65, 0)
			de_noche.append(Piezas.bola(self, 0.055, Piezas.mat([Color("ffd08a"), Color("ff9e6b"), Color("b79bff")][i % 3], 2.4), p, Vector3.ONE, 10))
	for p in [Vector3(-2.0, 0.4, 7.4), Vector3(2.0, 0.4, 7.4), Vector3(-1.4, 0.4, 11.6), Vector3(1.4, 0.4, 11.6)]:
		Piezas.tubo(self, 0.035, 0.05, 0.42, Piezas.mat(Color("6b7286")), p - Vector3(0, 0.19, 0))
		de_noche.append(Piezas.bola(self, 0.10, Piezas.mat(Color("ffd79c"), 2.0), p + Vector3(0, 0.10, 0), Vector3(1, 0.8, 1), 14))
	for p in [Vector3(-4.2, 2.6, 5.2), Vector3(4.2, 2.5, 5.2), Vector3(0, 1.4, 11.4)]:
		de_noche.append(Piezas.luz(self, Color("ffbf85"), 1.1, 7.0, p))

func _flor(p: Node, donde: Vector3, az: RandomNumberGenerator) -> void:
	var alto := az.randf_range(0.28, 0.52)
	Piezas.tubo(p, 0.012, 0.016, alto, Piezas.mat(Color("4c8a4c")), donde + Vector3(0, alto / 2.0, 0), Vector3.ZERO, false, 6)
	Piezas.bola(p, 0.09, Piezas.mat(Color("5fa85a")), donde + Vector3(0.04, alto * 0.35, 0), Vector3(1.2, 0.35, 0.7), 10)
	var color: Color = [Color("ff8f6b"), Color("ffd166"), Color("b79bff"), Color("7fd6ff"), Color("ff9ecb")][az.randi() % 5]
	for i in 5:
		var a := i * TAU / 5.0
		Piezas.bola(p, 0.048, Piezas.mat(color), donde + Vector3(cos(a) * 0.058, alto, sin(a) * 0.058), Vector3(1, 0.5, 1), 8)
	Piezas.bola(p, 0.035, Piezas.mat(Color("fff0b8"), 0.8), donde + Vector3(0, alto + 0.012, 0), Vector3.ONE, 8)

func _tomate(p: Node, donde: Vector3, az: RandomNumberGenerator) -> void:
	Piezas.tubo(p, 0.012, 0.012, 0.95, Piezas.mat(Color("c9a26b")), donde + Vector3(0, 0.47, 0), Vector3.ZERO, false, 6)
	for i in 5:
		var a := i * 2.4 + az.randf()
		Piezas.bola(p, 0.14, Piezas.mat(Color("4d9150") if i % 2 else Color("65aa58")), donde + Vector3(cos(a) * 0.09, 0.18 + i * 0.16, sin(a) * 0.09), Vector3(1.1, 0.7, 1.1), 10)
		if i % 2 == 0 or az.randf() > 0.6:
			Piezas.bola(p, 0.052, Piezas.mat(Color("e2432f"), 0.12, 0.35), donde + Vector3(cos(a + 1.0) * 0.17, 0.16 + i * 0.15, sin(a + 1.0) * 0.17), Vector3.ONE, 10)

func _lejos() -> void:
	# la casa de Luna, en la colina
	var l := Node3D.new()
	l.position = Vector3(-34, 1.6, -34)
	l.scale = Vector3.ONE * 1.5
	add_child(l)
	Piezas.bola(l, 7.0, Piezas.mat(Color("5c5c68"), 0.0, 1.0), Vector3(0, -3.6, 0), Vector3(1.5, 0.62, 1.5), 28)
	Piezas.tubo(l, 1.6, 1.7, 1.7, Piezas.mat(Color("dfe4f2")), Vector3(0, 1.4, 0))
	Piezas.tubo(l, 0.0, 2.1, 1.3, Piezas.mat(Color("4b78c2")), Vector3(0, 2.9, 0))
	for x in [-0.6, 0.6]:
		Piezas.bola(l, 0.28, Piezas.mat(Color("ffdf9e"), 2.4), Vector3(0.95 + x * 0.55, 1.5, 1.35 - x * 0.55), Vector3(1, 1, 0.5), 14).look_at(Vector3(0, 2, 0))
	# la nave en que llegaste
	var n := Node3D.new()
	n.position = Vector3(5.5, 0.1, 19.5)
	n.rotation_degrees.y = 30
	add_child(n)
	Piezas.capsula(n, 1.05, 4.2, Piezas.mat(Color("f1f3fa"), 0.0, 0.4), Vector3(0, 2.6, 0))
	Piezas.bola(n, 0.98, Piezas.mat(Color("e08a4a")), Vector3(0, 3.95, 0), Vector3(1.06, 0.92, 1.06))
	Piezas.bola(n, 0.42, Piezas.mat(Color("18213f"), 0.0, 0.1), Vector3(0, 2.95, 0.80), Vector3(1, 1, 0.6))
	Piezas.aro(n, 0.40, 0.52, Piezas.mat(Color("c9d2e4")), Vector3(0, 2.95, 0.98), Vector3(90, 0, 0))
	for i in 3:
		var an := i * TAU / 3.0 + 0.5
		Piezas.caja(n, Vector3(0.12, 1.4, 0.75), Piezas.mat(Color("e08a4a")), Vector3(sin(an) * 1.25, 0.75, cos(an) * 1.25), Vector3(0, rad_to_deg(an), 0))

func _luz_del_dia() -> void:
	var dia := clampf(sin((hora - 6.5) / 13.0 * PI), 0.0, 1.0) if hora > 6.5 and hora < 19.5 else 0.0
	var baja := 1.0 - dia
	if dia > 0.0:
		sol.rotation_degrees = Vector3(-14.0 - dia * 30.0, lerpf(-78.0, 72.0, (hora - 6.5) / 13.0) + 20.0, 0)
		sol.light_color = Color(1.0, 0.96, 0.90).lerp(Color(1.0, 0.72, 0.45), pow(baja, 2.0))
		sol.light_energy = 0.45 + dia * 0.75
	else:      # de noche alumbra la Tierra
		sol.rotation_degrees = Vector3(-24, 200, 0)
		sol.light_color = Color(0.55, 0.70, 1.0)
		sol.light_energy = 0.42
	entorno.ambient_light_color = Color(0.36, 0.40, 0.62).lerp(Color(0.50, 0.54, 0.72), dia)
	entorno.ambient_light_energy = lerpf(0.40, 0.46, dia)
	for n in de_noche:      # de día se apagan las luces; los focos se quedan a la vista
		if n is Light3D:
			n.visible = dia < 0.45

# ---------------------------------------------------------------- la visita
func _visita() -> void:
	visita = CharacterBody3D.new()
	visita.position = Vector3(0, 0.1, 12.6)
	var f := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = 0.26
	c.height = 1.5
	f.shape = c
	f.position.y = 0.75
	visita.add_child(f)
	add_child(visita)
	camara = Camera3D.new()
	camara.position.y = 1.42
	camara.fov = 72
	camara.near = 0.06
	camara.far = 400
	visita.add_child(camara)
	eclipse.visita = visita

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var s := 0.0006 if telescopio else 0.0024
		giro -= e.relative * s
		giro.y = clampf(giro.y, -1.35, 1.35)
	elif e is InputEventKey and e.pressed and e.keycode == KEY_F11:
		_agranda()
	elif e.is_action_pressed("ui_cancel"):
		if telescopio:
			_mira_telescopio()
		elif cuaderno.visible:
			_cierra(cuaderno)
		elif hablando:
			_termina()
		elif menu.visible:
			_cierra(menu)
		else:
			_abre(menu)
	elif e.is_action_pressed("usar") and not _ocupado():
		if telescopio:
			_mira_telescopio()
		elif cerca == -2:
			_empieza()
		elif cerca >= 0:
			cosas[cerca][3].call()

func _notification(q: int) -> void:
	if q == NOTIFICATION_APPLICATION_FOCUS_OUT:      # con otra ventana encima casi no se dibuja
		Engine.max_fps = 8
	elif q == NOTIFICATION_APPLICATION_FOCUS_IN:
		Engine.max_fps = 60
	elif q == NOTIFICATION_EXIT_TREE and hilo and hilo.is_started():
		hilo.wait_to_finish()

func _ocupado() -> bool:
	return hablando or cuaderno.visible or menu.visible

func _physics_process(d: float) -> void:
	if not _ocupado() and Input.get_connected_joypads().size() > 0:
		var j := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
		if j.length() > 0.18:
			giro -= j * d * (0.5 if telescopio else 2.4)
			giro.y = clampf(giro.y, -1.35, 1.35)
	if hablando:      # se mira a Eclipse mientras hablan
		var v := eclipse.cabeza.global_position - camara.global_position
		giro.x = lerp_angle(giro.x, atan2(-v.x, -v.z), minf(1.0, d * 5.0))
		giro.y = lerpf(giro.y, atan2(v.y - 0.16, Vector2(v.x, v.z).length()), minf(1.0, d * 5.0))
	visita.rotation.y = giro.x
	camara.rotation.x = giro.y
	camara.fov = lerpf(camara.fov, 11.0 if telescopio else 72.0, minf(1.0, d * 6.0))
	var m := Vector2.ZERO if _ocupado() or telescopio else Input.get_vector("izquierda", "derecha", "adelante", "atras")
	var v3 := visita.transform.basis * Vector3(m.x, 0, m.y) * 3.1
	if hablando:      # ni encima ni al otro lado de la casa
		var c := (visita.global_position - eclipse.cabeza.global_position) * Vector3(1, 0, 1)
		if c.length() < 1.45:
			v3 = c.normalized() * 1.1
	visita.velocity.x = lerpf(visita.velocity.x, v3.x, minf(1.0, d * 9.0))
	visita.velocity.z = lerpf(visita.velocity.z, v3.z, minf(1.0, d * 9.0))
	if visita.is_on_floor():
		if Input.is_action_just_pressed("saltar") and not _ocupado() and not telescopio:
			visita.velocity.y = 2.6
	else:
		visita.velocity.y -= 3.2 * d      # menos gravedad que en la Tierra
	if visita.is_on_wall() and visita.is_on_floor() and m.length() > 0.1 and visita.position.z < 0.9 and visita.position.z > 0.0 and visita.position.y < 0.1:
		visita.position.y += 0.13       # el escalón de la entrada
	visita.move_and_slide()
	var p := Vector2(visita.position.x, visita.position.z)
	if p.length() > 14.1:
		p = p.normalized() * 14.1
		visita.position.x = p.x
		visita.position.z = p.y
	if telescopio:      # se mira desde arriba de la cúpula: abajo tapan los tomates
		camara.position.y = 12.5
	else:
		camara.position.y = 1.42 + (sin(Time.get_ticks_msec() * 0.0075) * 0.018 if m.length() > 0.2 and visita.is_on_floor() else 0.0)

func _process(d: float) -> void:
	hora = _hora()
	eclipse.hora = hora
	bulto.visible = eclipse.postura == "dormir"
	if Engine.get_process_frames() % 120 == 0:
		_luz_del_dia()
	# la puerta se abre para la visita y para Eclipse
	var e := eclipse.position
	var pasa := not eclipse.camino.is_empty() and Vector2(e.x, e.z - 0.1).length() < 1.4
	var lejos := visita.position.distance_to(Vector3(0, 0, 0)) > 4.2
	if lejos and quiere_abierta and visita.position.z > 0.0:
		quiere_abierta = false
	abierta = move_toward(abierta, 1.0 if quiere_abierta or pasa else 0.0, d * 1.4)
	puerta.rotation_degrees.y = smoothstep(0.0, 1.0, abierta) * 105.0
	_que_hay_cerca()
	_escribe_de_a_poco(d)

func _que_hay_cerca() -> void:
	cerca = -1
	if _ocupado() or titulo.visible and titulo.modulate.a > 0.6:
		aviso.visible = false
		return
	if telescopio:
		aviso.text = "E   Dejar el telescopio"
		aviso.visible = true
		return
	var ojo := camara.global_position
	var frente := -camara.global_basis.z
	var mejor := 0.55
	for i in cosas.size():
		var v: Vector3 = cosas[i][0] - ojo
		if Vector2(v.x, v.z).length() < cosas[i][1] and frente.dot(v.normalized()) > mejor:
			if i == 0 and quiere_abierta:
				continue
			mejor = frente.dot(v.normalized())
			cerca = i
	var c := eclipse.cabeza.global_position - ojo
	if c.length() < 2.6 and frente.dot(c.normalized()) > 0.72:
		cerca = -2
	aviso.visible = cerca != -1
	if cerca == -2:
		aviso.text = "E   Despertar a Eclipse" if eclipse.postura == "dormir" else "E   Hablar con Eclipse"
	elif cerca >= 0:
		aviso.text = "E   " + str(cosas[cerca][2])

func _toca_puerta() -> void:
	golpe.play()
	await get_tree().create_timer(0.8).timeout
	var adentro := eclipse.position.z < 0.0
	if not adentro:
		_dice_suelto("Eclipse: ¡Estoy acá, en el jardín! Pasa igual, está abierto.")
	elif eclipse.postura == "dormir":
		_dice_suelto("Eclipse: Mmm… ya voy… pasa, está abierto.")
	else:
		_dice_suelto(["Eclipse: ¡Pasa, está abierto!", "Eclipse: ¡Adelante! Justo pensaba en tener visita."].pick_random())
	quiere_abierta = true

func _mira_telescopio() -> void:
	telescopio = not telescopio
	lente.visible = telescopio
	arcos.visible = not telescopio
	if telescopio:
		visita.position = Vector3(5.9, 0.1, 9.75)
		var v := Vector3(58, 62, -150) - (visita.position + Vector3(0, 12.5, 0))
		giro = Vector2(atan2(-v.x, -v.z), atan2(v.y, Vector2(v.x, v.z).length()))
		visita.get_child(0).disabled = true
	else:
		visita.get_child(0).disabled = false

# ---------------------------------------------------------------- la conversación
func _empieza() -> void:
	hablando = true
	eclipse.hablando = true
	charla = []
	var dormia := eclipse.postura == "dormir"
	if dormia:
		eclipse.despertar()
		eclipse.postura = "quieto"
	panel.visible = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	escribe.text = ""
	escribe.editable = true
	escribe.grab_focus()
	var n: String = recuerdos.nombre
	if n == "":
		escribe.placeholder_text = "Escribe tu nombre o un apodo"
		_habla("¡Hola! No esperaba visitas. Soy Eclipse, y esta es mi casa. ¿Cómo te llamas?")
		return
	escribe.placeholder_text = "Escríbele algo a Eclipse"
	var notas: Array = recuerdos.notas
	if dormia:
		_habla("Mmm… hola, %s. Me quedé dormido. ¿Qué pasó?" % n)
	elif not notas.is_empty() and randf() < 0.75:
		_habla("¡Volviste, %s! Anoté algo de la otra vez: «%s». ¿Cómo va eso?" % [n, notas[-1]])
	else:
		_habla(["¡Hola, %s! Llegaste justo: %s.", "¡%s! Qué gusto verte. Me pillas en lo mío: %s."].pick_random() % [n, _yo(eclipse.haciendo)])

## «riegas las plantas» → «riego las plantas»: Eclipse hablando de sí mismo
static func _yo(q: String) -> String:
	var yo := {"duermes": "dormía", "riegas": "riego", "tomas": "tomo", "arreglas": "arreglo", "revisas": "reviso", "preparas": "preparo", "lees": "leo", "paseas": "paseo", "terminas": "termino", "cocinas": "cocino", "miras": "miro", "descansas": "descanso"}
	var p := q.split(" ", true, 1)
	return (str(yo.get(p[0], p[0])) + " " + (p[1] if p.size() > 1 else "")).strip_edges().replace(" tu ", " mi ")

func _manda(texto: String) -> void:
	texto = texto.strip_edges()
	if texto == "" or esperando:
		return
	escribe.text = ""
	if recuerdos.nombre == "":
		recuerdos.nombre = _saca_nombre(texto)
		_guarda_recuerdos()
		escribe.placeholder_text = "Escríbele algo a Eclipse"
		_habla("Mucho gusto, %s. Siéntete en tu casa: puedes mirar todo, hasta mi cuaderno. ¿Qué te trae por la Luna?" % recuerdos.nombre)
		return
	charla.append({"role": "user", "content": texto})
	if not hay_ia:
		_habla(_sin_ia(texto))
		return
	esperando = true
	dice.text = "…"
	dice.visible_characters = -1
	_en_hilo("hablar", {"mensajes": charla, "haciendo": eclipse.haciendo, "nombre": recuerdos.nombre, "notas": recuerdos.notas}, func(r: Dictionary) -> void:
		esperando = false
		if not hablando:
			return
		if str(r.get("texto", "")) != "":
			charla.append({"role": "assistant", "content": r.texto})
			_habla(r.texto)
		else:
			charla.pop_back()
			_habla("Perdón, se me fue la idea. ¿Me lo dices de nuevo?"))

static func _saca_nombre(t: String) -> String:
	for p in ["me llamo ", "mi nombre es ", "soy ", "dime ", "me dicen "]:
		var i := t.to_lower().find(p)
		if i >= 0:
			t = t.substr(i + p.length())
			break
	t = t.split(",")[0].split(".")[0].strip_edges()
	t = " ".join(t.split(" ", false).slice(0, 2)).left(24)
	return t.capitalize() if t == t.to_lower() else t

func _sin_ia(t: String) -> String:
	var q := t.to_lower()
	for k in SIN_IA:
		for p in k.split("|"):
			if p in q:
				return SIN_IA[k].replace("{haciendo}", _yo(eclipse.haciendo))
	return "Me encantaría contestarte bien, pero todavía no tengo la IA encendida. Se activa en la app Eclipse, en «Modelo». Mientras, dime: ¿ya probaste el telescopio?"

func _habla(t: String) -> void:
	dice.text = t
	dice.visible_characters = 0
	letras = 0.0

func _escribe_de_a_poco(d: float) -> void:
	if not panel.visible or dice.visible_characters < 0:
		return
	if dice.visible_characters >= dice.get_total_character_count():
		return
	letras += d * 42.0
	var n := int(letras)
	if n > dice.visible_characters:
		if n / 3 != dice.visible_characters / 3:
			blip.pitch_scale = randf_range(0.92, 1.12)
			blip.play()
		dice.visible_characters = n
		eclipse.voz = 1.0

func _termina() -> void:
	hablando = false
	eclipse.hablando = false
	panel.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var suyas := charla.filter(func(x: Dictionary) -> bool: return x.role == "user")
	if hay_ia and suyas.size() >= 2:      # una sola frase para la próxima visita
		_en_hilo("recordar", {"mensajes": charla}, func(r: Dictionary) -> void:
			if str(r.get("nota", "")) != "":
				recuerdos.notas.append(r.nota)
				recuerdos.notas = recuerdos.notas.slice(-12)
				_guarda_recuerdos())

## Llama al puente sin frenar el juego. Lo que se escribe va en un archivo: OS.execute lo pasaría por la terminal.
func _en_hilo(que: String, datos: Dictionary, listo: Callable) -> void:
	var texto := JSON.stringify(datos)
	if puente == "":
		puente = OS.get_user_data_dir() + "/hablar.py"
		var f := FileAccess.open(puente, FileAccess.WRITE)
		f.store_string(FileAccess.get_file_as_string("res://hablar.py"))
		f.close()
	while hilo and hilo.is_alive():
		await get_tree().process_frame
	if hilo and hilo.is_started():
		hilo.wait_to_finish()
	var partes := PackedStringArray([puente, que])
	if not datos.is_empty():
		partes.append(OS.get_user_data_dir() + "/pregunta.json")
		var p := FileAccess.open("user://pregunta.json", FileAccess.WRITE)
		p.store_string(texto)
		p.close()
	hilo = Thread.new()
	hilo.start(func() -> void:
		var sale := []
		OS.execute("python3", partes, sale)
		var r = JSON.parse_string(str(sale[0]).strip_edges().split("\n")[-1]) if not sale.is_empty() else null
		listo.call_deferred(r if r is Dictionary else {}))

# ---------------------------------------------------------------- recuerdos
func _lee_recuerdos() -> void:
	var r = JSON.parse_string(FileAccess.get_file_as_string("user://recuerdos.json")) if FileAccess.file_exists("user://recuerdos.json") else null
	if r is Dictionary:
		recuerdos.merge(r, true)
	if foto == "":
		recuerdos.visitas = int(recuerdos.visitas) + 1
		_guarda_recuerdos()

func _guarda_recuerdos() -> void:
	var f := FileAccess.open("user://recuerdos.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(recuerdos, " "))

func _borra_recuerdos() -> void:
	recuerdos = {"nombre": "", "visitas": 1, "notas": []}
	_guarda_recuerdos()
	_abre_cuaderno()

func _abre_cuaderno() -> void:
	var l: RichTextLabel = cuaderno.find_child("texto", true, false)
	var n: Array = recuerdos.notas
	l.text = "Visitas: %d\nMi visita se llama: %s\n\n%s" % [recuerdos.visitas, recuerdos.nombre if recuerdos.nombre != "" else "todavía no sé", "Lo que anoté:\n– " + "\n– ".join(n) if not n.is_empty() else "Todavía no anoto nada de nuestras charlas."]
	_abre(cuaderno)

func _abre(p: Control) -> void:
	p.visible = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _cierra(p: Control) -> void:
	p.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

# ---------------------------------------------------------------- pantalla y sonido
func _vidrio(margen := 22) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.055, 0.065, 0.125, 0.93)
	s.set_corner_radius_all(20)
	s.set_border_width_all(1)
	s.border_color = Color(1, 1, 1, 0.16)
	s.set_content_margin_all(margen)
	s.anti_aliasing_size = 1.2
	return s

func _boton(t: String, f: Callable) -> Button:
	var b := Button.new()
	b.text = t
	for e in [["normal", 0.10], ["hover", 0.20], ["pressed", 0.28], ["focus", 0.0]]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color(1, 1, 1, e[1])
		s.set_corner_radius_all(12)
		s.content_margin_left = 20
		s.content_margin_right = 20
		s.content_margin_top = 10
		s.content_margin_bottom = 10
		b.add_theme_stylebox_override(e[0], s)
	b.pressed.connect(f)
	return b

func _pantalla() -> void:
	pantalla = CanvasLayer.new()
	add_child(pantalla)
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tema := Theme.new()
	var letra := SystemFont.new()
	letra.font_names = PackedStringArray(["Inter", "Noto Sans", "sans-serif"])
	tema.default_font = letra
	tema.default_font_size = 22
	raiz.theme = tema
	pantalla.add_child(raiz)
	lente = ColorRect.new()
	var lm := ShaderMaterial.new()
	lm.shader = load("res://lente.gdshader")
	lente.material = lm
	lente.set_anchors_preset(Control.PRESET_FULL_RECT)
	lente.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lente.visible = false
	raiz.add_child(lente)
	aviso = Label.new()
	aviso.add_theme_stylebox_override("normal", _vidrio(14))
	raiz.add_child(aviso)
	aviso.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 90)
	aviso.grow_horizontal = Control.GROW_DIRECTION_BOTH
	subtitulo = Label.new()
	subtitulo.add_theme_font_size_override("font_size", 25)
	subtitulo.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	subtitulo.add_theme_constant_override("shadow_offset_y", 2)
	subtitulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitulo.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	raiz.add_child(subtitulo)
	subtitulo.anchor_left = 0.2
	subtitulo.anchor_right = 0.8
	subtitulo.anchor_top = 0.74
	subtitulo.anchor_bottom = 0.80
	# charla
	panel = PanelContainer.new()
	panel.add_theme_stylebox_override("panel", _vidrio())
	raiz.add_child(panel)
	panel.anchor_left = 0.18
	panel.anchor_right = 0.82
	panel.anchor_top = 0.66
	panel.anchor_bottom = 0.95
	var c := VBoxContainer.new()
	c.add_theme_constant_override("separation", 10)
	panel.add_child(c)
	var arriba := HBoxContainer.new()
	c.add_child(arriba)
	quien = Label.new()
	quien.text = "Eclipse"
	quien.add_theme_color_override("font_color", Color("ffb86b"))
	quien.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	arriba.add_child(quien)
	var salir := Label.new()
	salir.text = "Esc para despedirte"
	salir.add_theme_font_size_override("font_size", 16)
	salir.modulate.a = 0.6
	arriba.add_child(salir)
	dice = RichTextLabel.new()
	dice.size_flags_vertical = Control.SIZE_EXPAND_FILL
	dice.add_theme_font_size_override("normal_font_size", 23)
	c.add_child(dice)
	escribe = LineEdit.new()
	escribe.max_length = 600
	escribe.keep_editing_on_text_submit = true
	for e in ["normal", "focus"]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color(1, 1, 1, 0.09)
		s.set_corner_radius_all(12)
		s.set_content_margin_all(12)
		s.set_border_width_all(1)
		s.border_color = Color(1, 0.72, 0.42, 0.65 if e == "focus" else 0.15)
		escribe.add_theme_stylebox_override(e, s)
	escribe.text_submitted.connect(_manda)
	escribe.gui_input.connect(func(e: InputEvent) -> void:
		if e.is_action_pressed("ui_cancel") and hablando:
			get_viewport().set_input_as_handled()
			_termina())
	c.add_child(escribe)
	# cuaderno y menú
	cuaderno = _hoja(raiz, "El cuaderno de Eclipse", [["Borrar todo lo que recuerda", _borra_recuerdos], ["Cerrar", func() -> void: _cierra(cuaderno)]])
	menu = _hoja(raiz, "La casa de Eclipse", [["Seguir", func() -> void: _cierra(menu)], ["Pantalla completa", _agranda], ["Volver a la Tierra", func() -> void: get_tree().quit()]])
	menu.find_child("texto", true, false).text = "Caminar: W A S D   ·   Mirar: mouse   ·   Saltar: espacio   ·   Usar y hablar: E\n\nEclipse vive con la hora de tu PC. La IA solo se usa cuando le hablas, y lo que recuerda queda en este PC: míralo o bórralo en su cuaderno, sobre el escritorio del taller."
	# título
	titulo = Control.new()
	titulo.set_anchors_preset(Control.PRESET_FULL_RECT)
	titulo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.add_child(titulo)
	for x in [["La casa de Eclipse", 58, 0.02], ["Camina con W A S D y toca su puerta", 22, 0.11]]:
		var l := Label.new()
		l.text = x[0]
		l.add_theme_font_size_override("font_size", x[1])
		l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.6))
		l.add_theme_constant_override("shadow_offset_y", 3)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		titulo.add_child(l)
		l.anchor_right = 1.0
		l.anchor_top = x[2]
	for p in [panel, cuaderno, menu, titulo, aviso]:
		p.visible = false

func _agranda() -> void:
	var w := get_window()
	w.mode = Window.MODE_WINDOWED if w.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN

func _hoja(raiz: Control, nombre: String, botones: Array) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _vidrio(30))
	raiz.add_child(p)
	p.anchor_left = 0.28
	p.anchor_right = 0.72
	p.anchor_top = 0.24
	p.anchor_bottom = 0.74
	var c := VBoxContainer.new()
	c.add_theme_constant_override("separation", 16)
	p.add_child(c)
	var t := Label.new()
	t.text = nombre
	t.add_theme_font_size_override("font_size", 32)
	t.add_theme_color_override("font_color", Color("ffb86b"))
	c.add_child(t)
	var l := RichTextLabel.new()
	l.name = "texto"
	l.size_flags_vertical = Control.SIZE_EXPAND_FILL
	l.add_theme_font_size_override("normal_font_size", 20)
	c.add_child(l)
	var f := HBoxContainer.new()
	f.add_theme_constant_override("separation", 12)
	c.add_child(f)
	for b in botones:
		f.add_child(_boton(b[0], b[1]))
	return p

func _presenta() -> void:
	titulo.visible = true
	titulo.modulate.a = 0.0
	var t := create_tween()
	t.tween_property(titulo, "modulate:a", 1.0, 1.2)
	t.tween_interval(3.2)
	t.tween_property(titulo, "modulate:a", 0.0, 1.4)
	t.tween_callback(func() -> void: titulo.visible = false)

var _tween_sub: Tween
func _dice_suelto(t: String) -> void:
	subtitulo.text = t
	subtitulo.modulate.a = 1.0
	if _tween_sub:
		_tween_sub.kill()
	_tween_sub = create_tween()
	_tween_sub.tween_interval(3.0 + t.length() * 0.045)
	_tween_sub.tween_property(subtitulo, "modulate:a", 0.0, 0.7)

func _onda(largo: float, f: Callable) -> AudioStreamWAV:
	var n := int(largo * 22050.0)
	var b := PackedByteArray()
	b.resize(n * 2)
	for i in n:
		b.encode_s16(i * 2, int(clampf(f.call(i / 22050.0), -1.0, 1.0) * 32000.0))
	var s := AudioStreamWAV.new()
	s.format = AudioStreamWAV.FORMAT_16_BITS
	s.mix_rate = 22050
	s.data = b
	return s

func _sonidos() -> void:
	blip = AudioStreamPlayer.new()
	blip.stream = _onda(0.07, func(x: float) -> float: return sin(TAU * 420.0 * x) * exp(-x * 55.0) * minf(1.0, x * 400.0) * 0.5)
	blip.volume_db = -17.0
	add_child(blip)
	golpe = AudioStreamPlayer.new()
	golpe.stream = _onda(0.75, func(x: float) -> float:
		var s := 0.0
		for g in [0.0, 0.2, 0.4]:
			if x > g:
				s += (sin(TAU * 150.0 * (x - g)) + 0.4 * sin(TAU * 310.0 * (x - g))) * exp(-(x - g) * 38.0)
		return s * 0.6)
	golpe.volume_db = -6.0
	add_child(golpe)
