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
