class_name Pantalla
extends CanvasLayer
## Todo lo que va encima del juego: avisos, la charla, el cuaderno, el menú y los muebles.

signal manda(texto: String)
signal sale
const NARANJO := Color("ffb86b")
var aviso: Label
var tarea: Label
var bolsillo: Label
var titulo: Control
var panel: PanelContainer
var dice: RichTextLabel
var quien: Label
var botones: HFlowContainer
var escribe: LineEdit
var micro: Button
var subtitulo: Label
var cuaderno: PanelContainer
var menu: PanelContainer
var ajustes: PanelContainer
var elige: PanelContainer
var lente: ColorRect
var raiz: Control
var _sub: Tween
var _avi: Tween

func vidrio(margen := 22) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.055, 0.065, 0.125, 0.93)
	s.set_corner_radius_all(20)
	s.set_border_width_all(1)
	s.border_color = Color(1, 1, 1, 0.16)
	s.set_content_margin_all(margen)
	s.anti_aliasing_size = 1.2
	return s

func boton(t: String, f: Callable, chico := false) -> Button:
	var b := Button.new()
	b.text = t
	for e in [["normal", 0.10], ["hover", 0.20], ["pressed", 0.28], ["focus", 0.0], ["disabled", 0.04]]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color(1, 1, 1, e[1])
		s.set_corner_radius_all(12)
		s.content_margin_left = 14 if chico else 20
		s.content_margin_right = s.content_margin_left
		s.content_margin_top = 6 if chico else 10
		s.content_margin_bottom = s.content_margin_top
		b.add_theme_stylebox_override(e[0], s)
	if chico:
		b.add_theme_font_size_override("font_size", 18)
		b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(f)
	return b

func _init() -> void:
	raiz = Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tema := Theme.new()
	var letra := SystemFont.new()
	letra.font_names = PackedStringArray(["Inter", "Noto Sans", "sans-serif"])
	tema.default_font = letra
	tema.default_font_size = 22
	raiz.theme = tema
	add_child(raiz)
	lente = ColorRect.new()
	var lm := ShaderMaterial.new()
	lm.shader = load("res://lente.gdshader")
	lente.material = lm
	lente.set_anchors_preset(Control.PRESET_FULL_RECT)
	lente.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lente.visible = false
	raiz.add_child(lente)
	aviso = Label.new()
	aviso.add_theme_stylebox_override("normal", vidrio(14))
	raiz.add_child(aviso)
	aviso.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 90)
	aviso.grow_horizontal = Control.GROW_DIRECTION_BOTH
	tarea = Label.new()
	tarea.add_theme_stylebox_override("normal", vidrio(14))
	raiz.add_child(tarea)
	tarea.position = Vector2(26, 26)
	tarea.visible = false
	bolsillo = Label.new()
	bolsillo.add_theme_stylebox_override("normal", vidrio(14))
	raiz.add_child(bolsillo)
	bolsillo.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 26)
	bolsillo.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	subtitulo = Label.new()
	subtitulo.add_theme_font_size_override("font_size", 25)
	subtitulo.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	subtitulo.add_theme_constant_override("shadow_offset_y", 2)
	subtitulo.add_theme_constant_override("shadow_outline_size", 8)
	subtitulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitulo.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	raiz.add_child(subtitulo)
	subtitulo.anchor_left = 0.2
	subtitulo.anchor_right = 0.8
	subtitulo.anchor_top = 0.74
	subtitulo.anchor_bottom = 0.80
	_charla()
	elige = PanelContainer.new()
	elige.add_theme_stylebox_override("panel", vidrio())
	raiz.add_child(elige)
	elige.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	elige.anchor_left = 0.16
	elige.anchor_right = 0.84
	elige.offset_bottom = -26
	elige.grow_vertical = Control.GROW_DIRECTION_BEGIN
	titulo = Control.new()
	titulo.set_anchors_preset(Control.PRESET_FULL_RECT)
	titulo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.add_child(titulo)
	for x in [["La casa de Eclipse", 58, 0.02], ["Camina con W A S D. La tuya está al otro lado del túnel", 22, 0.11]]:
		var l := Label.new()
		l.text = x[0]
		l.add_theme_font_size_override("font_size", x[1])
		l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.6))
		l.add_theme_constant_override("shadow_offset_y", 3)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		titulo.add_child(l)
		l.anchor_right = 1.0
		l.anchor_top = x[2]
	for p in [panel, titulo, aviso, elige]:
		p.visible = false

func _charla() -> void:
	panel = PanelContainer.new()
	panel.add_theme_stylebox_override("panel", vidrio())
	raiz.add_child(panel)
	panel.anchor_left = 0.18
	panel.anchor_right = 0.82
	panel.anchor_top = 0.62
	panel.anchor_bottom = 0.96
	var c := VBoxContainer.new()
	c.add_theme_constant_override("separation", 10)
	panel.add_child(c)
	var arriba := HBoxContainer.new()
	c.add_child(arriba)
	quien = Label.new()
	quien.text = "Eclipse"
	quien.add_theme_color_override("font_color", NARANJO)
	quien.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	arriba.add_child(quien)
	var salir := Label.new()
	salir.text = "Esc para despedirte"
	salir.add_theme_font_size_override("font_size", 16)
	salir.modulate.a = 0.6
	arriba.add_child(salir)
	dice = RichTextLabel.new()
	dice.size_flags_vertical = Control.SIZE_EXPAND_FILL
	dice.scroll_following = true
	dice.add_theme_font_size_override("normal_font_size", 23)
	c.add_child(dice)
	botones = HFlowContainer.new()
	botones.add_theme_constant_override("h_separation", 8)
	botones.add_theme_constant_override("v_separation", 8)
	c.add_child(botones)
	var abajo := HBoxContainer.new()
	abajo.add_theme_constant_override("separation", 10)
	c.add_child(abajo)
	escribe = LineEdit.new()
	escribe.max_length = 600
	escribe.keep_editing_on_text_submit = true
	escribe.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for e in ["normal", "focus"]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color(1, 1, 1, 0.09)
		s.set_corner_radius_all(12)
		s.set_content_margin_all(12)
		s.set_border_width_all(1)
		s.border_color = Color(1, 0.72, 0.42, 0.65 if e == "focus" else 0.15)
		escribe.add_theme_stylebox_override(e, s)
	escribe.text_submitted.connect(func(t: String) -> void: manda.emit(t))
	escribe.gui_input.connect(func(e: InputEvent) -> void:
		if e.is_action_pressed("ui_cancel") and panel.visible:
			get_viewport().set_input_as_handled()
			sale.emit()
		elif e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_TAB and micro.visible:
			get_viewport().set_input_as_handled()
			micro.pressed.emit())
	abajo.add_child(escribe)
	micro = boton("Hablarle (Tab)", func() -> void: pass, true)
	micro.visible = false
	abajo.add_child(micro)

func pone_botones(lista: Array) -> void:      ## [[texto, función]]
	for b in botones.get_children():
		botones.remove_child(b)
		b.queue_free()
	for x in lista:
		botones.add_child(boton(x[0], x[1], true))

func hoja(nombre: String, lista: Array, arriba := 0.22, abajo := 0.78) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", vidrio(30))
	raiz.add_child(p)
	p.anchor_left = 0.27
	p.anchor_right = 0.73
	p.anchor_top = arriba
	p.anchor_bottom = abajo
	var c := VBoxContainer.new()
	c.add_theme_constant_override("separation", 16)
	p.add_child(c)
	var t := Label.new()
	t.text = nombre
	t.add_theme_font_size_override("font_size", 32)
	t.add_theme_color_override("font_color", NARANJO)
	c.add_child(t)
	var l := RichTextLabel.new()
	l.name = "texto"
	l.size_flags_vertical = Control.SIZE_EXPAND_FILL
	l.add_theme_font_size_override("normal_font_size", 20)
	c.add_child(l)
	var f := HFlowContainer.new()
	f.name = "botones"
	f.add_theme_constant_override("h_separation", 10)
	f.add_theme_constant_override("v_separation", 10)
	c.add_child(f)
	p.visible = false
	llena(p, "", lista)
	return p

func llena(p: PanelContainer, texto: String, lista: Array) -> void:
	p.find_child("texto", true, false).text = texto
	var f := p.find_child("botones", true, false)
	for b in f.get_children():
		f.remove_child(b)
		b.queue_free()
	for b in lista:
		f.add_child(boton(b[0], b[1]))

## Filas para elegir: [[nombre, [[texto o color, elegido, función]]]]
func pone_elige(nombre: String, filas: Array, abajo: Array) -> void:
	for h in elige.get_children():
		elige.remove_child(h)
		h.queue_free()
	var c := VBoxContainer.new()
	c.add_theme_constant_override("separation", 12)
	elige.add_child(c)
	var t := Label.new()
	t.text = nombre
	t.add_theme_color_override("font_color", NARANJO)
	t.add_theme_font_size_override("font_size", 26)
	c.add_child(t)
	for fila in filas:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 8)
		c.add_child(h)
		var l := Label.new()
		l.text = fila[0]
		l.custom_minimum_size.x = 118
		l.add_theme_font_size_override("font_size", 18)
		h.add_child(l)
		var f2 := HFlowContainer.new()
		f2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		f2.add_theme_constant_override("h_separation", 8)
		f2.add_theme_constant_override("v_separation", 8)
		h.add_child(f2)
		for x in fila[1]:
			var b := boton(x[0] if x[0] is String else "", x[2], true)
			var normal: StyleBoxFlat = b.get_theme_stylebox("normal").duplicate()
			if x[0] is Color:
				b.custom_minimum_size = Vector2(46, 40)
				normal.bg_color = x[0]
				b.add_theme_stylebox_override("hover", normal)
				b.add_theme_stylebox_override("pressed", normal)
			if x[1]:
				normal.set_border_width_all(3)
				normal.border_color = Color.WHITE
			b.add_theme_stylebox_override("normal", normal)
			b.disabled = x.size() > 3
			f2.add_child(b)
	var f := HBoxContainer.new()
	f.add_theme_constant_override("separation", 10)
	c.add_child(f)
	for b in abajo:
		f.add_child(boton(b[0], b[1]))
	elige.offset_top = elige.offset_bottom      # que se achique si ahora tiene menos

func presenta() -> void:
	titulo.visible = true
	titulo.modulate.a = 0.0
	var t := create_tween()
	t.tween_property(titulo, "modulate:a", 1.0, 1.2)
	t.tween_interval(3.6)
	t.tween_property(titulo, "modulate:a", 0.0, 1.4)
	t.tween_callback(func() -> void: titulo.visible = false)

func suelta(t: String) -> void:
	subtitulo.text = t
	subtitulo.modulate.a = 1.0
	if _sub:
		_sub.kill()
	_sub = create_tween()
	_sub.tween_interval(3.0 + t.length() * 0.05)
	_sub.tween_property(subtitulo, "modulate:a", 0.0, 0.7)
