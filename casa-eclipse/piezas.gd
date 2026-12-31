class_name Piezas
## Todo lo que se ve se arma con código: no hay modelos ni texturas de nadie.

static var _mats := {}

static func mat(color: Color, brillo := 0.0, rugoso := 0.85, metal := 0.0) -> StandardMaterial3D:
	var k := "%s %s %s %s" % [color, brillo, rugoso, metal]
	if not _mats.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_color = color
		m.roughness = rugoso
		m.metallic = metal
		if color.a < 1.0:
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		if brillo > 0.0:
			m.emission_enabled = true
			m.emission = color
			m.emission_energy_multiplier = brillo
		_mats[k] = m
	return _mats[k]

static func pon(padre: Node, malla: Mesh, m: Material, donde := Vector3.ZERO, giro := Vector3.ZERO, choca := false) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = malla
	n.material_override = m
	n.position = donde
	n.rotation_degrees = giro
	padre.add_child(n)
	if choca:
		n.create_trimesh_collision()
	return n

static func caja(padre: Node, tam: Vector3, m: Material, donde := Vector3.ZERO, giro := Vector3.ZERO, choca := false) -> MeshInstance3D:
	var b := BoxMesh.new()
	b.size = tam
	return pon(padre, b, m, donde, giro, choca)

static func bola(padre: Node, r: float, m: Material, donde := Vector3.ZERO, escala := Vector3.ONE, lados := 24) -> MeshInstance3D:
	var b := SphereMesh.new()
	b.radius = r
	b.height = r * 2.0
	b.radial_segments = lados
	b.rings = lados / 2
	var n := pon(padre, b, m, donde)
	n.scale = escala
	return n

static func tubo(padre: Node, r_arriba: float, r_abajo: float, alto: float, m: Material, donde := Vector3.ZERO, giro := Vector3.ZERO, choca := false, lados := 24) -> MeshInstance3D:
	var c := CylinderMesh.new()
	c.top_radius = r_arriba
	c.bottom_radius = r_abajo
	c.height = alto
	c.radial_segments = lados
	c.rings = 1
	return pon(padre, c, m, donde, giro, choca)

static func capsula(padre: Node, r: float, alto: float, m: Material, donde := Vector3.ZERO, giro := Vector3.ZERO) -> MeshInstance3D:
	var c := CapsuleMesh.new()
	c.radius = r
	c.height = alto
	c.radial_segments = 20
	c.rings = 6
	return pon(padre, c, m, donde, giro)

static func aro(padre: Node, r_dentro: float, r_fuera: float, m: Material, donde := Vector3.ZERO, giro := Vector3.ZERO) -> MeshInstance3D:
	var t := TorusMesh.new()
	t.inner_radius = r_dentro
	t.outer_radius = r_fuera
	t.rings = 48
	t.ring_segments = 12
	return pon(padre, t, m, donde, giro)

static func luz(padre: Node, color: Color, fuerza: float, alcance: float, donde: Vector3) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = color
	l.light_energy = fuerza
	l.omni_range = alcance
	l.omni_attenuation = 1.3
	l.position = donde
	padre.add_child(l)
	return l

## un pedazo de pared curva entre dos ángulos (grados; 0 mira a +Z)
static func muro(padre: Node, r: float, grosor: float, a0: float, a1: float, y0: float, y1: float, m: Material, choca := true) -> MeshInstance3D:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pasos: int = max(1, int(ceil(absf(a1 - a0) / 5.0)))
	var p := func(radio: float, ang: float, y: float) -> Vector3:
		var t := deg_to_rad(ang)
		return Vector3(sin(t) * radio, y, cos(t) * radio)
	var cara := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3, na: Vector3, nb: Vector3) -> void:
		for v in [[a, na], [b, nb], [c, nb], [a, na], [c, nb], [d, na]]:
			s.set_normal(v[1])
			s.add_vertex(v[0])
	var e := r + grosor
	for i in pasos:
		var t0 := lerpf(a0, a1, float(i) / pasos)
		var t1 := lerpf(a0, a1, float(i + 1) / pasos)
		var n0: Vector3 = p.call(1.0, t0, 0.0)
		var n1: Vector3 = p.call(1.0, t1, 0.0)
		cara.call(p.call(e, t0, y1), p.call(e, t1, y1), p.call(e, t1, y0), p.call(e, t0, y0), n0, n1)
		cara.call(p.call(r, t1, y1), p.call(r, t0, y1), p.call(r, t0, y0), p.call(r, t1, y0), -n1, -n0)
		cara.call(p.call(r, t0, y1), p.call(r, t1, y1), p.call(e, t1, y1), p.call(e, t0, y1), Vector3.UP, Vector3.UP)
		cara.call(p.call(e, t0, y0), p.call(e, t1, y0), p.call(r, t1, y0), p.call(r, t0, y0), Vector3.DOWN, Vector3.DOWN)
	for k in [[a0, 1.0], [a1, -1.0]]:
		var n: Vector3 = p.call(1.0, k[0] - 90.0 * k[1], 0.0)
		var q: Array = [p.call(r, k[0], y1), p.call(e, k[0], y1), p.call(e, k[0], y0), p.call(r, k[0], y0)]
		if k[1] < 0.0:
			q.reverse()
		cara.call(q[0], q[1], q[2], q[3], n, n)
	return pon(padre, s.commit(), m, Vector3.ZERO, Vector3.ZERO, choca)

## Media esfera aplastada y sin tapa. Con `adentro`, la luz le llega por debajo.
static func domo(padre: Node, r: float, alto: float, m: Material, donde := Vector3.ZERO, adentro := false) -> MeshInstance3D:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 13:
		for j in 65:
			var a := PI / 2.0 * i / 12.0
			var b := TAU * j / 64.0
			var p := Vector3(sin(b) * cos(a), sin(a), cos(b) * cos(a))
			s.set_normal(Vector3(p.x / r, p.y / alto, p.z / r).normalized() * (-1.0 if adentro else 1.0))
			s.add_vertex(Vector3(p.x * r, p.y * alto, p.z * r))
	for i in 12:
		for j in 64:
			var k := i * 65 + j
			for q in ([k, k + 1, k + 65, k + 1, k + 66, k + 65] if adentro else [k, k + 65, k + 1, k + 1, k + 65, k + 66]):
				s.add_index(q)
	return pon(padre, s.commit(), m, donde)

## Une lo que no se mueve en una sola malla por material: la tarjeta de video hace cientos de dibujos menos.
static func juntar(raiz: Node, menos: Array) -> void:
	var grupos := {}
	var cola: Array = raiz.get_children()
	while not cola.is_empty():
		var n: Node = cola.pop_back()
		if n in menos:
			continue
		cola.append_array(n.get_children())
		if not n is MeshInstance3D or n.mesh == null:
			continue
		var m: Material = n.material_override if n.material_override else n.mesh.surface_get_material(0)
		if not m is StandardMaterial3D or m.vertex_color_use_as_albedo or m.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
			continue
		var cual := [m, n.cast_shadow]
		if not grupos.has(cual):
			grupos[cual] = []
		grupos[cual].append(n)
	for cual in grupos:
		var puntos := PackedVector3Array()
		var normales := PackedVector3Array()
		var orden := PackedInt32Array()
		for n: MeshInstance3D in grupos[cual]:
			var a: Array = n.mesh.surface_get_arrays(0)
			var x := n.global_transform
			var base := puntos.size()
			puntos.append_array(x * (a[Mesh.ARRAY_VERTEX] as PackedVector3Array))
			normales.append_array(Transform3D(x.basis.inverse().transposed(), Vector3.ZERO) * (a[Mesh.ARRAY_NORMAL] as PackedVector3Array))
			if a[Mesh.ARRAY_INDEX] == null:
				orden.append_array(PackedInt32Array(range(base, puntos.size())))
			else:
				for i in a[Mesh.ARRAY_INDEX]:
					orden.append(base + i)
			n.mesh = null      # el nodo se queda: de él cuelgan los choques
		var todo := []
		todo.resize(Mesh.ARRAY_MAX)
		todo[Mesh.ARRAY_VERTEX] = puntos
		todo[Mesh.ARRAY_NORMAL] = normales
		todo[Mesh.ARRAY_INDEX] = orden
		var malla := ArrayMesh.new()
		malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, todo)
		pon(raiz, malla, cual[0]).cast_shadow = cual[1]

static func maceta(p: Node, donde: Vector3, g: float, color: Material = null) -> void:
	var m := Node3D.new()
	m.position = donde
	m.scale = Vector3.ONE * g
	p.add_child(m)
	tubo(m, 0.20, 0.14, 0.30, color if color else mat(Color("cf7a52")), Vector3(0, 0.15, 0))
	tubo(m, 0.175, 0.175, 0.02, mat(Color("4a3527")), Vector3(0, 0.295, 0))
	for i in 9:
		var a := i * 2.4
		var alto := 0.42 + 0.05 * (i % 4)
		var h := bola(m, 0.20, mat(Color("4f9d5b") if i % 2 else Color("6fbb62")), Vector3(cos(a) * 0.12, 0.30 + alto * 0.55, sin(a) * 0.12), Vector3(0.28, 1.25, 0.10), 12)
		h.rotation = Vector3(sin(a) * 0.55, -a + PI / 2.0, 0.25)

static func gotas(padre: Node, cuantas: int, dura: float, donde: Vector3, color := Color(0.6, 0.85, 1.0), r := 0.011) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = cuantas
	p.lifetime = dura
	p.position = donde
	p.direction = Vector3(0, 0, 1)
	p.spread = 12.0
	p.initial_velocity_min = 0.5
	p.initial_velocity_max = 0.8
	p.gravity = Vector3(0, -2.4, 0)
	var g := SphereMesh.new()
	g.radius = r
	g.height = r * 2.0
	g.radial_segments = 6
	g.rings = 3
	g.material = mat(color, 0.6)
	p.mesh = g
	padre.add_child(p)
	return p

static func estrella(padre: Node, r: float, r2: float, alto: float, m: Material, donde := Vector3.ZERO) -> MeshInstance3D:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p := func(i: int) -> Vector3:
		var q := r if i % 2 == 0 else r2
		return Vector3(sin(i * PI / 5.0) * q, alto / 2.0, cos(i * PI / 5.0) * q)
	for i in 10:
		var a: Vector3 = p.call(i)
		var b: Vector3 = p.call(i + 1)
		var baja := Vector3(0, -alto, 0)
		for v in [Vector3(0, alto / 2.0, 0), b, a]:
			s.set_normal(Vector3.UP)
			s.add_vertex(v)
		var n := (a + b).normalized()
		for v in [a, b, b + baja, a, b + baja, a + baja]:
			s.set_normal(n)
			s.add_vertex(v)
	return pon(padre, s.commit(), m, donde)

## Una casa redonda: piso, paredes con puerta y tres ventanas, y techo. La puerta mira a +Z y se devuelve, para abrirla girándola.
static func casita(casa: Node3D, r: float, pared: Material, marco: Material, techo: Material, hoja_m: Material) -> Node3D:
	tubo(casa, r + 0.35, r + 0.5, 0.12, mat(Color("a9713f")), Vector3(0, 0.06, 0), Vector3.ZERO, true, 64)
	var a := rad_to_deg(asin(0.695 / r))
	for tramo in [[a, 42.0], [74.0, 164.0], [196.0, 286.0], [318.0, 360.0 - a]]:
		muro(casa, r, 0.22, tramo[0], tramo[1], 0.12, 2.75, pared)
	muro(casa, r, 0.22, -a, a, 2.25, 2.75, pared)
	for h in [[42.0, 74.0, 0.95, 2.05], [-74.0, -42.0, 0.95, 2.05], [164.0, 196.0, 1.15, 2.1]]:
		muro(casa, r, 0.22, h[0], h[1], 0.12, h[2], pared)
		muro(casa, r, 0.22, h[0], h[1], h[3], 2.75, pared)
		muro(casa, r - 0.05, 0.36, h[0], h[1], h[2] - 0.07, h[2], marco, false)
		muro(casa, r - 0.03, 0.30, h[0], h[1], h[3], h[3] + 0.07, marco, false)
		for e in [h[0], h[1], (h[0] + h[1]) / 2.0]:
			muro(casa, r - 0.03, 0.30, e - 0.6, e + 0.6, h[2], h[3], marco, false)
		muro(casa, r + 0.09, 0.02, h[0], h[1], h[2], h[3], mat(Color(0.7, 0.85, 1.0, 0.10), 0.0, 0.05), true).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for e in [-a - 0.4, a + 0.4]:
		muro(casa, r - 0.05, 0.34, e - 0.9, e + 0.9, 0.12, 2.32, marco, false)
	muro(casa, r - 0.05, 0.34, -a - 1.3, a + 1.3, 2.25, 2.36, marco, false)
	# techo: por fuera una campana, por dentro madera clara
	domo(casa, r + 0.75, r * 0.5, techo, Vector3(0, 2.62, 0))
	var md: StandardMaterial3D = mat(Color("ecd9bd")).duplicate()
	md.cull_mode = BaseMaterial3D.CULL_DISABLED
	domo(casa, r + 0.15, r * 0.3625, md, Vector3(0, 2.72, 0), true).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	aro(casa, r + 0.55, r + 0.85, marco, Vector3(0, 2.66, 0))
	aro(casa, r + 0.16, r + 0.7, techo, Vector3(0, 2.66, 0)).scale.y = 0.12      # tapa el alero por debajo
	var puerta := Node3D.new()
	puerta.position = Vector3(-0.68, 0.12, r + 0.02)
	casa.add_child(puerta)
	var hoja := caja(puerta, Vector3(1.36, 2.12, 0.09), hoja_m, Vector3(0.68, 1.06, 0), Vector3.ZERO, true)
	aro(hoja, 0.20, 0.26, mat(Color("ffcf8a"), 0.7), Vector3(0, 0.45, 0.04), Vector3(90, 0, 0))
	bola(hoja, 0.19, mat(Color("0d1022")), Vector3(0, 0.45, 0.03), Vector3(1, 1, 0.25))
	for z in [0.09, -0.09]:
		bola(hoja, 0.05, mat(Color("ffcf8a"), 0.0, 0.3, 0.8), Vector3(0.55, -0.05, z))
	for x in [-1.05, 1.05]:
		caja(casa, Vector3(0.10, 0.10, 0.16), marco, Vector3(x, 2.02, r + 0.32))
	for i in 2:
		tubo(casa, 1.3 - i * 0.25, 1.3 - i * 0.25, 0.06, mat(Color("8f96a8")), Vector3(0, 0.03, r + 0.9 - i * 0.1))
	return puerta

## La cúpula de vidrio, con su aro en el suelo (dejando el paso de los túneles hacia `pasos`, en grados) y sus arcos
static func cupula(padre: Node3D, centro: Vector3, r: float, pasos: Array, arcos: Node3D) -> void:
	var c := ShaderMaterial.new()
	c.shader = load("res://cupula.gdshader")
	bola(padre, r, c, centro, Vector3(1, 0.72, 1), 64)
	var borde := Node3D.new()
	borde.position = centro
	padre.add_child(borde)
	var g := rad_to_deg(asin(1.35 / r))
	for i in pasos.size():      # de un túnel al siguiente
		var hasta: float = pasos[i + 1] if i + 1 < pasos.size() else pasos[0] + 360.0
		muro(borde, r - 0.22, 0.42, pasos[i] + g, hasta - g, 0.0, 0.30, mat(Color("c9d2e4"), 0.0, 0.4, 0.5), false)
	var mm: StandardMaterial3D = mat(Color("aab6cf"), 0.0, 0.4, 0.4).duplicate()
	mm.cull_mode = BaseMaterial3D.CULL_DISABLED
	for i in 8:
		var arco := Node3D.new()
		arco.position = centro
		arco.rotation_degrees.y = i * 45.0 + 22.5
		arcos.add_child(arco)
		var malla := SurfaceTool.new()
		malla.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 24:
			var a0 := PI / 2.0 * j / 24.0
			var a1 := PI / 2.0 * (j + 1) / 24.0
			var p0 := Vector3(0, sin(a0) * 0.72, cos(a0)) * r
			var p1 := Vector3(0, sin(a1) * 0.72, cos(a1)) * r
			var l := Vector3(0.045, 0, 0)
			for v in [p0 - l, p0 + l, p1 + l, p0 - l, p1 + l, p1 - l]:
				malla.set_normal(-p0.normalized())
				malla.add_vertex(v)
		pon(arco, malla.commit(), mm)
