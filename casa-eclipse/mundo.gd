class_name Mundo
extends Node3D
## La Luna, las dos cúpulas con su túnel, la casa de Eclipse y su jardín. Se arma una vez y no se mueve.

var sol: DirectionalLight3D
var entorno: Environment
var de_noche: Array = []       ## lo que se prende al oscurecer
var velador: OmniLight3D
var lampara: OmniLight3D
var lampara_pie: OmniLight3D
var lampara_taller: OmniLight3D
var guirnaldas := true         ## la persona puede apagar las luces del jardín
var arcos := Node3D.new()
var bulto: MeshInstance3D      ## la cobija cuando hay alguien debajo
var puerta: Node3D

func arma() -> void:
	_cielo()
	_suelo()
	_casa()
	_adentro()
	_jardin()
	_lejos()
	Piezas.juntar(self, [puerta, bulto, arcos])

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
	return h * plano(x, z)

## 0 donde va el suelo parejo (las cúpulas y los túneles) y 1 en la Luna libre
static func plano(x: float, z: float) -> float:
	var a := smoothstep(2.4, 8.0, Vector2(x - clampf(x, Plaza.CENTRO.x, MiCasa.CENTRO.x), z).length())
	for c in [[Vector3.ZERO, 15.5, 24.0], [MiCasa.CENTRO, MiCasa.RADIO + 0.6, MiCasa.RADIO + 8.0], [Plaza.CENTRO, Plaza.RADIO + 0.6, Plaza.RADIO + 8.0]]:
		a = minf(a, smoothstep(c[1], c[2], Vector2(x - c[0].x, z - c[0].z).length()))
	return a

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
		if plano(x, z) < 0.25:
			continue
		Piezas.bola(self, g, roca, Vector3(x, _altura(x, z, r, crateres) + g * 0.15, z), Vector3(1, az.randf_range(0.5, 0.8), az.randf_range(0.7, 1.2)), 8)
	add_child(arcos)
	Piezas.cupula(self, Vector3.ZERO, 15.0, [-90.0, 90.0], arcos)
	Piezas.cupula(self, MiCasa.CENTRO, MiCasa.RADIO, [-90.0], arcos)
	Piezas.cupula(self, Plaza.CENTRO, Plaza.RADIO, [90.0], arcos)
	_tunel(14.55, MiCasa.CENTRO.x - MiCasa.RADIO + 0.35)
	_tunel(Plaza.CENTRO.x + Plaza.RADIO - 0.35, -14.55)

func _tunel(a: float, b: float) -> void:
	var largo := b - a
	var medio := (a + b) / 2.0
	var metal := Piezas.mat(Color("c9d2e4"), 0.0, 0.4, 0.5)
	Piezas.caja(self, Vector3(largo + 1.2, 0.03, 2.2), Piezas.mat(Color("7d8296")), Vector3(medio, 0.0, 0))
	for i in 7:
		Piezas.caja(self, Vector3(0.62, 0.03, 1.25), Piezas.mat(Color("a9713f")), Vector3(a + (i + 0.5) * largo / 7.0, 0.015, 0))
	for z in [-1.22, 1.22]:
		Piezas.caja(self, Vector3(largo, 0.30, 0.20), metal, Vector3(medio, 0.15, z), Vector3.ZERO, true)
		Piezas.caja(self, Vector3(largo - 0.4, 0.03, 0.03), Piezas.mat(Color("ffd79c"), 1.8), Vector3(medio, 0.30, z * 0.92))
	var vidrio := ShaderMaterial.new()
	vidrio.shader = load("res://cupula.gdshader")
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in 20:
		var n0 := Vector3(0, sin(PI * j / 20.0), cos(PI * j / 20.0))
		var n1 := Vector3(0, sin(PI * (j + 1) / 20.0), cos(PI * (j + 1) / 20.0))
		for v in [[a, n0], [b, n0], [b, n1], [a, n0], [b, n1], [a, n1]]:
			s.set_normal(v[1])
			s.add_vertex(Vector3(v[0], v[1].y * 2.35 + 0.25, v[1].z * 1.25))
	Piezas.pon(self, s.commit(), vidrio).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for i in 5:      # costillas
		for j in 14:
			var p0 := Vector3(a + largo * i / 4.0, sin(PI * j / 14.0) * 2.36 + 0.25, cos(PI * j / 14.0) * 1.26)
			var p1 := Vector3(p0.x, sin(PI * (j + 1) / 14.0) * 2.36 + 0.25, cos(PI * (j + 1) / 14.0) * 1.26)
			var c := Piezas.caja(self, Vector3(0.09 if i % 4 else 0.20, 0.07, p0.distance_to(p1) + 0.03), metal, (p0 + p1) / 2.0)
			c.rotation.x = atan2(p1.y - p0.y, p0.z - p1.z)
	de_noche.append(Piezas.luz(self, Color("ffd0a0"), 0.9, 5.0, Vector3(medio, 1.9, 0)))

func _casa() -> void:
	var casa := Node3D.new()
	casa.position = Vector3(0, 0, -4)
	add_child(casa)
	var pared := Piezas.mat(Color("d9cdbb"))
	var marco := Piezas.mat(Color("c97b46"))
	puerta = Piezas.casita(casa, 4.0, pared, marco, Piezas.mat(Color("5d4b8c"), 0.0, 0.7), Piezas.mat(Color("2f7f86")))
	Piezas.tubo(casa, 0.24, 0.28, 0.72, pared, Vector3(-2.2, 4.34, -1.0), Vector3.ZERO)
	Piezas.tubo(casa, 0.33, 0.33, 0.10, marco, Vector3(-2.2, 4.72, -1.0))
	Piezas.bola(casa, 0.16, Piezas.mat(Color("ffb35c"), 2.0), Vector3(0, 4.72, 0))
	Piezas.aro(casa, 0.20, 0.25, Piezas.mat(Color("ffd9a0"), 1.2), Vector3(0, 4.72, 0), Vector3(75, 0, 20))
	for x in [-1.05, 1.05]:
		de_noche.append(Piezas.bola(self, 0.10, Piezas.mat(Color("ffce8a"), 2.6), Vector3(x, 1.88, 0.42)))
	de_noche.append(Piezas.luz(self, Color("ffbe7a"), 1.5, 6.0, Vector3(0, 2.3, 1.2)))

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
	Piezas.tubo(c, 0.05, 0.05, 0.10, Piezas.mat(Color("d8644c")), Vector3(0.95, 0.87, -3.22))
	for i in 3:
		Piezas.caja(c, Vector3(0.012, 0.18, 0.012), Piezas.mat([Color("f0b13c"), Color("4fb3a5"), Color("5b78d8")][i]), Vector3(0.93 + i * 0.02, 0.97, -3.22), Vector3(8 * (i - 1), 0, 8 * (i - 1)))
	Piezas.caja(c, Vector3(0.26, 0.03, 0.34), Piezas.mat(Color("a8475a")), Vector3(-0.32, 0.835, -3.05), Vector3(0, 18, 0))   # el cuaderno
	Piezas.caja(c, Vector3(0.24, 0.032, 0.32), crema, Vector3(-0.315, 0.837, -3.05), Vector3(0, 18, 0))
	Piezas.tubo(c, 0.02, 0.07, 0.34, oscura, Vector3(0.72, 0.99, -3.36))
	Piezas.tubo(c, 0.05, 0.13, 0.13, Piezas.mat(Color("4fb3a5")), Vector3(0.70, 1.19, -3.32), Vector3(14, 0, 0))
	lampara_taller = Piezas.luz(c, Color("ffdca8"), 0.8, 2.6, Vector3(0.62, 1.35, -2.9))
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
	lampara_pie = Piezas.luz(c, Color("ffc98a"), 1.0, 4.2, Vector3(2.5, 1.6, 1.5))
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
	lampara = Piezas.luz(c, Color("ffd6a0"), 1.7, 7.5, Vector3(0, 2.35, 0.1))
	lampara.shadow_enabled = false
	for p in [Vector3(-1.35, 0, -2.95), Vector3(1.75, 0, -2.75)]:
		Piezas.maceta(c, p, 0.8)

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
	var ruta := [Vector3(1.0, 0.03, 2.6), Vector3(4.6, 0.03, 1.3), Vector3(9.0, 0.03, 0.4), Vector3(14.2, 0.03, 0.0)]
	for tramo in 6:      # a la derecha va hacia tu casa y a la izquierda, a la plaza
		var lado := Vector3(1, 1, 1) if tramo < 3 else Vector3(-1, 1, 1)
		var cuantas := int(ruta[tramo % 3].distance_to(ruta[tramo % 3 + 1]) / 1.02)
		for i in cuantas:
			Piezas.tubo(self, 0.40, 0.43, 0.07, piedra, lado * ruta[tramo % 3].lerp(ruta[tramo % 3 + 1], (i + 0.5) / cuantas) + Vector3(0, 0, sin(i * 2.3 + tramo) * 0.10), Vector3(0, i * 41, 0), false, 9)
	for l in [[Vector3(2.4, 0, 3.0), "Tu casa", 1.0], [Vector3(-2.4, 0, 3.0), "Plaza y súper", -1.0]]:
		Piezas.tubo(self, 0.035, 0.045, 1.2, Piezas.mat(Color("80573a")), l[0] + Vector3(0, 0.6, 0))
		Piezas.caja(self, Vector3(0.86, 0.26, 0.05), Piezas.mat(Color("b07a45")), l[0] + Vector3(0.12 * l[2], 1.14, 0.03))
		var q := Label3D.new()
		q.text = l[1] + " →" if l[2] > 0 else "← " + l[1]
		q.font_size = 60
		q.pixel_size = 0.0017
		q.outline_size = 0
		q.modulate = Color("fff3dc")
		q.position = l[0] + Vector3(0.12 * l[2], 1.14, 0.06)
		add_child(q)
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

func luz_del_dia(hora: float) -> void:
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
			n.visible = dia < 0.45 and guirnaldas
