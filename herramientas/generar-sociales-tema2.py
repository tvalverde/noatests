"""Genera los 9 ejercicios de Ciencias Sociales, unidad 2 «Centinelas de paisajes» (puntos 1, 2 y 3; libro pp. 28-37).
Pensados para APRENDER: por cada punto, 1 «Aprende» (con el recuadro Repasa abierto), 2 «Practica» (Repasa plegado)
y 3 «¿Lo sabes?» (sin Repasa). Cada pregunta trae una explicación que se ve al entregar.
Las respuestas que dependen de una clasificación o de un dibujo se calculan aquí con tablas sacadas del libro
(tests/sociales.js las recalcula con sus propias tablas y con los datos del dibujo).
Uso: python3 herramientas/generar-sociales-tema2.py"""
import os, html, json, hashlib, math
AQUI=os.path.dirname(os.path.abspath(__file__))
V=json.load(open(os.path.join(AQUI,'version.json')))['version']
TEMA='tema2-centinelas-de-paisajes'
RAIZ=os.path.join(AQUI,'..','sociales',TEMA)

# ---------- tablas del libro ----------
# p. 28-29: causas que cambian los paisajes
CAUSA={'terremotos':'natural','erupciones volcánicas':'natural','sequías prolongadas':'natural','erosión':'natural',
       'carreteras':'artificial','vías de ferrocarril':'artificial','puentes':'artificial','edificios':'artificial',
       'molinos eólicos':'artificial','presas':'artificial','deforestación':'artificial'}
# p. 30: elementos naturales y artificiales (claves = las del dibujo .paisaje y palabras del libro)
ELEMENTO={'relieve':'natural','agua':'natural','vegetación':'natural','fauna':'natural','flora':'natural','ríos':'natural','mares':'natural','lagos':'natural','montañas':'natural','valles':'natural',
          'edificios':'artificial','carretera':'artificial','carreteras':'artificial','puente':'artificial','puentes':'artificial','túnel':'artificial','túneles':'artificial','cultivo':'artificial','zonas de cultivo':'artificial'}
# pp. 31-35: formas del relieve de costa y de interior
COSTA=['cabo','península','istmo','golfo','bahía','isla','archipiélago','acantilado','playa']
MONTANA=['montaña','sierra','cordillera','colina','valle']
LLANURA=['llanura','meseta','depresión']
def lugar(f):return 'de costa' if f in COSTA else 'de interior'
def tipo_interior(f):return 'de montaña' if f in MONTANA else 'de llanura'
# pp. 36-37: relieve de España
GRUPO={'sistema Central':'dentro de la Meseta','montes de Toledo':'dentro de la Meseta',
       'montes de León':'bordea la Meseta','cordillera Cantábrica':'bordea la Meseta','sistema Ibérico':'bordea la Meseta','Sierra Morena':'bordea la Meseta',
       'macizo Galaico':'exterior','montes Vascos':'exterior','Pirineos':'exterior','cordillera Costero-Catalana':'exterior','sistemas Béticos':'exterior'}
GRUPOS=['bordea la Meseta','dentro de la Meseta','exterior']
# centros aproximados (longitud, latitud) de lo que dibuja sociales/dibujos.js, para "está al norte/sur/este/oeste de"
CENTRO={'Meseta':(-4.68,40.38),'cordillera Cantábrica':(-5.125,43.03),'Sierra Morena':(-4.85,38.30),'sistema Ibérico':(-1.98,41.16),
        'cordillera Costero-Catalana':(1.87,41.50),'sistema Central':(-5.075,40.54),'montes de Toledo':(-4.70,39.525),
        'montes Vascos':(-2.43,43.05),'Pirineos':(0.725,42.655),'macizo Galaico':(-7.73,42.50)}
def direccion(a,b):
    (x1,y1),(x2,y2)=CENTRO[a],CENTRO[b];dx=(x1-x2)*math.cos(math.radians(40));dy=y1-y2
    if abs(dy)>2*abs(dx):return 'norte' if dy>0 else 'sur'
    if abs(dx)>2*abs(dy):return 'este' if dx>0 else 'oeste'
    raise AssertionError('dirección dudosa: %s respecto a %s'%(a,b))
CARD=['norte','sur','este','oeste']
NA=['natural','artificial']

# ---------- piezas de HTML ----------
def baraja(r,ops):
    if len(ops)<=2:return ops
    # el orden depende solo del conjunto de opciones: todas las filas de una pregunta las ven igual (y no depende de la respuesta)
    clave='|'.join(sorted(ops))
    return sorted(ops,key=lambda o:hashlib.md5((clave+'#'+o).encode()).hexdigest())
def g(r,ops,mezclar=True):
    assert r in ops,(r,ops)
    ops=baraja(r,ops) if mezclar else ops
    return '<span class="grupo" data-r="%s">%s</span>'%(html.escape(r),''.join('<span class="opcion">%s</span>'%html.escape(o) for o in ops))
def i(r,num=False):
    return '<input type="text"%s data-r="%s">'%(' inputmode="numeric"' if num else '',html.escape(r))
def fila(t,attrs=''):return '  <div class="fila"%s>%s</div>'%((' '+attrs) if attrs else '',t)
def L(x):return '<b>%s</b>'%x
def e(t):return html.escape(t)
def dib(clase,**a):
    return '  <div class="%s"%s></div>'%(clase,''.join(' data-%s="%s"'%(k.replace('_','-'),html.escape(v)) for k,v in a.items()))
def letras(d):return ';'.join('%s=%s'%(k,v) for k,v in d.items())
SIN_DIBUJO='sin-dibujo'  # 5.º elemento: el enunciado nombra una forma (isla, montaña…) pero la pregunta no lleva dibujo a propósito
def preg(n,q):
    tipo,titulo,cuerpo,explica=q[:4]
    extra=' data-sin-dibujo="1"' if len(q)>4 and q[4]==SIN_DIBUJO else ''
    return ('<div class="pregunta" data-tipo="%s"%s>\n  <h2><span class="num">%d</span>%s</h2>\n%s\n  <p class="explica">💡 %s</p>\n</div>\n'
            %(tipo,extra,n,titulo,'\n'.join(cuerpo),e(explica)))

# filas que se calculan con las tablas
def causa(txt,clave):return fila(txt+' → causa '+g(CAUSA[clave],NA,False),'data-clase="causa:%s"'%clave)
def elemento(txt,clave):return fila(txt+' '+g(ELEMENTO[clave],NA,False),'data-clase="elemento:%s"'%clave)
def elemento_letra(Lt,valor):return fila(L(Lt)+' es un elemento '+g(ELEMENTO[valor],NA,False),'data-clase="elemento:@%s"'%Lt)
def forma_lugar(f):return fila(e(f[0].upper()+f[1:])+' '+g(lugar(f),['de costa','de interior'],False),'data-clase="lugar:%s"'%f)
def forma_tipo(f):return fila(e(f[0].upper()+f[1:])+' '+g(tipo_interior(f),['de montaña','de llanura'],False),'data-clase="interior:%s"'%f)
def grupo(s):return fila(e(s[0].upper()+s[1:])+' '+g(GRUPO[s],GRUPOS,False),'data-clase="grupo:%s"'%s)
def dir_fila(a,b,txt):return fila(txt.replace('@',g(direccion(a,b),CARD,False)),'data-direccion="%s|%s"'%(a,b))
def del_dibujo(txt,que,r,ops):return fila(txt+' '+g(r,ops,False),'data-del-dibujo="%s"'%que)
def letra_g(Lt,r,ops,antes=' es '):return fila(L(Lt)+antes+g(r,ops))
def anagrama(pista,letras_,partes,prefijo=''):
    return fila(e(pista)+' <span class="anagrama">'+e(letras_)+'</span> → '+e(prefijo)+' '.join(i(p) for p in partes),'data-anagrama="%s"'%e(letras_))
def paisaje(elementos,relieve='montaña',mar='',letras_=None):
    a={'relieve':relieve,'elementos':','.join(elementos)}
    if mar:a['mar']=mar
    if letras_:a['letras']=letras(letras_)
    if 'carretera' in elementos and 'agua' in elementos:assert 'puente' in elementos
    return dib('paisaje',**a)
def es_natural(elementos):return 'artificial' if any(ELEMENTO[x]=='artificial' for x in elementos) else 'natural'

# ---------- recuadros para repasar ----------
def repasa(cuerpo,abierto):
    c='<div class="repasa-cuerpo">\n'+cuerpo.strip()+'\n</div>'
    if abierto:return '<section class="repasa">\n<h2>📚 Antes de empezar, repasa</h2>\n'+c+'\n</section>\n'
    return '<details class="repasa">\n<summary>📚 ¿No te acuerdas? Toca aquí para repasar</summary>\n'+c+'\n</details>\n'

REPASA={1:'''
<h3>¿Qué es un paisaje?</h3>
<p>Un <b>paisaje</b> es una gran extensión de terreno que puede observarse desde un lugar determinado. Los paisajes cambian con el paso del tiempo por dos tipos de causas:</p>
<ul>
<li><b>Causas naturales</b>, provocadas por la naturaleza: terremotos, erupciones volcánicas, sequías prolongadas y erosión por viento, lluvia, hielo…</li>
<li><b>Causas artificiales</b>, provocadas por las personas: construir carreteras, vías de ferrocarril, puentes y edificios (pueblos y ciudades), instalar molinos eólicos y presas para obtener energía, y la deforestación (talar muchos árboles de los bosques).</li>
</ul>
<h3>Paisajes naturales y artificiales</h3>
<ul>
<li>Los paisajes <b>naturales</b> no han sido modificados por las personas.</li>
<li>Los paisajes <b>artificiales</b> han sido modificados por las personas.</li>
</ul>
<p>Para saber si un paisaje es natural o artificial, nos fijamos en los elementos que lo componen:</p>
<ul>
<li><b>Elementos naturales</b> (no los han creado las personas): la vegetación o flora, la fauna, el agua (ríos, mares, lagos…) y el relieve (montañas, valles…).</li>
<li><b>Elementos artificiales</b> (los han creado las personas): los edificios, las carreteras, los puentes, los túneles, las zonas de cultivo…</li>
</ul>
<h3>Paisajes de interior y de costa</h3>
<ul>
<li>Los paisajes <b>de interior</b> están lejos del mar. Su relieve puede ser <b>de montaña</b> (elevado) o <b>de llanura</b> (plano).</li>
<li>Los paisajes <b>de costa</b> están cerca del mar. En la <b>costa baja</b>, el terreno está al mismo nivel que el mar y se forman <b>playas</b>. En la <b>costa alta</b>, el terreno está elevado por encima del mar y se forman <b>acantilados</b>.</li>
</ul>
  <div class="costas" data-nombres="1"></div>
''',2:'''
<h3>¿Qué es el relieve?</h3>
<p>El <b>relieve</b> es el conjunto de las diferentes formas del terreno. Estas formas son diferentes si el paisaje es de costa o de interior.</p>
<h3>Relieve de costa</h3>
<ul>
<li><b>Cabo</b>: parte de tierra que se adentra en el mar.</li>
<li><b>Península</b>: superficie de tierra rodeada de agua por todas partes menos por una, llamada <b>istmo</b>.</li>
<li><b>Golfo</b>: gran entrada del agua en la tierra con forma de media luna.</li>
<li><b>Bahía</b>: forma similar al golfo, pero más pequeña.</li>
<li><b>Isla</b>: superficie de tierra rodeada de agua por todas partes.</li>
<li><b>Archipiélago</b>: conjunto de islas próximas entre sí.</li>
</ul>
  <div class="formas-costa" data-nombres="1"></div>
<h3>Relieve de interior: de montaña</h3>
<ul>
<li><b>Montaña</b>: gran elevación del terreno. Tiene tres partes: <b>cima</b>, <b>falda o ladera</b> y <b>pie</b>.</li>
<li><b>Sierra</b>: conjunto de montañas alineadas.</li>
<li><b>Cordillera</b>: conjunto de sierras alineadas.</li>
<li><b>Colina</b>: terreno elevado, de menor altura que la montaña y con forma redondeada.</li>
<li><b>Valle</b>: terreno más o menos llano situado entre montañas, por el que normalmente discurre un río.</li>
</ul>
  <div class="relieve" data-parte="montaña" data-nombres="1"></div>
<h3>Relieve de interior: de llanura</h3>
<ul>
<li><b>Llanura</b>: gran superficie plana de terreno.</li>
<li><b>Meseta</b>: extensión llana elevada.</li>
<li><b>Depresión</b>: llanura situada por debajo del terreno que la rodea.</li>
</ul>
  <div class="relieve" data-parte="llanura" data-nombres="1"></div>
''',3:'''
<h3>El relieve interior de España</h3>
<p>Está formado por una <b>meseta central</b>, <b>cuatro</b> sistemas montañosos que la bordean, <b>cinco</b> sistemas montañosos exteriores y <b>dos</b> depresiones.</p>
<h3>La Meseta</h3>
<ul>
<li>La mayor parte del territorio español forma parte de la <b>península ibérica</b>.</li>
<li>Gran parte de la Península está ocupada por la <b>meseta central</b> (en el mapa, la zona amarilla).</li>
<li>El <b>sistema Central</b> divide la Meseta en dos partes: <b>submeseta norte</b> y <b>submeseta sur</b>.</li>
<li>Dentro de la Meseta se encuentran también los <b>montes de Toledo</b>.</li>
</ul>
<h3>Sistemas que bordean la Meseta</h3>
<p>Los montes de León, la cordillera Cantábrica, el sistema Ibérico y Sierra Morena.</p>
<h3>Sistemas exteriores</h3>
<p>El macizo Galaico, los montes Vascos, los Pirineos (que separan la Península de Francia), la cordillera Costero-Catalana y los sistemas Béticos (formados por las cordilleras Subbética y Penibética).</p>
<h3>Depresiones</h3>
<p>Fuera de la Meseta están la depresión del Ebro y la depresión del Guadalquivir.</p>
  <div class="espana" data-numeros="1"></div>
'''}

# =====================================================================
# Punto 1 · ¿Qué entendemos por paisajes? (pp. 28-31)
# =====================================================================
P1={}
nat=['agua','vegetación','fauna']
art4=['agua','vegetación','carretera','puente','edificios','cultivo']
P1[1]=[
('paisaje','¿Qué es un paisaje? Elige la palabra que falta.',[
  fila('Un paisaje es una gran extensión de '+g('terreno',['agua','terreno','cielo'])+' que puede observarse desde un lugar determinado.'),
  fila('Los paisajes '+g('cambian',['cambian','no cambian'],False)+' con el paso del tiempo.')],
 'Un paisaje es un trozo grande de terreno que vemos desde un sitio. Y no se queda siempre igual: cambia con el paso del tiempo.'),
('paisaje','¿Qué tipo de causa es? Las causas naturales las provoca la naturaleza y las artificiales, las personas.',[
  causa('🌋 Una erupción volcánica','erupciones volcánicas'),
  causa('🛣️ Construir una carretera','carreteras'),
  causa('🏜️ Una sequía prolongada','sequías prolongadas'),
  causa('🪓 Talar muchos árboles del bosque (deforestación)','deforestación'),
  causa('🌬️ La erosión del viento','erosión')],
 'Los terremotos, las erupciones volcánicas, las sequías prolongadas y la erosión (por viento, lluvia o hielo) son causas naturales. Las carreteras, los edificios, las presas, los molinos eólicos o talar bosques son causas artificiales: las hacen las personas.'),
('elementos','Mira este paisaje.',[
  paisaje(nat),
  del_dibujo('¿Es un paisaje natural o artificial?','natural-artificial',es_natural(nat),NA),
  fila('¿Por qué? '+g('Porque no hay nada creado por las personas',['Porque no hay nada creado por las personas','Porque tiene montañas','Porque hay un animal']))],
 'Para saber si un paisaje es natural o artificial nos fijamos en sus elementos. Aquí solo hay montañas, un río, árboles y un animal: todo son elementos naturales, nadie lo ha modificado.'),
('elementos','Mira el dibujo. ¿Cada letra es un elemento natural o artificial?',[
  paisaje(art4,letras_={'A':'puente','B':'agua','C':'cultivo','D':'vegetación','E':'edificios'}),
  elemento_letra('A','puente'),elemento_letra('B','agua'),elemento_letra('C','cultivo'),elemento_letra('D','vegetación'),elemento_letra('E','edificios'),
  del_dibujo('Entonces, este paisaje es','natural-artificial',es_natural(art4),NA)],
 'El río (agua) y los árboles (vegetación) son elementos naturales. El puente, los edificios y las zonas de cultivo los han creado las personas: son artificiales. Como las personas han modificado este paisaje, es un paisaje artificial.'),
('elementos','Completa.',[
  fila('Los paisajes naturales son aquellos que '+g('no han sido modificados',['han sido modificados','no han sido modificados'],False)+' por las personas.'),
  fila('Los paisajes artificiales son aquellos que '+g('han sido modificados',['han sido modificados','no han sido modificados'],False)+' por las personas.')],
 'Natural: las personas no lo han cambiado. Artificial: las personas lo han cambiado (con edificios, carreteras, cultivos…).'),
('tipos-paisaje','¿Cerca o lejos del mar? Mira también el dibujo.',[
  fila('Los paisajes de interior están '+g('lejos del mar',['cerca del mar','lejos del mar'],False)),
  fila('Los paisajes de costa están '+g('cerca del mar',['cerca del mar','lejos del mar'],False)),
  paisaje(['vegetación','edificios','fauna'],relieve='llanura',mar='playa'),
  del_dibujo('El paisaje del dibujo es','interior-costa','de costa',['de interior','de costa'])],
 'Según lo cerca que estén del mar o del océano, los paisajes son de interior (lejos del mar) o de costa (cerca del mar). En el dibujo se ve el mar, así que es de costa.'),
('tipos-paisaje','Hay dos tipos de costa. Fíjate en las letras.',[
  dib('costas',letras='A=costa alta;B=costa baja'),
  letra_g('A','costa alta',['costa alta','costa baja']),letra_g('B','costa baja',['costa alta','costa baja']),
  fila('En la costa alta se forman '+g('acantilados',['playas','acantilados'],False)),
  fila('En la costa baja se forman '+g('playas',['playas','acantilados'],False))],
 'En la costa alta el terreno está elevado por encima del mar y se forman acantilados. En la costa baja el terreno está al mismo nivel que el mar y se forman playas.'),
('tipos-paisaje','Mira este paisaje.',[
  paisaje(['cultivo','edificios','vegetación'],relieve='llanura'),
  del_dibujo('¿Es de interior o de costa?','interior-costa','de interior',['de interior','de costa']),
  del_dibujo('Su relieve es','montana-llanura','de llanura',['de montaña','de llanura']),
  fila('El relieve de llanura es '+g('plano',['elevado','plano'],False))],
 'No se ve el mar: es un paisaje de interior. Los paisajes de interior tienen relieve de montaña (elevado) o de llanura (plano). Este es plano: relieve de llanura.'),
]
art2=['agua','vegetación','fauna','carretera','puente','edificios']
P1[2]=[
('paisaje','¿Causa natural o artificial?',[
  causa('🏚️ Un terremoto','terremotos'),
  causa('🏙️ Construir edificios hasta formar una ciudad','edificios'),
  causa('💨 Instalar molinos eólicos para obtener energía','molinos eólicos'),
  causa('🌧️ La erosión de la lluvia','erosión'),
  causa('🧱 Construir una presa','presas')],
 'Si lo provoca la naturaleza (un terremoto, la lluvia que desgasta las rocas…) es una causa natural. Si lo hacen las personas (edificios, molinos eólicos, presas…) es una causa artificial.'),
('paisaje','¿Qué causas humanas pueden modificar un paisaje? Elige en cada fila la causa humana.',[
  fila(g('construir una vía de ferrocarril',['un terremoto','construir una vía de ferrocarril','una sequía prolongada'])),
  fila(g('la deforestación',['una erupción volcánica','la erosión del hielo','la deforestación'])),
  fila('Los paisajes cambian con el paso del tiempo por dos tipos de causas: naturales y '+i('artificiales'))],
 'Las causas humanas son las artificiales: las vías de ferrocarril, las carreteras, los edificios, las presas o la deforestación (la tala masiva de árboles). Los terremotos, los volcanes, las sequías y la erosión son naturales.'),
('elementos','Mira el dibujo. ¿Cada letra es un elemento natural o artificial?',[
  paisaje(art2,relieve='llanura',mar='playa',letras_={'A':'fauna','B':'carretera','C':'agua','D':'edificios'}),
  elemento_letra('A','fauna'),elemento_letra('B','carretera'),elemento_letra('C','agua'),elemento_letra('D','edificios'),
  del_dibujo('Este paisaje es','natural-artificial',es_natural(art2),NA)],
 'El animal (fauna) y el agua son elementos naturales. La carretera y los edificios los han hecho las personas: son elementos artificiales. Por eso el paisaje es artificial.'),
('elementos','¿Elemento natural o artificial?',[
  elemento('Los túneles','túneles'),elemento('La fauna','fauna'),elemento('Los lagos','lagos'),
  elemento('Las zonas de cultivo','zonas de cultivo'),elemento('Los valles','valles'),elemento('Los edificios','edificios')],
 'Naturales: vegetación o flora, fauna, agua (ríos, mares, lagos…) y relieve (montañas, valles…). Artificiales, creados por las personas: edificios, carreteras, puentes, túneles y zonas de cultivo. ¡Ojo! Las zonas de cultivo son artificiales: las preparan las personas.'),
('elementos','Completa.',[
  fila('Para saber si un paisaje es natural o artificial, debemos fijarnos en los '+g('elementos',['colores','elementos','nombres'])+' que lo componen.'),
  fila('Un paisaje que no ha sido modificado por las personas es un paisaje '+i('natural')),
  fila('Un pueblo con casas y carreteras es un paisaje '+i('artificial'))],
 'Miramos sus elementos: si las personas lo han modificado (casas, carreteras…), el paisaje es artificial; si no, es natural.'),
('tipos-paisaje','Mira este paisaje.',[
  paisaje(['vegetación','fauna'],mar='acantilado'),
  del_dibujo('Es un paisaje','interior-costa','de costa',['de interior','de costa']),
  del_dibujo('Es una costa','costa-alta-baja','alta',['alta','baja'])],
 'Está junto al mar, así que es de costa. El terreno está elevado por encima del mar y forma un acantilado: es una costa alta.'),
('tipos-paisaje','Fíjate en las letras.',[
  dib('costas',letras='A=playa;B=acantilado'),
  letra_g('A','playa',['playa','acantilado']),letra_g('B','acantilado',['playa','acantilado']),
  fila('La costa alta está '+g('elevada por encima del mar',['al mismo nivel que el mar','elevada por encima del mar'],False)),
  fila('La costa baja está '+g('al mismo nivel que el mar',['al mismo nivel que el mar','elevada por encima del mar'],False))],
 'Playa: el terreno llega al mar a su mismo nivel (costa baja). Acantilado: el terreno se queda alto, por encima del mar (costa alta).'),
('tipos-paisaje','Mira este paisaje.',[
  paisaje(['túnel','carretera','vegetación','edificios']),
  del_dibujo('¿Es de interior o de costa?','interior-costa','de interior',['de interior','de costa']),
  del_dibujo('Su relieve es','montana-llanura','de montaña',['de montaña','de llanura']),
  fila('El relieve de montaña es '+g('elevado',['elevado','plano'],False))],
 'No hay mar: es de interior. Tiene montañas, así que su relieve es de montaña, que es elevado. (El de llanura es plano.)'),
]
todo=['agua','vegetación','fauna','carretera','puente','edificios','túnel','cultivo']
P1[3]=[
('paisaje','Escribe la palabra que falta.',[
  fila('Un paisaje es una gran extensión de '+i('terreno')+' que puede observarse desde un lugar determinado.'),
  fila('Los paisajes cambian con el paso del tiempo por dos tipos de causas: '+i('naturales')+' y artificiales.')],
 'Paisaje: gran extensión de terreno que puede observarse desde un lugar. Cambia por causas naturales (las provoca la naturaleza) y artificiales (las provocan las personas).'),
('paisaje','¿Causa natural o artificial?',[
  causa('🔥 Una erupción volcánica','erupciones volcánicas'),
  causa('🚂 Construir una vía de ferrocarril','vías de ferrocarril'),
  causa('🧊 La erosión del hielo','erosión'),
  causa('🌉 Construir un puente','puentes'),
  causa('🏜️ Una sequía prolongada','sequías prolongadas'),
  causa('🪓 La deforestación','deforestación')],
 'Naturales: terremotos, erupciones volcánicas, sequías prolongadas y erosión por viento, lluvia o hielo. Artificiales: carreteras, vías de ferrocarril, puentes, edificios, molinos eólicos, presas y deforestación.'),
('elementos','¿Cada letra es un elemento natural o artificial?',[
  paisaje(todo,letras_={'A':'túnel','B':'relieve','C':'cultivo','D':'fauna','E':'puente','F':'vegetación'}),
  elemento_letra('A','túnel'),elemento_letra('B','relieve'),elemento_letra('C','cultivo'),elemento_letra('D','fauna'),elemento_letra('E','puente'),elemento_letra('F','vegetación')],
 'Las montañas (relieve), los animales (fauna) y los árboles (vegetación) son naturales. El túnel, el puente y las zonas de cultivo los han hecho las personas: son artificiales.'),
('elementos','Los elementos naturales. Elige.',[
  fila('Los ríos, los mares y los lagos son '+g('agua',['agua','relieve','fauna'])),
  fila('Las montañas y los valles forman el '+g('relieve',['agua','relieve','fauna'])),
  fila('A la vegetación también se le llama '+g('flora',['flora','fauna','relieve']))],
 'Los elementos naturales son la vegetación o flora, la fauna, el agua (ríos, mares, lagos…) y el relieve (montañas, valles…).'),
('elementos','Mira este paisaje y contesta.',[
  paisaje(['vegetación','agua'],relieve='llanura',mar='playa'),
  del_dibujo('Es un paisaje','natural-artificial',es_natural(['vegetación','agua']),NA),
  del_dibujo('Es un paisaje','interior-costa','de costa',['de interior','de costa']),
  del_dibujo('La costa es','costa-alta-baja','baja',['alta','baja'])],
 'No hay nada hecho por las personas: es natural. Está junto al mar: es de costa. El terreno llega al mar a su mismo nivel y hay playa: es una costa baja.'),
('tipos-paisaje','Escribe interior o costa.',[
  fila('Los paisajes de '+i('interior')+' están lejos del mar.'),
  fila('Los paisajes de '+i('costa')+' están cerca del mar.')],
 'Interior: lejos del mar. Costa: cerca del mar.'),
('tipos-paisaje','Fíjate en las letras y escribe.',[
  dib('costas',letras='A=costa baja;B=costa alta'),
  letra_g('A','costa baja',['costa alta','costa baja']),letra_g('B','costa alta',['costa alta','costa baja']),
  fila('En la costa baja se forman '+i('playas')),
  fila('En la costa alta se forman '+i('acantilados'))],
 'Costa baja: el terreno está al mismo nivel que el mar y se forman playas. Costa alta: el terreno está elevado por encima del mar y se forman acantilados.'),
('tipos-paisaje','¿Es de costa o de interior?',[
  fila('Un acantilado sobre el mar '+g('de costa',['de costa','de interior'],False),'data-clase="lugar:acantilado"'),
  fila('Una llanura lejos del mar '+g('de interior',['de costa','de interior'],False),'data-clase="lugar:llanura"'),
  fila('Una playa '+g('de costa',['de costa','de interior'],False),'data-clase="lugar:playa"'),
  fila('Unas montañas lejos del mar '+g('de interior',['de costa','de interior'],False),'data-clase="lugar:montaña"')],
 'Acantilados y playas están en la costa. Las montañas y las llanuras lejos del mar son paisajes de interior.'),
]

# =====================================================================
# Punto 2 · ¿Qué diferencias hay entre los paisajes que están cerca y lejos del mar? (pp. 32-35)
# =====================================================================
FC=['cabo','península','golfo','bahía','isla','archipiélago']
FM=['montaña','colina','sierra','cordillera','valle']
PARTES=['cima','falda o ladera','pie']
P2={}
P2[1]=[
('relieve-costa','¿Qué es el relieve?',[
  fila('El relieve es el conjunto de las diferentes formas del '+g('terreno',['terreno','cielo','mar'])),
  fila('Las formas del relieve son diferentes si el paisaje es de costa o de '+g('interior',['interior','ciudad','montaña']))],
 'El relieve son las formas que tiene el terreno. Cerca del mar (costa) hay unas formas y lejos del mar (interior), otras.'),
('relieve-costa','Formas del relieve de costa. ¿Qué es cada letra?',[
  dib('formas-costa',letras='A=isla;B=archipiélago;C=cabo'),
  letra_g('A','isla',FC),letra_g('B','archipiélago',FC),letra_g('C','cabo',FC)],
 'Isla: tierra rodeada de agua por todas partes. Archipiélago: conjunto de islas próximas entre sí. Cabo: parte de tierra que se adentra en el mar.'),
('relieve-costa','El golfo y la bahía. Fíjate en las letras.',[
  dib('formas-costa',letras='A=golfo;B=bahía'),
  letra_g('A','golfo',FC),letra_g('B','bahía',FC),
  fila('La bahía es como el golfo, pero más '+g('pequeña',['grande','pequeña'],False))],
 'Golfo: gran entrada del agua en la tierra con forma de media luna. Bahía: una forma parecida al golfo, pero más pequeña.'),
('relieve-costa','La península y la isla.',[
  dib('formas-costa',letras='A=península;B=istmo'),
  letra_g('A','península',['isla','península','cabo']),
  letra_g('B','istmo',['istmo','golfo','cabo'],' se llama '),
  fila('Una isla está rodeada de agua por '+g('todas partes',['todas partes','todas partes menos por una'],False)),
  fila('Una península está rodeada de agua por '+g('todas partes menos por una',['todas partes','todas partes menos por una'],False))],
 'La península está rodeada de agua por todas partes menos por una, el istmo, que la une a la tierra. La isla está rodeada de agua por todas partes.'),
('relieve-interior','La montaña tiene tres partes. ¿Cuál es cada letra?',[
  dib('relieve',parte='montaña',letras='A=cima;B=falda o ladera;C=pie'),
  letra_g('A','cima',PARTES),letra_g('B','falda o ladera',PARTES),letra_g('C','pie',PARTES),
  fila('Una montaña es una gran '+g('elevación',['elevación','llanura'],False)+' del terreno.')],
 'Montaña: gran elevación del terreno. Arriba del todo está la cima; la parte inclinada es la falda o ladera, y abajo, donde empieza, el pie.'),
('relieve-interior','Relieve de montaña. ¿Qué es cada letra?',[
  dib('relieve',parte='montaña',letras='A=colina;B=valle;C=sierra'),
  letra_g('A','colina',FM),letra_g('B','valle',FM),letra_g('C','sierra',FM),
  fila('Una cordillera es un conjunto de '+g('sierras',['sierras','colinas','valles'])+' alineadas.')],
 'Colina: terreno elevado, más bajo que la montaña y redondeado. Valle: terreno más o menos llano entre montañas, por el que suele pasar un río. Sierra: montañas alineadas. Cordillera: sierras alineadas.'),
('relieve-interior','Relieve de llanura. ¿Qué es cada letra?',[
  dib('relieve',parte='llanura',letras='A=meseta;B=llanura;C=depresión'),
  letra_g('A','meseta',LLANURA),letra_g('B','llanura',LLANURA),letra_g('C','depresión',LLANURA)],
 'Llanura: gran superficie plana. Meseta: llanura elevada (está alta). Depresión: llanura más baja que el terreno que la rodea.'),
('relieve-costa','Clasifica estas formas del relieve: ¿son de costa o de interior?',[
  forma_lugar('península'),forma_lugar('cordillera'),forma_lugar('depresión'),forma_lugar('bahía'),forma_lugar('acantilado'),forma_lugar('colina')],
 'De costa: cabos, penínsulas, golfos, bahías, islas, archipiélagos (y acantilados y playas). De interior: montañas, sierras, cordilleras, colinas, valles, llanuras, mesetas y depresiones.'),
]
P2[2]=[
('relieve-costa','¿Qué forma de costa es?',[
  fila('Parte de tierra que se adentra en el mar: '+g('cabo',FC)),
  fila('Conjunto de islas próximas entre sí: '+g('archipiélago',FC)),
  fila('Gran entrada del agua en la tierra con forma de media luna: '+g('golfo',FC)),
  fila('Superficie de tierra rodeada de agua por todas partes: '+g('isla',FC))],
 'Cabo: tierra que entra en el mar. Archipiélago: muchas islas juntas. Golfo: el agua entra en la tierra con forma de media luna. Isla: tierra con agua por todas partes.'),
('relieve-costa','¿Qué es cada letra?',[
  dib('formas-costa',letras='A=cabo;B=istmo;C=archipiélago;D=golfo'),
  letra_g('A','cabo',FC+['istmo']),letra_g('B','istmo',FC+['istmo']),letra_g('C','archipiélago',FC+['istmo']),letra_g('D','golfo',FC+['istmo'])],
 'El cabo es la punta de tierra que entra en el mar. El istmo es la parte que une la península con la tierra. El archipiélago es un grupo de islas. El golfo es la gran entrada de agua con forma de media luna.'),
('relieve-costa','¿Península o isla? ¿Golfo o bahía?',[
  fila('Superficie de tierra rodeada de agua por todas partes menos por una: '+g('península',['isla','península'],False)),
  fila('Forma similar al golfo, pero más pequeña: '+g('bahía',['golfo','bahía'],False)),
  fila('La parte por donde la península no está rodeada de agua se llama '+g('istmo',['istmo','cabo','bahía']))],
 'La península está rodeada de agua menos por el istmo. La isla, por todas partes. La bahía se parece al golfo, pero es más pequeña.',SIN_DIBUJO),
('relieve-interior','¿Qué forma del relieve de montaña es?',[
  fila('Conjunto de montañas alineadas: '+g('sierra',FM)),
  fila('Conjunto de sierras alineadas: '+g('cordillera',FM)),
  fila('Terreno elevado, de menor altura que la montaña y con forma redondeada: '+g('colina',FM)),
  fila('Terreno más o menos llano situado entre montañas, por el que normalmente discurre un río: '+g('valle',FM))],
 'Varias montañas en fila forman una sierra; varias sierras en fila, una cordillera. La colina es más baja que la montaña y redondeada. El valle está entre montañas y suele tener un río.',SIN_DIBUJO),
('relieve-interior','¿Qué forma del relieve de llanura es?',[
  fila('Gran superficie plana de terreno: '+g('llanura',LLANURA)),
  fila('Extensión llana elevada: '+g('meseta',LLANURA)),
  fila('Llanura situada por debajo del terreno que la rodea: '+g('depresión',LLANURA))],
 'Las tres son planas. La llanura es una gran superficie plana; la meseta es una llanura alta (elevada); la depresión es una llanura más baja que lo que tiene alrededor.'),
('relieve-interior','La montaña y la colina. ¿Qué es cada letra?',[
  dib('relieve',parte='montaña',letras='A=pie;B=cima;C=falda o ladera;D=colina'),
  letra_g('A','pie',PARTES+['colina']),letra_g('B','cima',PARTES+['colina']),letra_g('C','falda o ladera',PARTES+['colina']),letra_g('D','colina',PARTES+['colina'])],
 'Las partes de la montaña son cima (arriba), falda o ladera (la cuesta) y pie (abajo). La colina es más baja que la montaña y tiene forma redondeada.'),
('relieve-interior','¿Relieve de montaña o de llanura?',[
  forma_tipo('meseta'),forma_tipo('valle'),forma_tipo('colina'),forma_tipo('depresión'),forma_tipo('sierra'),forma_tipo('llanura')],
 'Relieve de montaña: colinas, montañas, sierras, cordilleras y valles. Relieve de llanura: llanuras, mesetas y depresiones.',SIN_DIBUJO),
('relieve-costa','Clasifica: ¿de costa o de interior?',[
  forma_lugar('valle'),forma_lugar('archipiélago'),forma_lugar('golfo'),forma_lugar('meseta'),forma_lugar('cabo'),forma_lugar('isla')],
 'Si tiene que ver con el mar (cabo, golfo, isla, archipiélago…) es de costa. Valles y mesetas están lejos del mar: son de interior.'),
]
P2[3]=[
('relieve-costa','Escribe la palabra que falta.',[
  fila('El relieve es el conjunto de las diferentes formas del '+i('terreno')),
  fila('Una península está rodeada de agua por todas partes menos por una, llamada '+i('istmo'))],
 'Relieve: conjunto de las diferentes formas del terreno. Península: rodeada de agua por todas partes menos por una, el istmo.'),
('relieve-costa','Escribe el nombre de cada forma del relieve de costa.',[
  dib('formas-costa',letras='A=bahía;B=isla;C=cabo;D=península;E=golfo;F=archipiélago'),
  fila(L('A')+' '+i('bahía')),fila(L('B')+' '+i('isla')),fila(L('C')+' '+i('cabo')),fila(L('D')+' '+i('península')),fila(L('E')+' '+i('golfo')),fila(L('F')+' '+i('archipiélago'))],
 'Recuerda: el golfo es grande y con forma de media luna; la bahía, parecida pero más pequeña. Isla: una; archipiélago: muchas islas juntas. Cabo: punta de tierra en el mar. Península: tierra unida por el istmo.'),
('relieve-costa','¿Qué forma es? Escríbela.',[
  fila('Conjunto de islas próximas entre sí: '+i('archipiélago')),
  fila('Gran entrada del agua en la tierra con forma de media luna: '+i('golfo')),
  fila('Parte de tierra que se adentra en el mar: '+i('cabo'))],
 'Archipiélago: islas juntas. Golfo: gran entrada de agua con forma de media luna. Cabo: tierra que se adentra en el mar.'),
('relieve-interior','Escribe el nombre de cada letra.',[
  dib('relieve',parte='montaña',letras='A=cima;B=pie;C=valle;D=colina'),
  fila(L('A')+' '+i('cima')),fila(L('B')+' '+i('pie')),fila(L('C')+' '+i('valle')),fila(L('D')+' '+i('colina'))],
 'La cima es lo más alto de la montaña y el pie, donde empieza. El valle es el terreno llano entre montañas con un río. La colina es baja y redondeada.'),
('relieve-interior','Escribe el nombre de cada letra.',[
  dib('relieve',parte='llanura',letras='A=depresión;B=meseta;C=llanura'),
  fila(L('A')+' '+i('depresión')),fila(L('B')+' '+i('meseta')),fila(L('C')+' '+i('llanura'))],
 'Meseta: llanura elevada. Depresión: llanura por debajo del terreno que la rodea. Llanura: gran superficie plana.'),
('relieve-interior','¿Sierra o cordillera?',[
  fila('Conjunto de sierras alineadas: '+g('cordillera',['sierra','cordillera'],False)),
  fila('Conjunto de montañas alineadas: '+g('sierra',['sierra','cordillera'],False)),
  fila('La montaña tiene tres partes: la cima, la falda o ladera y el '+i('pie'))],
 'Montañas en fila → sierra. Sierras en fila → cordillera. Partes de la montaña: cima, falda o ladera y pie.'),
('relieve-interior','¿Qué diferencia hay entre el relieve de costa y el de interior? Completa.',[
  fila('Los cabos, las penínsulas, los golfos, las bahías, las islas y los archipiélagos son formas del relieve de '+g('costa',['costa','interior'],False)),
  fila('Las colinas, las montañas, las sierras, las cordilleras y los valles son formas del relieve de '+g('montaña',['montaña','llanura'],False)),
  fila('Las llanuras, las mesetas y las depresiones son formas del relieve de '+g('llanura',['montaña','llanura'],False))],
 'En la costa el relieve tiene formas con el mar (cabos, golfos, islas…). En el interior, el relieve puede ser de montaña (colinas, montañas, sierras, cordilleras, valles) o de llanura (llanuras, mesetas, depresiones).'),
('relieve-costa','Clasifica: ¿de costa o de interior?',[
  forma_lugar('acantilado'),forma_lugar('sierra'),forma_lugar('península'),forma_lugar('depresión'),forma_lugar('bahía'),forma_lugar('meseta')],
 'Acantilados, penínsulas y bahías están en la costa. Sierras, depresiones y mesetas son relieve de interior.'),
]

# =====================================================================
# Punto 3 · ¿Cómo son los paisajes en el interior de España? (pp. 36-37)
# =====================================================================
BORDEAN=['montes de León','cordillera Cantábrica','sistema Ibérico','Sierra Morena']
EXT=['macizo Galaico','montes Vascos','Pirineos','cordillera Costero-Catalana','sistemas Béticos']
def esp(d):return dib('espana',letras=letras(d))
P3={}
P3[1]=[
('relieve-espana','¿Cómo es el relieve interior de España? Elige el número.',[
  fila('Una meseta central y '+g('cuatro',['dos','cuatro','cinco'],False)+' sistemas montañosos que la bordean.'),
  fila(g('Cinco',['Dos','Cuatro','Cinco'],False)+' sistemas montañosos exteriores.'),
  fila('Y '+g('dos',['dos','cuatro','cinco'],False)+' depresiones.')],
 'El relieve interior de España tiene una meseta central, cuatro sistemas montañosos que la bordean, cinco sistemas montañosos exteriores y dos depresiones.'),
('relieve-espana','La Meseta. Elige.',[
  fila('Gran parte de la península ibérica está ocupada por la '+g('meseta central',['meseta central','depresión del Ebro'],False)),
  fila('El sistema Central divide la Meseta en submeseta norte y submeseta '+g('sur',['sur','este'],False)),
  fila('Dentro de la Meseta están también los '+g('montes de Toledo',['montes de Toledo','montes Vascos','montes de León']))],
 'La meseta central ocupa gran parte de la Península. El sistema Central la divide en submeseta norte y submeseta sur. Dentro de la Meseta están también los montes de Toledo.'),
('relieve-espana','Los cuatro sistemas que bordean la Meseta. ¿Cuál es cada letra?',[
  esp({'A':'cordillera Cantábrica','B':'sistema Ibérico','C':'Sierra Morena','D':'montes de León'}),
  *[letra_g(k,v,BORDEAN,' ') for k,v in [('A','cordillera Cantábrica'),('B','sistema Ibérico'),('C','Sierra Morena'),('D','montes de León')]]],
 'Bordean la Meseta: la cordillera Cantábrica por el norte, el sistema Ibérico por el este, Sierra Morena por el sur y los montes de León por el noroeste.'),
('relieve-espana','Los sistemas exteriores (fuera de la Meseta). ¿Cuál es cada letra?',[
  esp({'A':'Pirineos','B':'macizo Galaico','C':'sistemas Béticos','D':'cordillera Costero-Catalana','E':'montes Vascos'}),
  *[letra_g(k,v,EXT,' ') for k,v in [('A','Pirineos'),('B','macizo Galaico'),('C','sistemas Béticos'),('D','cordillera Costero-Catalana'),('E','montes Vascos')]]],
 'Los cinco sistemas exteriores son el macizo Galaico, los montes Vascos, los Pirineos, la cordillera Costero-Catalana y los sistemas Béticos.'),
('relieve-espana','Dentro de la Meseta. ¿Qué es cada letra?',[
  esp({'A':'sistema Central','B':'montes de Toledo','C':'submeseta norte','D':'submeseta sur'}),
  *[letra_g(k,v,['sistema Central','montes de Toledo','submeseta norte','submeseta sur'],' ') for k,v in [('A','sistema Central'),('B','montes de Toledo'),('C','submeseta norte'),('D','submeseta sur')]]],
 'El sistema Central cruza la Meseta y la divide: al norte queda la submeseta norte y al sur, la submeseta sur, donde están los montes de Toledo.'),
('relieve-espana','¿Bordea la Meseta, está dentro o es exterior?',[
  grupo('Sierra Morena'),grupo('Pirineos'),grupo('sistema Central'),grupo('cordillera Cantábrica'),grupo('macizo Galaico'),grupo('montes de Toledo')],
 'Bordean: montes de León, cordillera Cantábrica, sistema Ibérico y Sierra Morena. Dentro: sistema Central y montes de Toledo. Exteriores: macizo Galaico, montes Vascos, Pirineos, cordillera Costero-Catalana y sistemas Béticos.'),
('relieve-espana','Las dos depresiones. Fíjate en las letras.',[
  esp({'A':'depresión del Ebro','B':'depresión del Guadalquivir'}),
  letra_g('A','depresión del Ebro',['depresión del Ebro','depresión del Guadalquivir'],' '),
  letra_g('B','depresión del Guadalquivir',['depresión del Ebro','depresión del Guadalquivir'],' '),
  fila('La depresión del Guadalquivir está entre Sierra Morena y los '+g('sistemas Béticos',['sistemas Béticos','Pirineos','montes Vascos']),'data-entre="depresión del Guadalquivir"'),
  fila('La depresión del Ebro está entre los Pirineos y el '+g('sistema Ibérico',['sistema Ibérico','sistema Central','macizo Galaico']),'data-entre="depresión del Ebro"')],
 'Fuera de la Meseta hay dos depresiones: la del Ebro, entre los Pirineos y el sistema Ibérico, y la del Guadalquivir, entre Sierra Morena y los sistemas Béticos.'),
('relieve-espana','Más sistemas exteriores. Elige.',[
  fila('Los Pirineos separan la Península de '+g('Francia',['Francia','Portugal','África'])),
  fila('Los sistemas Béticos están formados por las cordilleras Subbética y '+g('Penibética',['Penibética','Cantábrica'],False))],
 'Los Pirineos están en el norte y hacen de frontera con Francia. Los sistemas Béticos, en el sur, están formados por dos cordilleras: la Subbética y la Penibética.'),
]
P3[2]=[
('relieve-espana','Adivina la forma del relieve. Pon en orden cada palabra.',[
  anagrama('Separan España de Francia:','NEPIOSRI',['Pirineos']),
  anagrama('Sistema que divide la meseta central en dos partes:','TEMASIS TRALCEN',['sistema','Central']),
  anagrama('Sistema montañoso que bordea por el sur la Meseta:','ERRASI NAREMO',['Sierra','Morena'])],
 'Los Pirineos separan España de Francia. El sistema Central divide la Meseta en dos. Sierra Morena bordea la Meseta por el sur.'),
('relieve-espana','¿Es un sistema montañoso exterior a la Meseta?',[
  *[fila(e(s[0].upper()+s[1:])+' '+g('Sí' if GRUPO[s]=='exterior' else 'No',['Sí','No'],False),'data-clase="exterior:%s"'%s)
    for s in ['macizo Galaico','sistema Ibérico','montes Vascos','Sierra Morena','cordillera Costero-Catalana','Pirineos']]],
 'Exteriores (fuera de la Meseta): macizo Galaico, montes Vascos, Pirineos, cordillera Costero-Catalana y sistemas Béticos. El sistema Ibérico y Sierra Morena bordean la Meseta.'),
('relieve-espana','¿Qué es cada letra?',[
  esp({'A':'montes Vascos','B':'depresión del Ebro','C':'sistema Central','D':'Sierra Morena','E':'macizo Galaico'}),
  *[letra_g(k,v,['montes Vascos','depresión del Ebro','sistema Central','Sierra Morena','macizo Galaico'],' ') for k,v in [('A','montes Vascos'),('B','depresión del Ebro'),('C','sistema Central'),('D','Sierra Morena'),('E','macizo Galaico')]]],
 'Los montes Vascos están en el norte, entre la cordillera Cantábrica y los Pirineos. El macizo Galaico, en el noroeste. El sistema Central cruza la Meseta. Sierra Morena la bordea por el sur. La depresión del Ebro está en el noreste.'),
('relieve-espana','Mira las letras y completa con norte, sur, este u oeste.',[
  esp({'A':'cordillera Cantábrica','B':'Sierra Morena','C':'sistema Ibérico'}),
  dir_fila('cordillera Cantábrica','Meseta','La cordillera Cantábrica (A) está al @ de la Meseta.'),
  dir_fila('Sierra Morena','Meseta','Sierra Morena (B) está al @ de la Meseta.'),
  dir_fila('sistema Ibérico','Meseta','El sistema Ibérico (C) está al @ de la Meseta.')],
 'La Meseta está en el centro. La cordillera Cantábrica la bordea por el norte, Sierra Morena por el sur y el sistema Ibérico por el este.'),
('relieve-espana','Analiza las letras: ¿entre qué sistemas está cada depresión?',[
  esp({'A':'depresión del Ebro','B':'depresión del Guadalquivir'}),
  fila('La depresión del Ebro (A) está entre los Pirineos y el '+g('sistema Ibérico',['sistema Ibérico','sistema Central','montes de León']),'data-entre="depresión del Ebro"'),
  fila('La depresión del Guadalquivir (B) está entre '+g('Sierra Morena',['Sierra Morena','montes de Toledo','cordillera Cantábrica'])+' y los sistemas Béticos.','data-entre="depresión del Guadalquivir"')],
 'La depresión del Ebro está entre los Pirineos (al norte) y el sistema Ibérico. La del Guadalquivir está entre Sierra Morena (al norte) y los sistemas Béticos (al sur).'),
('relieve-espana','Una ardilla quiere viajar por el norte de España, desde el macizo Galaico hasta los Pirineos. ¿En qué orden pasa?',[
  fila('1.º El macizo Galaico'),
  fila('2.º '+g('cordillera Cantábrica',['cordillera Cantábrica','montes Vascos'],False),'data-ruta="macizo Galaico|cordillera Cantábrica|montes Vascos|Pirineos" data-paso="2"'),
  fila('3.º '+g('montes Vascos',['cordillera Cantábrica','montes Vascos'],False),'data-ruta="macizo Galaico|cordillera Cantábrica|montes Vascos|Pirineos" data-paso="3"'),
  fila('4.º Los Pirineos')],
 'Yendo de oeste a este por el norte: macizo Galaico, cordillera Cantábrica, montes Vascos y, por último, los Pirineos.'),
('relieve-espana','¿Bordea la Meseta, está dentro o es exterior?',[
  grupo('montes de León'),grupo('montes Vascos'),grupo('sistema Ibérico'),grupo('montes de Toledo'),grupo('sistemas Béticos'),grupo('sistema Central')],
 'Bordean la Meseta: montes de León, cordillera Cantábrica, sistema Ibérico y Sierra Morena. Dentro: sistema Central y montes de Toledo. Los demás son exteriores.'),
('relieve-espana','Escribe los números.',[
  fila('El relieve interior de España está formado por una meseta central, '+i('4',True)+' sistemas montañosos que la bordean, '+i('5',True)+' sistemas montañosos exteriores y '+i('2',True)+' depresiones.')],
 'Una meseta central, 4 sistemas que la bordean (montes de León, cordillera Cantábrica, sistema Ibérico, Sierra Morena), 5 exteriores (macizo Galaico, montes Vascos, Pirineos, cordillera Costero-Catalana, sistemas Béticos) y 2 depresiones (Ebro y Guadalquivir).'),
]
P3[3]=[
('relieve-espana','Los sistemas que bordean la Meseta. Escribe lo que falta.',[
  esp({'A':'cordillera Cantábrica','B':'sistema Ibérico','C':'Sierra Morena','D':'montes de León'}),
  fila(L('A')+' cordillera '+i('Cantábrica')),fila(L('B')+' sistema '+i('Ibérico')),fila(L('C')+' Sierra '+i('Morena')),fila(L('D')+' montes de '+i('León'))],
 'Cordillera Cantábrica (norte), sistema Ibérico (este), Sierra Morena (sur) y montes de León (noroeste).'),
('relieve-espana','Sistemas exteriores. Escribe lo que falta.',[
  esp({'A':'Pirineos','B':'macizo Galaico','C':'montes Vascos','D':'sistemas Béticos'}),
  fila(L('A')+' '+i('Pirineos')),fila(L('B')+' macizo '+i('Galaico')),fila(L('C')+' montes '+i('Vascos')),fila(L('D')+' sistemas '+i('Béticos'))],
 'Los Pirineos (noreste, frontera con Francia), el macizo Galaico (noroeste), los montes Vascos (norte) y los sistemas Béticos (sur).'),
('relieve-espana','Escribe lo que falta.',[
  esp({'A':'sistema Central','B':'montes de Toledo','C':'depresión del Guadalquivir','D':'depresión del Ebro'}),
  fila(L('A')+' sistema '+i('Central')),fila(L('B')+' montes de '+i('Toledo')),fila(L('C')+' depresión del '+i('Guadalquivir')),fila(L('D')+' depresión del '+i('Ebro'))],
 'El sistema Central y los montes de Toledo están dentro de la Meseta. Las depresiones del Ebro y del Guadalquivir están fuera.'),
('relieve-espana','Adivina la forma del relieve. Pon en orden cada palabra.',[
  anagrama('Sistema exterior del noroeste: macizo','LAGOCIA',['Galaico']),
  anagrama('Depresión entre Sierra Morena y los sistemas Béticos: depresión del','QUIVALGUADIR',['Guadalquivir']),
  anagrama('Bordea la Meseta por el norte: cordillera','CRANTÁBICA',['Cantábrica'])],
 'Macizo Galaico (noroeste), depresión del Guadalquivir (sur, entre Sierra Morena y los sistemas Béticos) y cordillera Cantábrica (norte).'),
('relieve-espana','Mira las letras y completa con norte, sur, este u oeste.',[
  esp({'A':'Sierra Morena','B':'cordillera Costero-Catalana','C':'montes de Toledo','D':'montes Vascos'}),
  dir_fila('Sierra Morena','Meseta','Sierra Morena (A) está al @ de la Meseta.'),
  dir_fila('cordillera Costero-Catalana','Meseta','La cordillera Costero-Catalana (B) está al @ de la Meseta.'),
  dir_fila('montes de Toledo','sistema Central','Los montes de Toledo (C) están al @ del sistema Central.'),
  dir_fila('montes Vascos','Pirineos','Los montes Vascos (D) están al @ de los Pirineos.')],
 'Sierra Morena está al sur de la Meseta y la cordillera Costero-Catalana, al este, junto al mar Mediterráneo. Los montes de Toledo están en la submeseta sur, al sur del sistema Central. Los montes Vascos quedan al oeste de los Pirineos.'),
('relieve-espana','¿Bordea la Meseta, está dentro o es exterior?',[
  grupo('Pirineos'),grupo('Sierra Morena'),grupo('montes de Toledo'),grupo('cordillera Costero-Catalana'),grupo('montes de León'),grupo('sistema Central')],
 'Recuerda: 4 bordean (montes de León, cordillera Cantábrica, sistema Ibérico, Sierra Morena), 2 están dentro (sistema Central, montes de Toledo) y 5 son exteriores.'),
('relieve-espana','Escribe lo que falta.',[
  fila('El sistema Central divide la Meseta en dos partes: submeseta '+i('norte')+' y submeseta '+i('sur')),
  fila('Los Pirineos separan la Península de '+i('Francia'))],
 'El sistema Central parte la Meseta en submeseta norte y submeseta sur. Los Pirineos separan la Península de Francia.'),
('relieve-espana','Las depresiones y los sistemas Béticos.',[
  fila('Fuera de la Meseta hay '+i('2',True)+' depresiones: la del Ebro y la del '+i('Guadalquivir')),
  fila('Los sistemas Béticos están formados por las cordilleras '+g('Subbética y Penibética',['Subbética y Penibética','Cantábrica y Costero-Catalana'],False))],
 'Las dos depresiones son la del Ebro y la del Guadalquivir. Los sistemas Béticos están formados por las cordilleras Subbética y Penibética.'),
]

# ---------- páginas ----------
EJ=[(1,1,P1[1],'Aprende'),(2,1,P1[2],'Practica'),(3,1,P1[3],'¿Lo sabes?'),
    (4,2,P2[1],'Aprende'),(5,2,P2[2],'Practica'),(6,2,P2[3],'¿Lo sabes?'),
    (7,3,P3[1],'Aprende'),(8,3,P3[2],'Practica'),(9,3,P3[3],'¿Lo sabes?')]
NOMBRE_PUNTO={1:'Los paisajes',2:'El relieve de costa y de interior',3:'El relieve de España'}
CORTO={1:'Paisajes',2:'Relieve',3:'España'}
def pagina(num,punto,preguntas,fase):
    rep=''
    if fase=='Aprende':rep=repasa(REPASA[punto],True)
    elif fase=='Practica':rep=repasa(REPASA[punto],False)
    formato={'Aprende':'Lee el recuadro amarillo y luego contesta','Practica':'Si no te acuerdas, abre el recuadro amarillo','¿Lo sabes?':'Ahora sin ayuda: ¡demuestra lo que sabes!'}[fase]
    cuerpo=''.join(preg(k+1,q) for k,q in enumerate(preguntas))
    titulo='%s %d · %s'%(CORTO[punto],(num-1)%3+1,fase)
    return f'''<!DOCTYPE html>
<html lang="es" style="--materia:#3aa655;--materia-borde:#3aa655">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(titulo)} · Ciencias Sociales · Ejercicios de Noa</title>
<link rel="manifest" href="../../../manifest.json">
<meta name="theme-color" content="#3aa655">
<link rel="stylesheet" href="../../../comun/examen.css?v={V}">
</head>
<body>
<header>
  <nav class="migas"><a href="../../../">Inicio</a> › <a href="../../">Ciencias Sociales</a> › <a href="../">Unidad 2</a> › <span>{e(titulo)}</span></nav>
  <h1>{e(titulo)}</h1>
  <p>Unidad 2 · {e(NOMBRE_PUNTO[punto])}</p>
  <p class="formato">{e(formato)}</p>
</header>
<main>

{rep}
{cuerpo}
<button class="principal" id="corregir">¡He terminado!</button>

</main>
<script src="../../../sync.js?v={V}"></script>
<script src="../../dibujos.js?v={V}"></script>
<script src="../../../comun/examen.js?v={V}"></script>
<script src="../../../sw-registro.js"></script>
</body>
</html>
'''

if __name__=='__main__':
    for num,punto,P,fase in EJ:
        assert len(P)==8,(num,len(P))
        d=os.path.join(RAIZ,'examen%d'%num);os.makedirs(d,exist_ok=True)
        open(os.path.join(d,'index.html'),'w').write(pagina(num,punto,P,fase))
    print('ok')
