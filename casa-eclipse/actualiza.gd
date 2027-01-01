class_name Actualiza
extends Node
## El juego se actualiza solo: mira si hay una versión nueva, baja el archivo con todo el juego (pesa muy poco), comprueba su huella y lo cambia al cerrarse.
## No toca los recuerdos, la IA ni la voz. Si algo falla, queda la versión que ya estaba.

const VERSION := 5
const NOMBRE := "0.5"
const NOVEDADES := "Eclipse ya no se queda repitiendo lo mismo, y si le dices algo feo, lo nota."
const SITIO := "https://github.com/Himplacencio/mi-p-gina/releases/download/casa-eclipse/"
const TOPE := 64 * 1024 * 1024

signal cuenta(texto: String)
var sola := true
var lista := false           ## ya se bajó y se pone al salir
var dice := ""               ## lo que se muestra en el menú
var buscando := false
var pck := ""
var forzada := false        ## solo para la foto de la prueba
var sitio := SITIO

func _ready() -> void:
	if OS.has_environment("CASA_ACTUALIZA"):      # para la prueba
		sitio = OS.get_environment("CASA_ACTUALIZA")
		print("VERSION ", VERSION)
	pck = OS.get_executable_path().get_basename() + ".pck"
	if not puede():
		return
	get_tree().create_timer(20.0).timeout.connect(func() -> void: _borra(pck + ".anterior"))      # la nueva funciona: la de antes ya no hace falta
	await get_tree().create_timer(2.0).timeout
	while true:
		if sola and not lista:
			busca()
		await get_tree().create_timer(6 * 3600.0).timeout

## Solo si es la copia descomprimida en una carpeta de la persona
func puede() -> bool:
	if forzada:
		return true
	if not OS.has_feature("template") or not FileAccess.file_exists(pck):
		return false
	var f := FileAccess.open(pck + ".parte", FileAccess.WRITE)
	if not f:
		return false
	f.close()
	_borra(pck + ".parte")
	return true

func _borra(r: String) -> void:
	if FileAccess.file_exists(r):
		DirAccess.remove_absolute(r)

func _pide(direccion: String, archivo := "", tope := 65536) -> Array:
	var h := HTTPRequest.new()
	h.body_size_limit = tope
	h.timeout = 600.0 if archivo != "" else 20.0
	h.use_threads = true
	h.download_file = archivo
	add_child(h)
	var r := [0, 0, [], PackedByteArray()]
	if h.request(direccion) == OK:
		r = await h.request_completed
	h.queue_free()
	return r if int(r[0]) == HTTPRequest.RESULT_SUCCESS and int(r[1]) == 200 else []

func busca(avisa := false) -> void:
	if buscando or lista:
		return
	buscando = true
	dice = "Buscando…"
	var falla := await _busca()
	buscando = false
	dice = falla
	if lista:
		cuenta.emit("Hay una versión nueva. Se pone sola cuando salgas.")
	elif avisa:
		cuenta.emit(falla)

func _busca() -> String:
	var r := await _pide(sitio + "casa.json")
	if r.is_empty():
		return "No pude buscar. Revisa el internet y prueba en un rato."
	var d = JSON.parse_string((r[3] as PackedByteArray).get_string_from_utf8())
	if not d is Dictionary or not d.get("version") is float or not d.get("sha256") is String:
		return "No pude leer la versión nueva."
	if int(d.version) <= VERSION:
		return "Ya tienes la última versión."
	var v := Engine.get_version_info()
	if str(d.get("godot", "")) != "%d.%d" % [v.major, v.minor]:      # cambió el motor: el archivo nuevo no andaría con este programa
		return "Hay una versión nueva que se descarga completa, desde donde bajaste el juego."
	var nuevo := pck + ".nuevo"
	if not FileAccess.file_exists(nuevo) or FileAccess.get_sha256(nuevo) != d.sha256:
		var parte := pck + ".parte"
		var b := await _pide(sitio + "casa-%d.pck" % int(d.version), parte, TOPE)
		if b.is_empty() or FileAccess.get_sha256(parte) != d.sha256:
			_borra(parte)
			return "La descarga no llegó bien. No se cambió nada."
		if DirAccess.rename_absolute(parte, nuevo) != OK:
			_borra(parte)
			return "No pude guardar la versión nueva."
	lista = true
	return "Versión %s lista: se pone al salir." % str(d.get("nombre", d.version)).left(12)

func reinicia() -> void:
	OS.set_restart_on_exit(true)

func _exit_tree() -> void:
	if lista and FileAccess.file_exists(pck + ".nuevo"):
		_borra(pck + ".anterior")
		if DirAccess.rename_absolute(pck, pck + ".anterior") == OK and DirAccess.rename_absolute(pck + ".nuevo", pck) != OK:
			DirAccess.rename_absolute(pck + ".anterior", pck)
