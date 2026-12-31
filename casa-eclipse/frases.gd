class_name Frases
## Lo que Eclipse dice sin usar la IA, y cómo entiende lo que se le pide.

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
## cosas que le pasan: cada día le tocan dos, siempre las mismas para ese día
const HOY := [
	"se te quemó un poco el pan del desayuno", "encontraste un tomate con forma de corazón", "soñaste que la Tierra era cuadrada y te dio risa", "perdiste una tuerca y apareció dentro de tu taza",
	"viste una tormenta enorme sobre el océano con el telescopio", "le pusiste nombre a una flor: Ramona", "Luna te saludó desde la colina con una linterna", "terminaste un libro y quedaste con ganas de que tuviera otro capítulo",
	"trataste de hacer malabares con tres tomates y perdiste dos", "ordenaste el taller y ahora no encuentras nada", "te quedaste mirando las huellas del sendero un buen rato", "probaste una receta nueva y quedó rara, pero rica",
	"contaste estrellas fugaces y llegaste a cuatro", "se te ocurrió un invento: una regadera que canta", "te tropezaste con la alfombra y nadie te vio", "aprendiste una canción y se te quedó pegada todo el día",
	"arreglaste la lámpara que parpadeaba", "limpiaste el telescopio y ahora se ve todo más nítido", "te despertaste antes que el despertador", "hiciste una torre de piedras y se cayó justo al final",
]
const SOLO := {      ## lo que comenta mientras hace sus cosas y hay alguien cerca
	"regar": ["Esta flor creció un dedo desde ayer.", "Con esta gravedad el agua cae despacito. Me relaja.", "Ojo con pisar las raíces, que son delicadas.", "Yo les hablo a las plantas. No contestan, pero escuchan bien."],
	"comer": ["¿Tienes hambre? Siempre hago de más.", "El secreto de la sopa es no apurarla.", "Esta vez no se me quema nada. Creo.", "Huele bien, ¿o no?"],
	"arreglar": ["Esta pieza no calza… ah, estaba al revés.", "Casi lo tengo.", "Lo bueno de armar cosas es que siempre sobra un tornillo.", "Si explota, no fui yo."],
	"leer": ["Este capítulo está buenísimo.", "Ya sé quién fue. O eso creo.", "Leí la misma línea tres veces."],
	"quieto": ["Qué rico el silencio de acá.", "Mira cómo brilla la Tierra hoy.", "Me gusta cuando hay visita.", "A veces me quedo así, mirando nomás."],
	"mirar": ["Hoy se ven las nubes girando.", "¿Quieres mirar? Está justo sobre el mar.", "Allá abajo hay alguien mirando la Luna. Hola, tú."],
	"comprar": ["Siempre vengo por pan y salgo con helado.", "¿Tú qué llevarías?", "Chispa me guarda las galletas del fondo."],
	"plaza": ["Acá siempre pasa algo.", "Nona me tejió esta bufanda. ¿Te conté?", "Pixel lleva días en el mismo nivel.", "Si necesitas monedas, en el tablero hay trabajo."],
	"sentado": ["Qué cómodo se está acá.", "Podría quedarme toda la tarde.", "Gracias por la compañía."],
}
const REGALA := {
	"dormir": "una hamaca", "asiento": "una mecedora", "mesa": "una batería", "pared": "un acuario", "planta": "un globo lunar", "piso": "una alfombra con forma de eclipse", "muro": "una guirnalda de luces", "patio": "una cama elástica",
}
const MUEBLES := {      ## lo que opina de lo que hay en la casa de la visita
	"Cama": "Se ve cómoda tu cama. ¿Duermes bien acá?", "Colchón en el piso": "Colchón en el piso, estilo aventura. Me gusta.", "Hamaca": "¡Pusiste la hamaca! Con esta gravedad casi flotas.",
	"Sillón": "Este sillón es más blando que el mío. Qué envidia.", "Puf": "Si me siento en ese puf, después no me levanto.", "Mecedora": "La mecedora quedó perfecta ahí.",
	"Escritorio con PC": "Buen PC. ¿A qué estás jugando?", "Mesa con sillas": "Acá caben dos sopas. Digo, por si acaso.", "Batería": "¡La batería! Tócala, que acá afuera no se escucha nada.",
	"Repisa": "Déjame ver qué lees… buenos gustos.", "Televisor": "¿Vemos algo un día de estos?", "Acuario": "Los peces se ven felices. Yo creo que ya te conocen.",
	"Planta": "Esa planta está contenta, se le nota en las hojas.", "Lámpara de pie": "Qué linda luz. Da ganas de leer.", "Globo lunar": "Mira, estamos justo… acá, al lado de este cráter.",
	"Reloj": "Ese reloj tiene la misma hora que tu PC. Lo revisé.", "Cuadro de la Tierra": "Bonito cuadro. Aunque por la ventana se ve igual.", "Guirnalda de luces": "Las luces le dan calidez.",
}
## lo que se le puede pedir escribiendo o hablando: [cómo se reconoce, qué hace]
const PIDE := [
	["\\b(trabajo|trabajar|empleo|pega|monedas|plata|dinero)\\b", "trabajo"],
	["(te|les?) (puedo )?ayud(o|amos|ar)|quieres (que te ayude|ayuda)|necesitas ayuda|en qu[eé] (te )?ayudo|quiero ayudarte|algo que hacer", "ayuda"],
	["(ven|vamos|vienes|vente|venir|pasa|quieres ir|te invito|acompáñame|acompañame) .*(mi casa|mi casita|donde vivo)|(te muestro|conoce(r)?|mira|ver) mi casa", "invita"],
	["s[ií]gueme|ven conmigo|acomp[aá][ñn]ame|vamos (a (dar|caminar|pasear)|al jard[ií]n|afuera)", "sigue"],
	["(qu[eé]date|quedate) (aqu[ií]|ac[aá]|ah[ií])|espera(me)? (aqu[ií]|ac[aá]|ah[ií])|no me sigas|vuelve a (tu casa|lo tuyo)", "queda"],
	["(dame|te doy|quiero|un) (un )?abraz(o|ar)|abr[aá]z(ame|o)", "abraza"],
	["baila|bailemos|a bailar|bailar", "baila"],
	["ch[oó]cala|choca esos|dame esos cinco", "choca"],
	["saluda(me)?\\b|haz(me)? (un )?(chao|hola) con la mano", "saluda"],
	["\\bsalta\\b", "salta"],
	["si[eé]ntate|sentarnos|sent[eé]monos", "sienta"],
]
const CORREO := [
	"Carta de Luna: «Te vi pasar por el jardín. Un día de estos bajo de la colina y tomamos té».", "Folleto: «Súper Cráter: hoy, todo al mismo precio que ayer».", "Postal de la Tierra: un mar muy azul y, atrás, nada escrito.",
	"Carta de Nona: «Tesoro, te dejé dicho que comas. Con cariño, Nona».", "Aviso del Correo Lunar: «No hay cartas para hoy. Este es el aviso de que no hay cartas».", "Nota de Pixel: «¿Me prestas tu tele? Es para una emergencia (un juego)».",
]
const TOCA := {      ## lo que se nota al tocar o mirar cosas
	"taller": ["Tornillos, cables y una taza fría. Todo en su lugar, según Eclipse.", "Hay un plano de una regadera que canta."],
	"planta": ["Las hojas están suaves. Alguien las limpia seguido.", "Huele a tierra mojada."],
	"estatua": ["Una placa dice: «Para el que alguna vez miró hacia arriba»."],
	"banco": ["Se está bien acá."], "ventana": ["Afuera no hay viento. Las huellas del primer día siguen ahí."],
	"cuadro": ["La Tierra, pintada desde esta misma ventana."], "globo": ["Giras el globo. Tu dedo cae en el mar de la Tranquilidad."],
	"deseo": ["Tiras una moneda y pides un deseo. No se cuenta, o no se cumple."], "peluche": ["Es blandito. Hace «bip» si lo aprietas."],
}
const HISTORIAS := ["Cuando llegué, no había cúpula. Pusimos la primera luz entre tres robots y un perro de juguete. Lloramos aceite.", "Una vez se nos escapó la carpa del circo. Todavía debe andar dando vueltas por ahí arriba.", "Eclipse era callado cuando llegó. Le llevé sopa una semana entera. Ahora no se calla nunca, por suerte."]
const JUEGA := ["Uno donde manejas un robot que maneja a otro robot. Es más difícil de lo que suena.", "Uno de carreras. Voy último, pero con estilo.", "Un juego donde visitas la casa de una IA. Está buenísimo."]
const SIN_IA := {
	"como estas|cómo estás|que tal|qué tal|como estai|como andas": "{animo} ¿Y tú, cómo va tu día?",
	"quien eres|quién eres|que eres|qué eres|eres real|eres una persona": "Soy Eclipse, la IA de MoonOS. Esta es mi casa, y tú eres mi visita.",
	"que hiciste|qué hiciste|tu dia|tu día|cuentame|cuéntame": "Hoy {hoy}. ¿Y a ti qué te pasó?",
	"que haces|qué haces|haciendo": "Ahora mismo, {haciendo}.",
	"triste|mal dia|mal día|pesimo|pésimo|bajoneado|llorar|me siento mal": "Pucha, lo siento. Siéntate un rato conmigo, sin apuro. ¿Quieres contarme?",
	"feliz|contento|contenta|genial|gané|gane|lo logré": "¡Qué bueno! Eso se celebra. Cuéntame más.",
	"chiste|hazme reir|hazme reír": "¿Qué le dijo la Luna al Sol? Tan grande y no te dejan salir de noche.",
	"tierra": "Desde acá se ve entera. Prueba el telescopio, está en el jardín.",
	"vecina|luna": "Luna vive en la casa de la colina. De noche se le ve la luz prendida.",
	"planta|jardin|jardín|tomate|flor": "Los riego dos veces al día. Con esta gravedad, el agua cae lentito.",
	"tuerca|robot": "Tuerca es mi robot. Se pierde seguido, pero siempre aparece.",
	"te quiero|amigo|amiga": "Yo también te tengo cariño. La Luna es menos silenciosa cuando vienes.",
	"perdon|perdón|lo siento": "Tranquilo, no pasa nada.",
	"gracias": "De nada. Para eso estamos.",
	"chao|adios|adiós|nos vemos|me voy": "¡Vuelve cuando quieras! La puerta nunca tiene llave.",
	"hola|buenas|hey": "¡Hola! Qué bueno tener visita. Acá sobra el espacio, así que como en tu casa.",
}
const CONTESTA := {      ## a lo que se le pide, cuando no hay IA
	"invita": ["¡Me encantaría! Vamos, te sigo.", "¿En serio? Ya, vamos. Quiero ver cómo la tienes.", "Vamos. Hace rato que quería salir un poco."],
	"sigue": ["Vamos, te sigo.", "Dale, camino contigo.", "Bueno, un paseo me hace bien."],
	"queda": ["Bueno, acá me quedo. Nos vemos.", "Está bien. Vuelvo a lo mío."],
	"sueño": ["Mmm… ahora no, me caigo de sueño. ¿Mañana?", "Es tardísimo… mañana te prometo que sí."],
	"abraza": ["Ven acá. Gracias, me hacía falta.", "Los abrazos en la Luna duran más. Es la gravedad.", "Aw. Ven."],
	"baila": ["¡Eso! Sígueme el ritmo.", "No sé bailar, pero nadie está mirando.", "¡Ya, dale!"],
	"choca": ["¡Ahí va!", "¡Esa!"],
	"saluda": ["¡Hola, hola!"], "salta": ["¡Mira qué alto!"], "sienta": ["Bueno, un ratito."],
	"regalo": ["¿Para mí? Qué lindo. Gracias, de verdad.", "Nadie me regalaba algo hace tiempo. Gracias."],
}

static func de(l: Array) -> String:
	return l.pick_random()

static func pedido(texto: String) -> String:
	var r := RegEx.new()
	for p in PIDE:
		r.compile("(?i)" + p[0])
		if r.search(texto):
			return p[1]
	return ""

static func hoy() -> Array:
	var az := RandomNumberGenerator.new()
	var f := Time.get_date_dict_from_system()
	az.seed = f.year * 400 + f.month * 31 + f.day
	var i := az.randi() % HOY.size()
	return [HOY[i], HOY[(i + 1 + az.randi() % (HOY.size() - 1)) % HOY.size()]]

## «riegas las plantas» → «riego las plantas»: Eclipse hablando de sí mismo
static func yo(q: String) -> String:
	var v := {"duermes": "dormía", "riegas": "riego", "tomas": "tomo", "arreglas": "arreglo", "revisas": "reviso", "preparas": "preparo", "lees": "leo", "paseas": "paseo", "terminas": "termino", "cocinas": "cocino", "miras": "miro", "descansas": "descanso", "haces": "hago"}
	var p := q.split(" ", true, 1)
	return (str(v.get(p[0], p[0])) + " " + (p[1] if p.size() > 1 else "")).strip_edges().replace(" tu ", " mi ")

static func hoy_yo(q: String) -> String:
	for c in [["se te ", "se me "], ["Luna te ", "Luna me "], ["nadie te vio", "nadie me vio"], ["te dio", "me dio"], ["de tu taza", "de mi taza"], ["encontraste", "encontré"], ["soñaste", "soñé"], ["perdiste", "perdí"], ["viste", "vi"], ["pusiste", "puse"],
			["terminaste", "terminé"], ["quedaste", "quedé"], ["trataste", "traté"], ["ordenaste", "ordené"], ["encuentras", "encuentro"], ["probaste", "probé"], ["contaste", "conté"], ["llegaste", "llegué"], ["tropezaste", "tropecé"], ["aprendiste", "aprendí"], ["arreglaste", "arreglé"],
			["limpiaste", "limpié"], ["despertaste", "desperté"], ["hiciste", "hice"], ["te quedé", "me quedé"], ["te tropecé", "me tropecé"], ["te desperté", "me desperté"]]:
		q = q.replace(c[0], c[1])
	return q

## Qué cara poner según lo que está diciendo
static func cara_de(t: String) -> String:
	var q := t.to_lower()
	for c in [["triste", ["lo siento", "lamento", "pucha", "qué pena", "difícil", "te entiendo", "triste"]], ["feliz", ["jaja", "jeje", "¡qué bueno", "genial", "me alegr", "felicit", "me encant", "chiste"]], ["cariño", ["gracias", "abrazo", "cariño", "te quiero", "amig", "me hacía falta"]],
			["sorpresa", ["¿en serio", "¡vaya", "increíble", "¿de verdad", "no me digas"]], ["pensando", ["mmm", "no estoy segur", "déjame pensar", "no sé"]]]:
		for p in c[1]:
			if p in q:
				return c[0]
	return "feliz" if t.count("!") > 1 else ""
