"""Genera index.html (español) y en/index.html (inglés) desde plantilla.html.

Uso:  python build.py
Los textos de cada idioma, las actividades y la galería están abajo.
Para cambiar una frase, un horario o un precio se cambia aquí y se vuelve a ejecutar.
"""
import datetime
import html as H
import json
import pathlib
import re
from urllib.parse import quote

from PIL import Image

RAIZ = pathlib.Path(__file__).parent
PLANTILLA = (RAIZ / "plantilla.html").read_text(encoding="utf-8")

# ---------------------------------------------------------------- DATOS QUE SE CAMBIAN AQUÍ
WHATSAPP = "34653658779"          # número de WhatsApp de Salty Boat (con prefijo, sin +)
WHATSAPP_VISIBLE = "+34 653 658 779"

# Precios en euros por salida (barco privado). "incl" = personas incluidas en el precio base,
# "extra" = euros por cada persona de más. Si no hay "incl", el precio es fijo.
PRECIOS = {
    "delfines": dict(base=700),
    "manana": dict(base=400, incl=7, extra=50),
    "mediodia": dict(base=400, incl=7, extra=50),
    "tarde": dict(base=400, incl=7, extra=50),
    "sunset": dict(base=650),
}
TEMPORADA = ("2027-03-15", "2027-10-15")   # primer y último día que se puede reservar
MAX_PERSONAS = 11                 # máximo de personas a bordo

# id, horas, duración, fotos
ACTIVIDADES = [
    dict(id="delfines", horas="06:00–09:00", dur="3 h", fotos=["delfin", "cala-clara"]),
    dict(id="manana", horas="09:30–12:30", dur="3 h", fotos=["cap-formentor", "cala"]),
    dict(id="mediodia", horas="13:00–16:00", dur="3 h", fotos=["formentor-aereo", "barco-cenital"]),
    dict(id="tarde", horas="16:30–19:30", dur="3 h", fotos=["sant-vicenc", "barco-lateral"]),
    dict(id="sunset", horas=None, dur=None, fotos=["sunset", "cubierta"]),   # la hora cambia con la puesta de sol
]

# icono de cada tarjeta (dibujo de línea, 24x24)
ICONOS = {
    "delfines": '<path d="M8.5 14c.6-4.6 3.6-8 8-9-1.2 3-1.2 6 .3 9"/><path d="M2 15c1.7 0 1.7 1.4 3.3 1.4S7 15 8.7 15s1.6 1.4 3.3 1.4 1.7-1.4 3.3-1.4 1.7 1.4 3.4 1.4S20.300 15 22 15"/><path d="M5 19.500c1.200 0 1.200 1 2.300 1s1.200-1 2.400-1 1.100 1 2.300 1 1.200-1 2.300-1 1.200 1 2.400 1 1.100-1 2.300-1"/>',
    "manana": '<path d="M2 18h20"/><path d="M6.500 18a5.500 5.500 0 0 1 11 0"/><path d="M12 4v4"/><path d="M9.500 6.500 12 4l2.500 2.500"/><path d="m4.200 10.200 1.500 1.500M19.800 10.200l-1.500 1.500"/><path d="M7 21.500h10"/>',
    "mediodia": '<circle cx="12" cy="12" r="4.200"/><path d="M12 2.500v2.500M12 19v2.500M2.500 12H5M19 12h2.500M5.300 5.300 7 7M17 17l1.700 1.700M18.700 5.300 17 7M7 17l-1.700 1.700"/>',
    "tarde": '<path d="M12 3v12"/><path d="M12 4.500 19 15h-7z"/><path d="M12 7 6.500 15H12"/><path d="M4 17.500h16l-2 3.500H6z"/>',
    "sunset": '<path d="M2 14h20"/><path d="M6.500 14a5.500 5.500 0 0 1 11 0"/><path d="M12 3v3M4.600 6.600l1.800 1.800M19.400 6.600l-1.800 1.800"/><path d="M6 17.500h12M9 21h6"/>',
}

# archivo, grupo, texto alternativo ES, EN
GALERIA = [
    ("cala", "barco", "Vista aérea del barco fondeado en una cala de aguas turquesa", "Aerial view of the boat anchored in a turquoise cove"),
    ("barco-cenital", "barco", "Vista aérea del barco: solárium, tobogán rosa y zona de sombra", "Aerial view of the boat: sun deck, pink slide and shaded area"),
    ("cap-formentor", "mallorca", "Costa azul del Cap de Formentor, en el norte de Mallorca", "Blue coastline of Cap de Formentor in northern Mallorca"),
    ("barco-lateral", "barco", "El barco fondeado, con toldo y tablas de paddle surf", "The boat at anchor, with an awning and paddle boards"),
    ("sant-vicenc", "mallorca", "Cala Sant Vicenç, entre acantilados", "Cala Sant Vicenç between cliffs"),
    ("delfin", "delfines", "Delfín mular nadando cerca de la superficie", "Bottlenose dolphin swimming near the surface"),
    ("cubierta", "barco", "Solárium del barco con colchonetas, tobogán rosa y remos", "The boat's sun deck with cushions, a pink slide and paddles"),
    ("sunset", "mallorca", "Puesta de sol sobre el mar en Mallorca", "Sun setting over the sea in Mallorca"),
    ("cala-clara", "mallorca", "Aguas turquesas y rocas en Cala Clara", "Turquoise water and rocks at Cala Clara"),
    ("formentor-aereo", "mallorca", "Costa de Formentor vista desde arriba, con veleros fondeados", "Formentor coast from above, with anchored sailboats"),
]

ES = dict(
    lang="es", locale="es_ES", url="https://www.saltyboat.es/", base="", home="./",
    href_es="./", href_en="en/", cur_es='aria-current="true"', cur_en="",
    title="Salty Boat · Excursiones privadas en barco · Mallorca",
    desc="Salty Boat: excursiones privadas en barco por Mallorca. Delfines, mañana, mediodía, tarde y atardecer. Reserva por WhatsApp.",
    nav_label="Principal", nav_exp="Actividades", nav_calc="Calcula tu salida", nav_gal="Galería", nav_boat="El barco",
    book="Reservar", book_wa="Reservar por WhatsApp",
    kicker="Excursiones privadas en barco · Mallorca", tag="El mar, a tu manera.", see="Ver actividades",
    alt_cala="Vista aérea del barco fondeado en una cala de aguas turquesa",
    exp_k="Actividades", exp_h="Elige tu plan a bordo",
    exp_p="Cinco salidas, a tu ritmo. Toca la que más te guste para ver los detalles.",
    mas="Ver más",
    alt_lateral="Costa azul del Cap de Formentor, en el norte de Mallorca, con un islote en el mar", band_k="Norte de Mallorca", band_h="Aguas azules y costas de postal", eslora="12,3 m",
    calc_k="Calcula tu salida", calc_h="Elige, y te escribimos",
    calc_p="Escoge la actividad, el día y cuántos sois. Te llevamos a WhatsApp con el mensaje ya redactado.",
    calc_act="Actividad", calc_fecha="Fecha", calc_pers="Personas", calc_total="Resumen", calc_btn="Reservar por WhatsApp",
    boat_k="El barco", boat_h="Espacio para disfrutar del agua",
    boat_p="Solárium, zona de sombra, tobogán y tablas de paddle surf. Más detalles muy pronto.",
    d1="Eslora", d2h="Solárium", d2="Con colchonetas", d3h="Paddle surf", d3="A bordo", d4h="Tobogán", d4="Para el chapuzón",
    alt_cenital="Vista aérea del barco: solárium con colchonetas, tobogán rosa y zona de sombra",
    gal_k="Galería", gal_h="Mallorca desde el agua", f_todo="Todo", f_barco="El barco", f_mallorca="Mallorca",
    cerrar="Cerrar", ant="Anterior", sig="Siguiente",
    creditos="Fotos de Mallorca: Dronepicr (CC BY 3.0), Miquiring (CC BY-SA 4.0), originalpickaxe (CC BY 3.0), Thomas Tolkien (CC BY 2.0), vía Wikimedia Commons.",
    how_k="Cómo funciona", how_h="Reservar es sencillo",
    s1_h="Elige tu salida", s1_p="Actividad, día y cuántos sois.",
    s2_h="Confírmala por WhatsApp", s2_p="Te llevamos al chat con el mensaje ya escrito.",
    s3_h="Sube a bordo", s3_p="Te esperamos en el puerto. Solo falta el bañador.",
    contact_k="Contacto", contact_h="¿Zarpamos?",
    contact_p="Escríbenos por WhatsApp y te respondemos con disponibilidad y detalles.",
    contact_btn="Escribir por WhatsApp", note="Respondemos por WhatsApp",
    mes_ant="Mes anterior", mes_sig="Mes siguiente", temporada="Temporada 2027: del 15 de marzo al 15 de octubre.",
    saltar="Saltar al contenido", menu_l="Menú", menos_l="Una persona menos", mas_l="Una persona más",
    max_txt="Máximo {m} personas a bordo", slide_l="Foto {i} de {n}", pista_l="Fotos de la galería",
    pie_txt="Excursiones privadas en barco por el norte de Mallorca.",
    wa_label="WhatsApp",
    actividades={
        "delfines": dict(
            nombre="Delfines", dias="Lunes y jueves", resumen="Salida de madrugada para buscar delfines en el mar.",
            lead="Madrugamos para salir cuando el mar suele estar en calma y buscar delfines frente a la costa norte de Mallorca.",
            texto="Si aparecen, los observamos con respeto y a distancia, sin perseguirlos. Es fauna salvaje: depende de la temporada y de la suerte, y no se puede garantizar verlos. Con o sin delfines, la salida es un buen plan para ver amanecer sobre el mar.",
            alts=["Delfín mular nadando cerca de la superficie", "Aguas turquesas y rocas en Cala Clara"],
        ),
        "manana": dict(
            nombre="Mañana", dias="De lunes a domingo", resumen="Navegar por la costa y bañarse con la luz suave del día.",
            lead="Una salida de mañana para recorrer la costa norte, buscar una cala tranquila y bañarse sin prisas.",
            texto="Navegamos con la luz suave del día, paramos donde el mar invita al baño y disfrutamos del barco: solárium, sombra, tobogán y tablas de paddle surf.",
            alts=["Costa azul del Cap de Formentor", "Vista aérea del barco fondeado en una cala"],
        ),
        "mediodia": dict(
            nombre="Mediodía", dias="De lunes a domingo", resumen="Las horas de más sol: fondear en una cala y tirarse al agua.",
            lead="De 13:00 a 16:00, las horas centrales del día: el momento de fondear en una cala y tirarse al agua.",
            texto="Navegamos por la costa norte, paramos a bañarnos donde el mar invite y disfrutamos del barco: solárium, sombra, tobogán y tablas de paddle surf.",
            alts=["Costa de Formentor vista desde arriba, con veleros fondeados", "Vista aérea del barco: solárium, tobogán rosa y zona de sombra"],
        ),
        "tarde": dict(
            nombre="Tarde", dias="De lunes a domingo", resumen="Tres horas de tarde para navegar, bañarse y relajarse a bordo.",
            lead="De 16:30 a 19:30, una salida para navegar con la luz más cálida del día.",
            texto="Tiempo para bañarse, tomar el sol, probar el paddle surf y descubrir rincones de la costa norte de Mallorca que solo se ven desde el mar.",
            alts=["Cala Sant Vicenç, entre acantilados", "El barco fondeado, con toldo y tablas de paddle surf"],
        ),
        "sunset": dict(
            nombre="Sunset", dias="Mediante consulta", resumen="Navegar al final del día, con la luz dorada sobre la costa.",
            lead="Navegar al final del día, con luz dorada sobre la costa y el mar en calma.",
            texto="Ideal para parejas, amigos o una ocasión especial. La hora de salida cambia con la puesta de sol: te la confirmamos por WhatsApp para la fecha que elijas.",
            alts=["Puesta de sol sobre el mar en Mallorca", "Solárium del barco con colchonetas"],
        ),
    },
    precio_fijo="{b} € la salida", precio_inc="{b} € hasta {i} personas · +{e} € por persona extra (máx. {m})", hora_sunset="Al atardecer", etq_precio="Precio", etq_horario="Horario", etq_salida="Salida", etq_dur="Duración", etq_dias="Días", consultar="Consultar", reservar_act="Reservar esta salida", calcular="Calcular",
    msg_info="Hola, quiero información sobre las excursiones en barco de Salty Boat.",
    msg_act="Hola, quiero reservar la salida «{act}» ({horario}). ¿Qué disponibilidad hay?",
    msg_calc="Hola, quiero reservar la salida «{act}» ({horario}) el {fecha} para {n} {pers}.{precio} ¿Está disponible?",
    pers1="persona", persN="personas",
    js=dict(
        sel_fecha="Elige un día en el calendario.", solo_dias="Los delfines salen los lunes y los jueves: elige uno en el calendario.",
        precio_est=" Precio estimado: {p}.",
        total_l="Precio estimado", det_extra=" ({b} + {n} × {e})", fecha_pasada="Elige una fecha a partir de hoy.",
    ),
)

EN = dict(
    lang="en", locale="en_GB", url="https://www.saltyboat.es/en/", base="../", home="./",
    href_es="../", href_en="./", cur_es="", cur_en='aria-current="true"',
    title="Salty Boat · Private boat trips · Mallorca",
    desc="Salty Boat: private boat trips around Mallorca. Dolphins, morning, midday, afternoon and sunset. Book via WhatsApp.",
    nav_label="Main", nav_exp="Activities", nav_calc="Plan your trip", nav_gal="Gallery", nav_boat="The boat",
    book="Book now", book_wa="Book via WhatsApp",
    kicker="Private boat trips · Mallorca", tag="The sea, your way.", see="See activities",
    alt_cala="Aerial view of the boat anchored in a turquoise cove",
    exp_k="Activities", exp_h="Choose your plan on board",
    exp_p="Five trips, at your pace. Tap the one you like to see the details.",
    mas="See more",
    alt_lateral="Blue coastline of Cap de Formentor in northern Mallorca, with a small islet", band_k="North Mallorca", band_h="Blue waters, postcard coastlines", eslora="12.3 m",
    calc_k="Plan your trip", calc_h="Choose, and we will message you",
    calc_p="Pick the activity, the day and how many of you there are. We take you to WhatsApp with the message already written.",
    calc_act="Activity", calc_fecha="Date", calc_pers="Guests", calc_total="Summary", calc_btn="Book via WhatsApp",
    boat_k="The boat", boat_h="Space to enjoy the water",
    boat_p="Sun deck, shaded area, slide and paddle boards. More details coming soon.",
    d1="Length", d2h="Sun deck", d2="With cushions", d3h="Paddle board", d3="On board", d4h="Slide", d4="For a splash",
    alt_cenital="Aerial view of the boat: sun deck with cushions, pink slide and shaded area",
    gal_k="Gallery", gal_h="Mallorca from the water", f_todo="All", f_barco="The boat", f_mallorca="Mallorca",
    cerrar="Close", ant="Previous", sig="Next",
    creditos="Photos of Mallorca: Dronepicr (CC BY 3.0), Miquiring (CC BY-SA 4.0), originalpickaxe (CC BY 3.0), Thomas Tolkien (CC BY 2.0), via Wikimedia Commons.",
    how_k="How it works", how_h="Booking is simple",
    s1_h="Choose your trip", s1_p="Activity, day and how many of you.",
    s2_h="Confirm on WhatsApp", s2_p="We take you to the chat with the message already written.",
    s3_h="Come aboard", s3_p="We will meet you at the port. Just bring your swimsuit.",
    contact_k="Contact", contact_h="Ready to sail?",
    contact_p="Message us on WhatsApp and we will reply with availability and details.",
    contact_btn="Message us on WhatsApp", note="We reply on WhatsApp",
    mes_ant="Previous month", mes_sig="Next month", temporada="2027 season: 15 March to 15 October.",
    saltar="Skip to content", menu_l="Menu", menos_l="One guest fewer", mas_l="One more guest",
    max_txt="Maximum {m} guests on board", slide_l="Photo {i} of {n}", pista_l="Gallery photos",
    pie_txt="Private boat trips around the north of Mallorca.",
    wa_label="WhatsApp",
    actividades={
        "delfines": dict(
            nombre="Dolphins", dias="Mondays and Thursdays", resumen="An early-morning trip to look for dolphins at sea.",
            lead="We set off early, when the sea is usually calm, to look for dolphins off the north coast of Mallorca.",
            texto="If they appear, we watch them respectfully and from a distance, never chasing them. They are wild animals: it depends on the season and on luck, and sightings cannot be guaranteed. With or without dolphins, it is a lovely way to watch the sunrise over the sea.",
            alts=["Bottlenose dolphin swimming near the surface", "Turquoise water and rocks at Cala Clara"],
        ),
        "manana": dict(
            nombre="Morning", dias="Monday to Sunday", resumen="Cruise the coast and swim in the soft morning light.",
            lead="A morning trip along the north coast, finding a quiet cove and swimming without hurry.",
            texto="We sail in the soft light of the day, stop where the sea invites a swim and enjoy the boat: sun deck, shade, slide and paddle boards.",
            alts=["Blue coastline of Cap de Formentor", "Aerial view of the boat anchored in a cove"],
        ),
        "mediodia": dict(
            nombre="Midday", dias="Monday to Sunday", resumen="The sunniest hours: anchor in a cove and jump in.",
            lead="From 13:00 to 16:00, the middle of the day: the moment to anchor in a cove and jump into the water.",
            texto="We cruise the north coast, stop to swim wherever the sea invites us and enjoy the boat: sun deck, shade, slide and paddle boards.",
            alts=["Formentor coast from above, with anchored sailboats", "Aerial view of the boat: sun deck, pink slide and shaded area"],
        ),
        "tarde": dict(
            nombre="Afternoon", dias="Monday to Sunday", resumen="Three afternoon hours to cruise, swim and unwind on board.",
            lead="From 16:30 to 19:30, a trip in the warmest light of the day.",
            texto="Time to swim, sunbathe, try paddle boarding and discover corners of Mallorca's north coast that you only see from the sea.",
            alts=["Cala Sant Vicenç between cliffs", "The boat at anchor, with an awning and paddle boards"],
        ),
        "sunset": dict(
            nombre="Sunset", dias="On request", resumen="Sail at the end of the day, in golden light over the coast.",
            lead="Sail at the end of the day, with golden light over the coast and a calm sea.",
            texto="Ideal for couples, friends or a special occasion. The departure time changes with the sunset: we confirm it on WhatsApp for the date you choose.",
            alts=["Sun setting over the sea in Mallorca", "The boat's sun deck with cushions"],
        ),
    },
    precio_fijo="€{b} per trip", precio_inc="€{b} up to {i} guests · +€{e} per extra guest (max. {m})", hora_sunset="At sunset", etq_precio="Price", etq_horario="Time", etq_salida="Departure", etq_dur="Duration", etq_dias="Days", consultar="Ask us", reservar_act="Book this trip", calcular="Calculate",
    msg_info="Hi, I would like information about Salty Boat's boat trips.",
    msg_act="Hi, I would like to book the \"{act}\" trip ({horario}). What availability do you have?",
    msg_calc="Hi, I would like to book the \"{act}\" trip ({horario}) on {fecha} for {n} {pers}.{precio} Is it available?",
    pers1="guest", persN="guests",
    js=dict(
        sel_fecha="Choose a day on the calendar.", solo_dias="Dolphin trips run on Mondays and Thursdays: pick one on the calendar.",
        precio_est=" Estimated price: {p}.",
        total_l="Estimated price", det_extra=" ({b} + {n} × {e})", fecha_pasada="Choose a date from today onwards.",
    ),
)


# ---------------------------------------------------------------- piezas de HTML
ANCHOS = (480, 800, 1200, 1600)   # versiones de cada foto, para no mandar al móvil la foto grande
T_100 = "100vw"
T_MEDIA = "(max-width:860px) 90vw, 560px"
T_GAL = "(max-width:1290px) 90vw, 1160px"


def wa(texto):
    return "https://wa.me/%s?text=%s" % (WHATSAPP, quote(texto, safe=""))


_fotos = {}
def foto(nombre):
    """Tamaño original y anchos disponibles; crea las versiones WebP que falten en img/r/."""
    if nombre in _fotos:
        return _fotos[nombre]
    origen = RAIZ / "img" / (nombre + ".jpg")
    (RAIZ / "img" / "r").mkdir(exist_ok=True)
    with Image.open(origen) as im:
        im = im.convert("RGB")
        w, h = im.size
        anchos = [a for a in ANCHOS if a <= w]
        for a in anchos:
            dest = RAIZ / "img" / "r" / ("%s-%d.webp" % (nombre, a))
            if not dest.exists() or dest.stat().st_mtime < origen.stat().st_mtime:
                im.resize((a, round(h * a / w)), Image.LANCZOS).save(dest, "WEBP", quality=78, method=6)
    _fotos[nombre] = (w, h, anchos)
    return _fotos[nombre]


def srcset(nombre, base):
    return ", ".join("%simg/r/%s-%d.webp %dw" % (base, nombre, a, a) for a in foto(nombre)[2])


def img(nombre, alt, base, tam, lazy=True, extra=""):
    w, h, _ = foto(nombre)
    return '<img src="%simg/%s.jpg" srcset="%s" sizes="%s" width="%d" height="%d" alt="%s"%s%s>' % (
        base, nombre, srcset(nombre, base), tam, w, h, H.escape(alt, quote=True),
        ' loading="lazy" decoding="async"' if lazy else "", extra)


def horario_txt(a, t):
    return a["horas"] or t["hora_sunset"].lower()


def precio_txt(id_, t):
    p = PRECIOS[id_]
    if "incl" in p:
        return t["precio_inc"].format(b=p["base"], i=p["incl"], e=p["extra"], m=MAX_PERSONAS)
    return t["precio_fijo"].format(b=p["base"])


def piezas(t):
    base = t["base"]
    acts = t["actividades"]
    tarjetas, bloques, opciones, ofertas = [], [], [], []
    for i, a in enumerate(ACTIVIDADES, 1):
        x = acts[a["id"]]
        hor = horario_txt(a, t)
        tarjetas.append(
            '<a href="#%s"><span class="ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">%s</svg></span><span class="n">0%d</span><h3>%s</h3><p class="h">%s</p><p>%s</p><span class="mas">%s <span aria-hidden="true">→</span></span></a>'
            % (a["id"], ICONOS[a["id"]], i, x["nombre"], H.escape(hor), x["resumen"], t["mas"]))
        dur = a["dur"] or t["consultar"]
        etq_h = t["etq_horario"]
        datos = ('<div class="datos"><div><strong>%s</strong><span>%s</span></div><div><strong>%s</strong><span>%s</span></div>'
                 '<div><strong>%s</strong><span>%s</span></div></div>') % (a["horas"] or t["hora_sunset"], etq_h, dur, t["etq_dur"], x["dias"], t["etq_dias"])
        fotos = "".join(img(f, x["alts"][k], base, T_MEDIA) for k, f in enumerate(a["fotos"]))
        msg = t["msg_act"].format(act=x["nombre"], horario=hor)
        bloques.append(
            '<section class="act%s" id="%s" aria-labelledby="t-%s"><div class="wrap"><div class="fotos rv">%s</div><div class="rv">'
            '<p class="kicker">0%d · %s</p><h2 id="t-%s">%s</h2><div class="linea"></div><p class="lead">%s</p><p class="d">%s</p>%s'
            '<p class="precio"><span>%s</span> %s</p><div class="acciones izq"><a class="btn s" href="%s" target="_blank" rel="noopener">%s</a>'
            '<a class="btn d" href="#reserva" data-pick="%s">%s</a></div></div></div></section>'
            % (" inv" if i % 2 == 0 else "", a["id"], a["id"], fotos, i, H.escape(hor), a["id"], x["nombre"], x["lead"], x["texto"], datos,
               t["etq_precio"], precio_txt(a["id"], t), wa(msg), t["reservar_act"], a["id"], t["calcular"]))
        opciones.append(
            '<label><input type="radio" name="act" value="%s"%s><span class="o"><b>%s</b><small>%s</small></span></label>'
            % (a["id"], " checked" if i == 1 else "", x["nombre"], H.escape(hor)))
        ofertas.append({"@type": "Offer", "name": x["nombre"], "description": x["resumen"], "price": PRECIOS[a["id"]]["base"],
                        "priceCurrency": "EUR", "url": t["url"] + "#" + a["id"]})
    filtros = "".join('<button type="button" data-f="%s" aria-pressed="%s">%s</button>' % (k, "true" if k == "todo" else "false", t["f_" + k])
                      for k in ("todo", "barco", "mallorca"))
    items, minis = [], []
    for n, (f, grupo, alt_es, alt_en) in enumerate(GALERIA):
        alt = alt_es if t["lang"] == "es" else alt_en
        g = "barco" if grupo == "barco" else "mallorca"
        items.append('<figure class="sl" data-g="%s" role="group" aria-roledescription="slide">%s</figure>' % (g, img(f, alt, base, T_GAL, lazy=n > 0)))
        minis.append('<button type="button" data-g="%s" aria-label="%s"><img src="%simg/r/%s-480.webp" width="104" height="70" alt="" loading="lazy" decoding="async"></button>'
                     % (g, H.escape(alt, quote=True), base, f))
    cfg = dict(
        wa=WHATSAPP, lang=t["lang"], precios=PRECIOS, max=MAX_PERSONAS, desde=TEMPORADA[0], hasta=TEMPORADA[1],
        pers1=t["pers1"], persN=t["persN"], msg=t["msg_calc"], js=t["js"], slide=t["slide_l"],
        acts={a["id"]: dict(nombre=acts[a["id"]]["nombre"], horario=horario_txt(a, t)) for a in ACTIVIDADES},
    )
    ld = {
        "@context": "https://schema.org", "@type": "LocalBusiness", "name": "Salty Boat", "url": t["url"],
        "description": t["desc"], "image": "https://www.saltyboat.es/img/cala.jpg", "telephone": "+" + WHATSAPP,
        "areaServed": "Mallorca", "address": {"@type": "PostalAddress", "addressRegion": "Illes Balears", "addressCountry": "ES"},
        "makesOffer": ofertas,
    }
    return dict(
        exp_cards="".join(tarjetas), acts_html="".join(bloques), calc_opciones="".join(opciones),
        gal_filtros=filtros, gal_items="".join(items), gal_minis="".join(minis),
        wa_info=wa(t["msg_info"]),
        cfg_json=json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/"),
        ld_json=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
        wa_num=WHATSAPP_VISIBLE, wa_tel="+" + WHATSAPP,
        max_txt=t["max_txt"].format(m=MAX_PERSONAS),
        hero_img=img("cala", t["alt_cala"], base, T_100, lazy=False, extra=' fetchpriority="high"'),
        hero_pre='<link rel="preload" as="image" href="%simg/r/cala-1600.webp" imagesrcset="%s" imagesizes="100vw" fetchpriority="high">' % (base, srcset("cala", base)),
        banda_img=img("cap-formentor", t["alt_lateral"], base, T_100, extra=" data-par"),
        barco_img=img("barco-cenital", t["alt_cenital"], base, T_MEDIA),
    )


def generar(t, destino):
    textos = {k: v for k, v in t.items() if isinstance(v, str)}
    textos.update(piezas(t))
    html = PLANTILLA
    for clave, valor in textos.items():
        html = html.replace("[[%s]]" % clave, valor)
    sobran = set(re.findall(r"\[\[(\w+)\]\]", html))
    if sobran:
        raise SystemExit("Faltan textos en %s: %s" % (destino, ", ".join(sorted(sobran))))
    ruta = RAIZ / destino
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text(html, encoding="utf-8", newline="\n")
    print("escrito", destino)


def extras():
    """Archivos para buscadores, página de error e icono para el móvil."""
    hoy = datetime.date.today().isoformat()
    urls = "".join(
        '<url><loc>%s</loc><lastmod>%s</lastmod>'
        '<xhtml:link rel="alternate" hreflang="es" href="https://www.saltyboat.es/"/>'
        '<xhtml:link rel="alternate" hreflang="en" href="https://www.saltyboat.es/en/"/></url>' % (u, hoy)
        for u in ("https://www.saltyboat.es/", "https://www.saltyboat.es/en/"))
    (RAIZ / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">%s</urlset>\n' % urls, encoding="utf-8", newline="\n")
    (RAIZ / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: https://www.saltyboat.es/sitemap.xml\n", encoding="utf-8", newline="\n")
    (RAIZ / "404.html").write_text("""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Página no encontrada · Salty Boat</title><meta name="robots" content="noindex">
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;text-align:center;background:#0c2236;color:#fff;
font-family:"Jost","Avenir Next","Century Gothic","Segoe UI",system-ui,sans-serif;padding:24px}
p.k{letter-spacing:.38em;text-transform:uppercase;font-size:.74rem;color:#ffc2d8}h1{font-weight:400;font-size:clamp(2rem,7vw,4rem);margin:.4em 0}
p{color:#b9c9d6;line-height:1.7}a{display:inline-block;margin:28px 8px 0;padding:15px 34px;border-radius:999px;background:#dc2a6c;color:#fff;
text-decoration:none;letter-spacing:.24em;text-transform:uppercase;font-size:.78rem}a.o{background:none;border:1px solid #ffffff80}</style></head>
<body><main><p class="k">Salty Boat</p><h1>Esta página se ha ido a la deriva</h1>
<p>La dirección no existe o ha cambiado.<br><span lang="en">This page does not exist or has moved.</span></p>
<a href="/">Volver al inicio</a><a class="o" href="/en/" lang="en">Back to home</a></main></body></html>
""", encoding="utf-8", newline="\n")
    icono = RAIZ / "img" / "icono-180.png"
    if not icono.exists():
        from PIL import ImageDraw
        e = 4 * 180 / 64
        im = Image.new("RGB", (720, 720), "#0c2236")
        d = ImageDraw.Draw(im)
        d.line([(32 * e, 12 * e), (32 * e, 40 * e)], fill="#ff5a96", width=int(1.6 * e))
        d.polygon([(32 * e, 14 * e), (46 * e, 36 * e), (32 * e, 36 * e)], fill="#ff5a96")
        d.polygon([(18 * e, 44 * e), (46 * e, 44 * e), (41 * e, 52 * e), (23 * e, 52 * e)], fill="#ff5a96")
        im.resize((180, 180), Image.LANCZOS).save(icono, "PNG", optimize=True)


generar(ES, "index.html")
generar(EN, "en/index.html")
extras()
