"""Genera los 4 ejercicios de Lengua, tema 3 (pp. 67-89): describir lugares, el verbo (pasado, presente y futuro),
sinónimos y antónimos, ca-co-cu/que-qui y za-zo-zu/ce-ci, y el cómic.
Qué se pregunta: lo que piden aprender «En resumen» (pp. 71, 77, 89), «Repasamos» (pp. 78-79), «Nuestro reto» (pp. 69, 76, 87-88)
y el «Laboratorio ortográfico» (pp. 80-81). Se practica con lugares, verbos, palabras y cómics nuevos (no con los de las lecturas).
Las formas de los verbos, los tiempos y las posiciones se calculan aquí; tests/lengua.js los recalcula con sus propias reglas.
Uso: python3 herramientas/generar-lengua-tema3.py"""
import os, html, json, hashlib
AQUI=os.path.dirname(os.path.abspath(__file__))
V=json.load(open(os.path.join(AQUI,'version.json')))['version']
TEMA='tema3-lugares-verbos-comic'
RAIZ=os.path.join(AQUI,'..','lengua',TEMA)

PARTES_LUGAR=['Dónde está','Cómo es','Qué hay o qué tiene','Por qué te gusta','Cómo está conservado']
POS=['encima','debajo','a la izquierda','a la derecha']
T=['pasado','presente','futuro']
SA=['sinónimos','antónimos']
ELEM=['viñeta','cuadro de texto','bocadillo de diálogo','bocadillo de pensamiento']
PARTES_COMIC=['Inicio','Nudo','Desenlace']
FIJAS=[PARTES_LUGAR,POS,T,SA,ELEM,PARTES_COMIC,['cuadro de texto','bocadillo de diálogo','bocadillo de pensamiento'],['c','qu'],['z','c'],['sonido k','sonido z']]

# ---------- reglas (del libro) ----------
PRON=['yo','tú','él','ella','nosotros','vosotros','ellos','ellas']
TERM={'presente':{'ar':['o','as','a','a','amos','áis','an','an'],'er':['o','es','e','e','emos','éis','en','en'],'ir':['o','es','e','e','imos','ís','en','en']},
      'pasado':{'ar':['é','aste','ó','ó','amos','asteis','aron','aron'],'er':['í','iste','ió','ió','imos','isteis','ieron','ieron'],'ir':['í','iste','ió','ió','imos','isteis','ieron','ieron']}}
FUT=['é','ás','á','á','emos','éis','án','án']
def forma(inf,pron,tiempo):
    k=PRON.index(pron)
    if tiempo=='futuro':return inf+FUT[k]
    return inf[:-2]+TERM[tiempo][inf[-2:]][k]
def tiempos_de(f,inf):
    return sorted({t for t in T for p in PRON if forma(inf,p,t)==f})
def tiempo_de(f,inf):
    ts=tiempos_de(f,inf);assert len(ts)==1,(f,inf,ts);return ts[0]
EXPR={'pasado':['hace un año','ayer','el verano pasado','la semana pasada','hace una hora'],
      'presente':['ahora','en este momento','actualmente','en este instante'],
      'futuro':['en unos años','dentro de una semana','mañana','el próximo año','más tarde']}
def tiempo_expr(e):return next(t for t in EXPR if e in EXPR[t])
def posicion(cosas,a,b):
    (fa,ca),(fb,cb)=cosas[a],cosas[b]
    if ca==cb and fa==fb-1:return 'encima'
    if ca==cb and fa==fb+1:return 'debajo'
    if fa==fb and ca==cb-1:return 'a la izquierda'
    if fa==fb and ca==cb+1:return 'a la derecha'
    raise AssertionError((a,b))
def orto(sonido,despues):
    v=despues[0]
    if sonido=='k':return 'qu' if v in 'ei' else 'c'
    return 'c' if v in 'ei' else 'z'

# ---------- HTML ----------
def baraja(r,ops):
    if ops in FIJAS or len(ops)<=2:return ops
    clave='|'.join(sorted(ops))
    return sorted(ops,key=lambda o:hashlib.md5((clave+'#'+o).encode()).hexdigest())
def g(r,ops):
    assert r in ops,(r,ops)
    return '<span class="grupo" data-r="%s">%s</span>'%(html.escape(r),''.join('<span class="opcion">%s</span>'%html.escape(o) for o in baraja(r,ops)))
def i(r,num=False):return '<input type="text"%s data-r="%s">'%(' inputmode="numeric"' if num else '',html.escape(r))
def fila(t,attrs=''):return '  <div class="fila"%s>%s</div>'%((' '+attrs) if attrs else '',t)
def e(t):return html.escape(t)
def b(x):return '<b>%s</b>'%e(x)
def preg(n,q):
    tipo,titulo,cuerpo,explica=q
    return ('<div class="pregunta" data-tipo="%s">\n  <h2><span class="num">%d</span>%s</h2>\n%s\n  <p class="explica">💡 %s</p>\n</div>\n'
            %(tipo,n,titulo,'\n'.join(cuerpo),e(explica)))

def lugar(frase,parte):return fila('<span class="frase">«'+e(frase)+'»</span> '+g(parte,PARTES_LUGAR),'data-lugar="%s"'%e(frase))
def escena(cosas,filas=3,cols=4):
    return '  <div class="escena" data-filas="%d" data-cols="%d" data-cosas="%s"></div>'%(filas,cols,';'.join('%d,%d,%s'%(f,c,n) for n,(f,c) in cosas.items()))
def art(n):return {'pájaro':'el','casa':'la','conejo':'el','árbol':'el','roca':'la','flor':'la','nube':'la','seta':'la','zorro':'el','sol':'el','barca':'la','pez':'el','tortuga':'la','silla':'el','perro':'el','mariposa':'la'}[n]
def pos(cosas,a,bb):
    de='del' if art(bb)=='el' else 'de la'
    return fila(e((art(a)+' '+a).capitalize())+' está '+g(posicion(cosas,a,bb),POS)+' '+de+' '+e(bb)+'.','data-posicion="%s|%s"'%(a,bb))
def tiempo(f,inf,texto=None):return fila((texto or b(f))+' '+g(tiempo_de(f,inf),T),'data-tiempo="%s|%s"'%(f,inf))
def expresion(x):return fila(b(x)+' '+g(tiempo_expr(x),T),'data-expresion="%s"'%x)
def frase_tiempo(antes,despues,inf,pron,expr):
    t=tiempo_expr(expr);ops=[forma(inf,pron,x) for x in T];r=forma(inf,pron,t)
    return fila(e(antes)+' '+g(r,ops)+' '+e(despues),'data-frase-tiempo="%s|%s"'%(inf,expr))
CUANDO={'pasado':'Ayer','futuro':'Mañana','presente':'Ahora'}
def conjuga(pron,inf,tiempo_,resto):
    # la palabra de tiempo (ayer / mañana) deja claro qué forma va, como en «En resumen» (p. 77): Ayer caminé. Mañana caminaré.
    return fila(e(CUANDO[tiempo_])+', '+e(pron)+' '+i(forma(inf,pron,tiempo_))+' '+e(resto)+'. ('+b(inf)+', en '+e(tiempo_)+')','data-conjuga-t="%s|%s|%s"'%(inf,pron,tiempo_))
def intruso(trio):
    ts=[tiempo_de(f,inf) for f,inf in trio];r=[f for (f,inf),t in zip(trio,ts) if ts.count(t)==1];assert len(r)==1,trio
    return fila(g(r[0],[f for f,_ in trio]),'data-intruso="%s"'%';'.join('%s|%s'%x for x in trio))
SIN={'pelo':'cabello','ganador':'campeón','contento':'feliz','fácil':'sencillo','altas':'elevadas','cristalinas':'transparentes','rápido':'veloz','bonito':'precioso','empezar':'comenzar','alegre':'contento'}
ANT={'frío':'calor','cerca':'lejos','feliz':'triste','rápido':'despacio','fácil':'difícil','abundantes':'escasas','precioso':'horrible','alto':'bajo','luminoso':'oscuro','húmedo':'seco','abrir':'cerrar','encima':'debajo'}
def par(a,bb):
    r='sinónimos' if SIN.get(a)==bb or SIN.get(bb)==a else 'antónimos' if ANT.get(a)==bb or ANT.get(bb)==a else None
    assert r,(a,bb);return fila(b(a)+' y '+b(bb)+' son '+g(r,SA),'data-par="%s|%s"'%(a,bb))
def sin(p,ops,texto,despues=''):return fila(texto+' '+g(SIN[p],ops)+despues,'data-sin="%s"'%p)
def ant(p,ops,texto,despues=''):return fila(texto+' '+g(ANT[p],ops)+despues,'data-ant="%s"'%p)
def sin_i(p,texto):return fila(texto+' '+i(SIN[p]),'data-sin="%s"'%p)
def ant_i(p,texto):return fila(texto+' '+i(ANT[p]),'data-ant="%s"'%p)
def huecoorto(sonido,antes,despues):
    ops=['c','qu'] if sonido=='k' else ['z','c']
    return fila('<span class="palabra">'+e(antes)+'</span>'+g(orto(sonido,despues),ops)+'<span class="palabra">'+e(despues)+'</span>','data-orto="%s|%s|%s"'%(sonido,antes,despues))
def sonido(p):
    import re
    m=re.search(r'qu|c[ei]|c|z',p);r='sonido k' if m.group(0) in ('qu','c') else 'sonido z'
    return fila(b(p)+' '+g(r,['sonido k','sonido z']),'data-sonido="%s"'%p)
def silabas(desorden,palabra):
    assert sorted(desorden)==sorted(desorden) and ''.join(desorden)!=palabra
    return fila(' · '.join('<span class="anagrama">%s</span>'%e(s) for s in desorden)+' → '+i(palabra),'data-silabas="%s"'%'|'.join(desorden))
def comic_letras(d,opciones=ELEM):
    return ['  <div class="comic" data-letras="%s"></div>'%';'.join('%s=%s'%x for x in d.items())]+[fila(b(L)+' es '+g(v,opciones)) for L,v in d.items()]
def lugar_inversa(parte,frases,r):
    # al revés: dada la pregunta de la plantilla, elegir la frase que la responde
    return fila(b(parte)+'? '+g(r,frases),'data-lugar-inversa="%s"'%e(parte))
def va_en(texto,r):return fila(e(texto)+' → '+g(r,['cuadro de texto','bocadillo de diálogo','bocadillo de pensamiento']),'data-va="%s"'%e(texto))
def parte_pregunta(pregunta,r):return fila(e(pregunta)+' '+g(r,PARTES_COMIC),'data-pregunta-parte="%s"'%e(pregunta))
def comic_parte(frase,parte):return fila('«'+e(frase)+'» '+g(parte,PARTES_COMIC),'data-comic-parte="%s"'%e(frase))

REPASA='''
<h3>Describir un lugar</h3>
<p>Cuando <b>describes un lugar</b>, explicas <b>cómo es</b> y <b>qué hay en él</b>. Además, puedes añadir razones por las que ese lugar te gusta o te disgusta. Las descripciones de lugares tienen estas partes:</p>
<ul>
<li><b>¿Dónde está?</b> Mi lugar preferido se encuentra en…</li>
<li><b>¿Cómo es?</b> Es…</li>
<li><b>¿Qué hay o qué tiene?</b> Este lugar tiene… / hay… / En este lugar se pueden ver…</li>
<li><b>¿Por qué te gusta?</b> Me encanta / me fascina… porque… / Es mi lugar favorito porque…</li>
<li><b>¿Cómo está conservado?</b> Está bien / mal conservado. Necesita más cuidados.</li>
</ul>
<p>Para explicar dónde están las cosas: encima / debajo, cerca / lejos, a la derecha / a la izquierda, detrás / delante.</p>
<h3>Los verbos: pasado, presente y futuro</h3>
<p>Los <b>verbos</b> indican el <b>tiempo</b> en el que ocurre una acción:</p>
<ul>
<li><b>Pasado</b>: acciones que ya se han realizado. <i>Ayer caminé.</i></li>
<li><b>Presente</b>: acciones que se realizan en el momento en el que se habla. <i>Ahora camino.</i></li>
<li><b>Futuro</b>: acciones que se realizarán después. <i>Mañana caminaré.</i></li>
</ul>
<p>Las <b>expresiones temporales</b> te ayudan a saber cuándo ocurre la acción: <b>pasado</b> (hace un año, ayer, el verano pasado), <b>presente</b> (ahora, en este momento, actualmente), <b>futuro</b> (en unos años, dentro de una semana, mañana).</p>
<h3>Los sinónimos y los antónimos</h3>
<ul>
<li>Los <b>sinónimos</b> son palabras que tienen significados iguales o parecidos: pelo / cabello, ganador / campeón, contento / feliz.</li>
<li>Los <b>antónimos</b> son palabras que tienen significados opuestos o contrarios: frío / calor, cerca / lejos, feliz / triste.</li>
</ul>
<h3>ca, co, cu / que, qui · za, zo, zu / ce, ci</h3>
<ul>
<li>El sonido <b>k</b> se escribe con <b>c</b> delante de a, o, u (casa, comida, cuna) y con <b>qu</b> delante de e, i (queso, quinto).</li>
<li>El sonido <b>z</b> se escribe con <b>z</b> delante de a, o, u (zarza, zorro, zueco) y con <b>c</b> delante de e, i (cesto, cinta).</li>
</ul>
<h3>El cómic</h3>
<p>En los <b>cómics</b> se combinan dibujos y texto para contar historias. Tiene esta estructura: <b>inicio</b> (¿dónde ocurre?, ¿a quién?), <b>nudo</b> (¿qué sucede?) y <b>desenlace</b> (¿cómo acaba la historia?).</p>
<ul>
<li><b>Viñeta</b>: cada uno de los recuadros que forman el cómic.</li>
<li><b>Cuadro de texto</b>: indica la situación, el contexto o lo que cuenta el narrador.</li>
<li><b>Bocadillo de pensamiento</b>: indica lo que piensan los personajes.</li>
<li><b>Bocadillo de diálogo</b>: indica lo que dicen los personajes.</li>
</ul>
  <div class="comic" data-nombres="1"></div>
'''
# solo «Describir un lugar» y «El cómic» (para el ejercicio 5)
REPASA_LUGAR_COMIC=REPASA[:REPASA.index('<h3>Los verbos')]+REPASA[REPASA.index('<h3>El cómic'):]
def repasa(abierto,texto=REPASA):
    c='<div class="repasa-cuerpo">\n'+texto.strip()+'\n</div>'
    if abierto:return '<section class="repasa">\n<h2>📚 Antes de empezar, repasa</h2>\n'+c+'\n</section>\n'
    return '<details class="repasa">\n<summary>📚 ¿No te acuerdas? Toca aquí para repasar</summary>\n'+c+'\n</details>\n'

EXP_LUGAR='¿Dónde está? → «se encuentra en…». ¿Cómo es? → «Es…». ¿Qué hay o qué tiene? → «tiene…», «hay…», «se pueden ver…». ¿Por qué te gusta? → «me encanta / me fascina… porque…». ¿Cómo está conservado? → «está bien o mal conservado».'
EXP_SONIDO_K='Sonido k: con c delante de a, o, u (ca, co, cu) y con qu delante de e, i (que, qui).'
EXP_SONIDO_Z='Sonido z: con z delante de a, o, u (za, zo, zu) y con c delante de e, i (ce, ci).'

# =====================================================================
E={}
c1={'pájaro':(0,1),'árbol':(1,0),'casa':(1,1),'conejo':(1,2),'seta':(2,0),'flor':(2,2),'nube':(0,3)}
E[1]=[
('lugar','Leo describe su parque favorito. ¿A qué pregunta responde cada frase?',[
  lugar('Mi parque favorito se encuentra al lado de mi colegio.','Dónde está'),
  lugar('Es un parque grande y muy tranquilo.','Cómo es'),
  lugar('Tiene un estanque con patos y muchos columpios.','Qué hay o qué tiene'),
  lugar('Me encanta porque allí juego con mis amigos.','Por qué te gusta'),
  lugar('Está muy bien conservado: nadie tira papeles al suelo.','Cómo está conservado')],EXP_LUGAR),
('lugar','Mira el dibujo. ¿Dónde está cada cosa?',[escena(c1),
  pos(c1,'pájaro','casa'),pos(c1,'conejo','casa'),pos(c1,'árbol','casa'),pos(c1,'seta','árbol')],
 'Encima: justo arriba. Debajo: justo abajo. A la izquierda y a la derecha: al lado, en la misma fila. Estas palabras sirven para explicar dónde están las cosas cuando describes un lugar.'),
('tiempo-verbal','Los verbos indican el tiempo en el que ocurre una acción. ¿Qué tiempo es?',[
  fila('Acciones que ya se han realizado: '+g('pasado',T),'data-def-tiempo="ya se han realizado"'),
  fila('Acciones que se realizan en el momento en el que se habla: '+g('presente',T),'data-def-tiempo="en el momento en el que se habla"'),
  fila('Acciones que se realizarán después: '+g('futuro',T),'data-def-tiempo="se realizaran despues"')],
 'Pasado: ya ha ocurrido (ayer caminé). Presente: ocurre ahora, cuando hablas (ahora camino). Futuro: ocurrirá después (mañana caminaré).'),
('tiempo-verbal','¿En qué tiempo está el verbo destacado?',[
  tiempo('salté','saltar','Ayer '+b('salté')+' a la comba.'),
  tiempo('salto','saltar','Ahora '+b('salto')+' a la comba.'),
  tiempo('saltaré','saltar','Mañana '+b('saltaré')+' a la comba.')],
 'Salté ya ha pasado: pasado. Salto ocurre ahora: presente. Saltaré ocurrirá después: futuro. Las palabras ayer, ahora y mañana también te dan la pista.'),
('tiempo-verbal','Las expresiones temporales te ayudan a saber cuándo ocurre la acción. ¿Pasado, presente o futuro?',[
  expresion('ayer'),expresion('actualmente'),expresion('dentro de una semana'),expresion('hace una hora'),expresion('en este momento'),expresion('el próximo año')],
 'Pasado: hace un año, ayer, el verano pasado, hace una hora. Presente: ahora, en este momento, actualmente. Futuro: en unos años, dentro de una semana, mañana, el próximo año.'),
('sinonimos','Sinónimos y antónimos.',[
  fila('Palabras con significados iguales o parecidos: '+g('sinónimos',SA),'data-def-sa="iguales o parecidos"'),
  fila('Palabras con significados opuestos o contrarios: '+g('antónimos',SA),'data-def-sa="opuestos o contrarios"'),
  par('contento','feliz'),par('feliz','triste')],
 'Sinónimos: significan lo mismo o casi lo mismo (contento y feliz). Antónimos: significan lo contrario (feliz y triste).'),
('sinonimos','La doctora Sigolacorriente solo dice sinónimos y la doctora Llevolacontraria, solo antónimos. ¿Qué dirían?',[
  sin('pelo',['cabello','calvo','uña'],'Sigolacorriente dice un sinónimo de '+b('pelo')+':'),
  sin('ganador',['campeón','perdedor','jugador'],'Sigolacorriente dice un sinónimo de '+b('ganador')+':'),
  ant('frío',['calor','hielo','invierno'],'Llevolacontraria dice el antónimo de '+b('frío')+':'),
  ant('cerca',['lejos','al lado','junto'],'Llevolacontraria dice el antónimo de '+b('cerca')+':')],
 'Pelo y cabello, ganador y campeón son sinónimos (significan lo mismo). Frío y calor, cerca y lejos son antónimos (significan lo contrario).'),
('ortografia','El sonido k. ¿Se escribe con c o con qu?',[
  huecoorto('k','pa','ete'),huecoorto('k','','aracol'),huecoorto('k','mos','ito'),huecoorto('k','','ometa')],
 EXP_SONIDO_K+' Por eso: paquete, caracol, mosquito, cometa.'),
('ortografia','El sonido z. ¿Se escribe con z o con c?',[
  huecoorto('z','','orro'),huecoorto('z','','ereza'),huecoorto('z','ta','a'),huecoorto('z','','ielo')],
 EXP_SONIDO_Z+' Por eso: zorro, cereza, taza, cielo.'),
('comic','Los elementos del cómic. ¿Qué es cada letra?',comic_letras({'A':'cuadro de texto','B':'bocadillo de diálogo','C':'bocadillo de pensamiento','D':'viñeta'}),
 'Viñeta: cada recuadro del cómic. Cuadro de texto: cuenta la situación o lo que dice el narrador. Bocadillo de diálogo: lo que dicen los personajes (con un pico). Bocadillo de pensamiento: lo que piensan (con forma de nube y circulitos).'),
]
c2={'nube':(0,0),'sol':(0,2),'árbol':(1,0),'silla':(1,1),'perro':(1,2),'roca':(2,0),'mariposa':(0,1)}
E[2]=[
('lugar','Paula describe la biblioteca de su barrio. ¿A qué pregunta responde cada frase?',[
  lugar('Es un lugar luminoso y muy silencioso.','Cómo es'),
  lugar('Se encuentra en la plaza del pueblo.','Dónde está'),
  lugar('Está bien conservada, pero el jardín necesita más cuidados.','Cómo está conservado'),
  lugar('Hay estanterías llenas de libros y una sala de cuentos.','Qué hay o qué tiene'),
  lugar('Es mi lugar favorito porque me encanta leer.','Por qué te gusta')],
 EXP_LUGAR+' ¡Ojo! «Es mi lugar favorito porque…» explica por qué te gusta.'),
('lugar','Mira el dibujo. ¿Dónde está cada cosa?',[escena(c2),
  pos(c2,'nube','árbol'),pos(c2,'perro','silla'),pos(c2,'árbol','silla'),pos(c2,'roca','árbol'),pos(c2,'mariposa','silla')],
 'Mira la fila y la columna: si está justo arriba, encima; justo abajo, debajo; en la misma fila, a la izquierda o a la derecha.'),
('tiempo-verbal','Clasifica los verbos: ¿pasado, presente o futuro?',[
  tiempo('comeré','comer'),tiempo('bebí','beber'),tiempo('vives','vivir'),tiempo('cantaron','cantar'),tiempo('subirás','subir'),tiempo('limpias','limpiar')],
 'Futuro: comeré, subirás (acaban en -ré, -rás…). Pasado: bebí, cantaron (ya ocurrió). Presente: vives, limpias (ocurre ahora).'),
('tiempo-verbal','Elige el verbo que va con la expresión temporal.',[
  frase_tiempo('Hace una hora, mi hermano','un bocadillo.','comer','él','hace una hora'),
  frase_tiempo('Ahora, Lucía','un cuento.','escribir','ella','ahora'),
  frase_tiempo('Dentro de una semana, yo','a mi abuela.','visitar','yo','dentro de una semana'),
  frase_tiempo('El verano pasado, tú','en la piscina.','nadar','tú','el verano pasado')],
 'La expresión temporal te dice el tiempo: hace una hora y el verano pasado → pasado (comió, nadaste); ahora → presente (escribe); dentro de una semana → futuro (visitaré).'),
('tiempo-verbal','Escribe el verbo en pasado o en futuro, como se pide.',[
  conjuga('yo','preparar','pasado','la mochila'),conjuga('yo','preparar','futuro','la mochila'),
  conjuga('ella','llevar','pasado','un mapa'),conjuga('ella','llevar','futuro','un mapa')],
 'Yo preparo → ayer preparé → mañana prepararé. Ella lleva → ayer llevó → mañana llevará. Escribe solo el verbo.'),
('tiempo-verbal','Encuentra el intruso: el verbo que está en un tiempo distinto.',[
  intruso([('camino','caminar'),('salto','saltar'),('bebí','beber')]),
  intruso([('comeré','comer'),('viviré','vivir'),('cantas','cantar')]),
  intruso([('subió','subir'),('abrió','abrir'),('escribiré','escribir')])],
 'Camino y salto están en presente; bebí, en pasado. Comeré y viviré, en futuro; cantas, en presente. Subió y abrió, en pasado; escribiré, en futuro.'),
('sinonimos','¿Sinónimos o antónimos?',[par('rápido','veloz'),par('rápido','despacio'),par('fácil','sencillo'),par('luminoso','oscuro'),par('alegre','contento')],
 'Rápido y veloz, fácil y sencillo, alegre y contento: significan lo mismo (sinónimos). Rápido y despacio, luminoso y oscuro: lo contrario (antónimos).'),
('sinonimos','Sustituye la palabra destacada.',[
  sin('altas',['elevadas','bajas','verdes'],'Un sinónimo: «Cimas '+b('altas')+'» → «Cimas','»'),
  sin('cristalinas',['transparentes','sucias','frías'],'Un sinónimo: «Aguas '+b('cristalinas')+'» → «Aguas','»'),
  ant('abundantes',['escasas','muchas','verdes'],'Un antónimo: «Plantas '+b('abundantes')+'» → «Plantas','»'),
  ant('precioso',['horrible','bonito','grande'],'Un antónimo: «Un paisaje '+b('precioso')+'» → «Un paisaje','»')],
 'Altas y elevadas, cristalinas y transparentes son sinónimos. Abundantes y escasas, precioso y horrible son antónimos.'),
('ortografia','¿Sonido k o sonido z?',[sonido('cuna'),sonido('cinta'),sonido('barquito'),sonido('zapato'),sonido('cesto'),sonido('cometa')],
 'ca, co, cu, que, qui suenan k (cuna, barquito, cometa). za, zo, zu, ce, ci suenan z (cinta, zapato, cesto).'),
('comic','Completa.',[
  fila('En los cómics se combinan dibujos y '+g('texto',['texto','música','números'])+' para contar historias.'),
  fila('La viñeta es cada uno de los '+g('recuadros',['recuadros','bocadillos','personajes'])+' que forman el cómic.'),
  fila('El bocadillo de diálogo indica lo que '+g('dicen',['dicen','piensan'])+' los personajes.','data-bocadillo="dialogo"'),
  fila('El bocadillo de pensamiento indica lo que '+g('piensan',['dicen','piensan'])+' los personajes.','data-bocadillo="pensamiento"')],
 'El cómic cuenta historias con dibujos y texto. Cada recuadro es una viñeta. En el bocadillo de diálogo va lo que dicen; en el de pensamiento, lo que piensan.'),
]
c3={'seta':(2,1),'silla':(1,1),'perro':(1,2),'zorro':(1,0),'nube':(0,1),'sol':(0,3),'flor':(2,3)}
E[3]=[
('lugar','Nico describe el huerto de su abuelo. ¿A qué pregunta responde cada frase?',[
  lugar('Se encuentra detrás de su casa, cerca del río.','Dónde está'),
  lugar('Hay tomates, lechugas y un manzano.','Qué hay o qué tiene'),
  lugar('Es pequeño y muy colorido.','Cómo es'),
  lugar('Me fascina porque huele a fresa.','Por qué te gusta'),
  lugar('Está mal conservado: necesita más cuidados.','Cómo está conservado')],EXP_LUGAR),
('lugar','Elige la palabra que describe mejor cada lugar.',[
  fila('Un jardín con muchas flores es un jardín '+g('florido',['florido','desértico','oscuro'])),
  fila('Un camino por el que pasa mucha gente es un camino '+g('transitado',['transitado','solitario','húmedo'])),
  fila('Un bosque sin luz es un bosque '+g('oscuro',['oscuro','luminoso','fértil'])),
  fila('Una playa donde no hay nadie es una playa '+g('solitaria',['solitaria','transitada','colorida']))],
 'Estas palabras ayudan a describir cómo es un lugar: florido (con flores), transitado (pasa mucha gente), oscuro (sin luz), solitario (sin nadie). Fíjate: transitado y solitario son antónimos, igual que oscuro y luminoso.'),
('lugar','Mira el dibujo. ¿Dónde está cada cosa?',[escena(c3),
  pos(c3,'nube','silla'),pos(c3,'seta','silla'),pos(c3,'zorro','silla'),pos(c3,'perro','silla')],
 'La nube está justo arriba de la silla (encima) y la seta, justo abajo (debajo). El zorro está en la misma fila, a la izquierda, y el perro, a la derecha.'),
('tiempo-verbal','¿Pasado, presente o futuro?',[
  expresion('la semana pasada'),expresion('mañana'),expresion('ahora'),expresion('el verano pasado'),expresion('más tarde'),expresion('en unos años')],
 'Pasado: la semana pasada, el verano pasado. Presente: ahora. Futuro: mañana, más tarde, en unos años.'),
('tiempo-verbal','Escribe el verbo en el tiempo que se pide.',[
  conjuga('yo','cuidar','futuro','las plantas'),conjuga('tú','beber','pasado','agua'),conjuga('ella','abrir','futuro','la ventana'),conjuga('ellos','plantar','pasado','un árbol')],
 'Futuro: cuidaré, abrirá (ocurrirá después). Pasado: bebiste, plantaron (ya ocurrió).'),
('tiempo-verbal','Elige el verbo que va con la expresión temporal.',[
  frase_tiempo('Mañana, nosotros','una tarta.','comer','nosotros','mañana'),
  frase_tiempo('Ayer, Marta','en el río.','nadar','ella','ayer'),
  frase_tiempo('En este momento, yo','la mesa.','limpiar','yo','en este momento'),
  frase_tiempo('El próximo año, vosotros','en el coro.','cantar','vosotros','el próximo año')],
 'Mañana y el próximo año → futuro (comeremos, cantaréis). Ayer → pasado (nadó). En este momento → presente (limpio).'),
('sinonimos','La doctora Llevolacontraria solo dice antónimos. ¿Qué diría?',[
  ant('alto',['bajo','grande','largo'],'El antónimo de '+b('alto')+':'),
  ant('abrir',['cerrar','entrar','mirar'],'El antónimo de '+b('abrir')+':'),
  ant('húmedo',['seco','mojado','frío'],'El antónimo de '+b('húmedo')+':'),
  ant('encima',['debajo','arriba','cerca'],'El antónimo de '+b('encima')+':')],
 'Los antónimos significan lo contrario: alto/bajo, abrir/cerrar, húmedo/seco, encima/debajo.'),
('sinonimos','La doctora Sigolacorriente solo dice sinónimos. ¿Qué diría?',[
  sin('empezar',['comenzar','terminar','correr'],'Un sinónimo de '+b('empezar')+':'),
  sin('bonito',['precioso','feo','pequeño'],'Un sinónimo de '+b('bonito')+':'),
  sin('alegre',['contento','triste','serio'],'Un sinónimo de '+b('alegre')+':'),
  sin('rápido',['veloz','lento','despacio'],'Un sinónimo de '+b('rápido')+':')],
 'Los sinónimos significan lo mismo o casi lo mismo: empezar/comenzar, bonito/precioso, alegre/contento, rápido/veloz.'),
('ortografia','Palabras con errores frecuentes. Ordena las sílabas y escribe la palabra.',[
  silabas(['ci','bi','ta','cle'],'bicicleta'),silabas(['sión','ex','cur'],'excursión'),silabas(['va','cue'],'cueva')],
 'Bi-ci-cle-ta (ci con c, sonido z), ex-cur-sión (cur con c, sonido k) y cue-va. Fíjate bien en cómo se escriben.'),
('comic','¿En qué parte de la historia del cómic va cada frase?',[
  comic_parte('Un día, Martina y su gato están en el jardín.','Inicio'),
  comic_parte('De repente, el gato se sube a un árbol muy alto.','Nudo'),
  comic_parte('Al final, los bomberos bajan al gato y todos lo celebran.','Desenlace')],
 'Inicio: dónde ocurre y a quién. Nudo: qué sucede (el problema). Desenlace: cómo acaba la historia.'),
]
c4={'sol':(0,0),'mariposa':(0,2),'casa':(1,0),'flor':(1,2),'perro':(2,1),'conejo':(1,1),'seta':(2,2)}
E[4]=[
('lugar','Escribe la palabra que falta.',[
  fila('Cuando describes un lugar, explicas cómo es y qué '+i('hay')+' en él.'),
  fila('Además, puedes añadir razones por las que ese lugar te '+g('gusta',['gusta','sorprende','asusta'])+' o te disgusta.')],
 'Describir un lugar es explicar cómo es y qué hay en él. También puedes contar por qué te gusta o te disgusta.'),
('lugar','Sara describe la plaza de su pueblo. ¿A qué pregunta responde cada frase?',[
  lugar('En esta plaza se pueden ver una fuente y muchos bancos.','Qué hay o qué tiene'),
  lugar('Necesita más cuidados: hay papeles en el suelo.','Cómo está conservado'),
  lugar('Mi plaza preferida se encuentra en el centro del pueblo.','Dónde está'),
  lugar('Me emociona porque allí aprendí a montar en bici.','Por qué te gusta'),
  lugar('Es redonda y muy acogedora.','Cómo es')],EXP_LUGAR),
('lugar','Mira el dibujo. ¿Dónde está cada cosa?',[escena(c4),
  pos(c4,'conejo','casa'),pos(c4,'sol','casa'),pos(c4,'perro','seta'),pos(c4,'mariposa','flor'),pos(c4,'seta','flor')],
 'El conejo está al lado de la casa, en la misma fila, a su derecha. El sol, justo arriba (encima). El perro está a la izquierda de la seta. La mariposa está encima de la flor y la seta, debajo.'),
('tiempo-verbal','Escribe la palabra que falta y clasifica los verbos.',[
  fila('Los verbos indican el '+i('tiempo')+' en el que ocurre una acción.'),
  tiempo('corrí','correr'),tiempo('escribirás','escribir'),tiempo('vive','vivir'),tiempo('ayudaron','ayudar')],
 'El verbo nos dice cuándo ocurre la acción. Corrí y ayudaron: pasado. Vive: presente. Escribirás: futuro.'),
('tiempo-verbal','Escribe el verbo en el tiempo que se pide.',[
  conjuga('tú','pasear','futuro','por el parque'),conjuga('él','aprender','pasado','a nadar'),conjuga('nosotros','subir','futuro','al monte'),conjuga('yo','escribir','pasado','una carta')],
 'Futuro: pasearás, subiremos. Pasado: aprendió, escribí.'),
('tiempo-verbal','Encuentra el intruso: el verbo que está en un tiempo distinto.',[
  intruso([('miro','mirar'),('tapo','tapar'),('abrí','abrir')]),
  intruso([('ganaré','ganar'),('limpié','limpiar'),('cantaré','cantar')]),
  intruso([('corres','correr'),('saltas','saltar'),('subirás','subir')])],
 'Miro y tapo: presente; abrí: pasado. Ganaré y cantaré: futuro; limpié: pasado. Corres y saltas: presente; subirás: futuro.'),
('sinonimos','¿Sinónimos o antónimos?',[par('pelo','cabello'),par('cerca','lejos'),par('ganador','campeón'),par('fácil','difícil'),par('húmedo','seco')],
 'Pelo/cabello y ganador/campeón significan lo mismo: sinónimos. Cerca/lejos, fácil/difícil y húmedo/seco significan lo contrario: antónimos.'),
('sinonimos','Elige o escribe la palabra.',[
  ant('frío',['calor','nieve','hielo'],'El antónimo de '+b('frío')+':'),ant('feliz',['triste','contento','alegre'],'El antónimo de '+b('feliz')+':'),sin_i('pelo','Un sinónimo de '+b('pelo')+':')],
 'Frío/calor y feliz/triste son antónimos. Pelo/cabello son sinónimos.'),
('ortografia','¿c, qu o z? Completa cada palabra.',[
  huecoorto('k','','eso'),huecoorto('k','ra','eta'),huecoorto('z','','apato'),huecoorto('z','ma','eta'),huecoorto('k','','uchara')],
 EXP_SONIDO_K+' '+EXP_SONIDO_Z+' Así: queso, raqueta, zapato, maceta, cuchara.'),
('comic','El cómic. ¿Qué es cada letra?',comic_letras({'A':'bocadillo de pensamiento','B':'viñeta','C':'cuadro de texto','D':'bocadillo de diálogo'})+[
  fila('El cómic tiene tres partes: inicio, '+i('nudo')+' y desenlace.')],
 'Elementos del cómic: viñeta, cuadro de texto, bocadillo de diálogo y bocadillo de pensamiento. Su estructura: inicio, nudo y desenlace.'),
]

c5={'nube':(0,1),'árbol':(1,1),'zorro':(1,0),'tortuga':(1,2),'flor':(2,1),'sol':(0,3),'seta':(2,3)}
E[5]=[
('lugar','Lía describe la cabaña de su árbol. ¿A qué pregunta responde cada frase?',[
  lugar('La cabaña se encuentra en lo alto del árbol del jardín.','Dónde está'),
  lugar('Es pequeña, de madera y muy acogedora.','Cómo es'),
  lugar('Tiene una ventana redonda, cojines y una cesta con cuentos.','Qué hay o qué tiene'),
  lugar('Me encanta porque desde allí veo todo el pueblo.','Por qué te gusta'),
  lugar('Está bien conservada: la limpiamos cada sábado.','Cómo está conservado')],EXP_LUGAR),
('lugar','Hugo describe el acuario de su ciudad. Elige la frase que responde a cada pregunta.',[
  lugar_inversa('¿Dónde está',['Se encuentra junto al puerto.','Es enorme y muy luminoso.','Me fascina porque hay tiburones.'],'Se encuentra junto al puerto.'),
  lugar_inversa('¿Qué hay o qué tiene',['Está muy bien conservado.','En este lugar se pueden ver peces de colores y tortugas.','Es mi lugar favorito porque aprendo mucho.'],'En este lugar se pueden ver peces de colores y tortugas.'),
  lugar_inversa('¿Cómo está conservado',['Se encuentra en el centro.','Está muy bien conservado.','Es moderno y tranquilo.'],'Está muy bien conservado.')],
 '¿Dónde está? → «Se encuentra…». ¿Qué hay o qué tiene? → «se pueden ver…». ¿Cómo está conservado? → «Está bien o mal conservado».'),
('lugar','Completa.',[
  fila('Para describir un lugar hay que explicar cómo está '+g('situado',['situado','pintado','dormido'])+' lo que hay en él.'),
  fila('Cuando describes un lugar, explicas cómo es y qué hay en él. Además, puedes añadir '+g('razones',['razones','dibujos','números'])+' por las que ese lugar te gusta o te disgusta.')],
 'Describir un lugar es explicar cómo es, qué hay en él y cómo está situado lo que hay en él. También puedes decir por qué te gusta o te disgusta.'),
('lugar','Mira el dibujo. ¿Dónde está cada cosa?',[escena(c5),
  pos(c5,'nube','árbol'),pos(c5,'flor','árbol'),pos(c5,'zorro','árbol'),pos(c5,'tortuga','árbol')],
 'Para explicar dónde están las cosas usamos encima, debajo, a la izquierda, a la derecha… La nube está encima del árbol, la flor debajo, el zorro a su izquierda y la tortuga a su derecha.'),
('lugar','Elige la palabra que describe mejor cada lugar.',[
  fila('Una habitación con mucha luz es '+g('luminosa',['luminosa','oscura','sombría'])),
  fila('Un monte lleno de rocas es un monte '+g('rocoso',['rocoso','florido','fértil'])),
  fila('Un bosque donde llueve mucho es un bosque '+g('lluvioso',['lluvioso','seco','desértico'])),
  fila('Una casa donde te sientes a gusto es una casa '+g('acogedora',['acogedora','solitaria','oscura']))],
 'Estas palabras sirven para describir cómo es un lugar: luminoso (con luz), rocoso (con rocas), lluvioso (llueve mucho), acogedor (te sientes a gusto).'),
('lugar','Mateo describe el mercado de su barrio. ¿A qué pregunta responde cada frase?',[
  lugar('Hay puestos de fruta, de pescado y de flores.','Qué hay o qué tiene'),
  lugar('Me emociona porque huele a pan recién hecho.','Por qué te gusta'),
  lugar('Necesita más cuidados: el tejado está roto.','Cómo está conservado'),
  lugar('Es grande, ruidoso y muy colorido.','Cómo es'),
  lugar('Se encuentra en la calle de la estación.','Dónde está')],EXP_LUGAR),
('comic','Los elementos del cómic. ¿Qué es cada letra?',comic_letras({'A':'bocadillo de diálogo','B':'bocadillo de pensamiento','C':'viñeta','D':'cuadro de texto'}),
 'Viñeta: cada recuadro. Cuadro de texto: la situación o lo que cuenta el narrador. Bocadillo de diálogo (con pico): lo que dicen. Bocadillo de pensamiento (nube con circulitos): lo que piensan.'),
('comic','¿Dónde va cada texto en un cómic?',[
  va_en('El gato grita: «¡Socorro, bajadme de aquí!»','bocadillo de diálogo'),
  va_en('La niña piensa: «¿Cómo lo bajo yo?»','bocadillo de pensamiento'),
  va_en('El narrador cuenta: «Aquella tarde, en el parque…»','cuadro de texto'),
  va_en('El bombero dice: «¡Ya voy!»','bocadillo de diálogo')],
 'Lo que dicen los personajes va en el bocadillo de diálogo. Lo que piensan, en el bocadillo de pensamiento. La situación o lo que cuenta el narrador, en el cuadro de texto.'),
('comic','Las partes de la historia de un cómic. ¿A qué parte corresponde cada pregunta?',[
  parte_pregunta('¿Dónde ocurre? ¿A quién o a quiénes?','Inicio'),
  parte_pregunta('¿Qué sucede?','Nudo'),
  parte_pregunta('¿Cómo acaba la historia?','Desenlace'),
  fila('En los cómics se combinan dibujos y '+g('texto',['texto','música','números'])+' para contar historias.')],
 'El cómic tiene una estructura parecida a la de los cuentos: inicio (dónde ocurre y a quién), nudo (qué sucede) y desenlace (cómo acaba).'),
('comic','Estas frases de un cómic están desordenadas. ¿Qué parte de la historia es cada una?',[
  comic_parte('Al final, la gallina encuentra su huevo en la cesta de la granjera.','Desenlace'),
  comic_parte('Había una vez, en una granja, una gallina muy despistada.','Inicio'),
  comic_parte('De repente, la gallina descubre que su huevo ha desaparecido.','Nudo')],
 'Inicio: «Había una vez, en una granja…» (dónde y a quién). Nudo: «De repente…» (qué sucede). Desenlace: «Al final…» (cómo acaba).'),
]
NOMBRES={1:'Ejercicio 1 · Aprende',2:'Ejercicio 2 · Practica',3:'Ejercicio 3 · Practica',4:'Ejercicio 4 · ¿Lo sabes?',5:'Ejercicio 5 · Describir y el cómic'}
def pagina(num,P):
    rep=repasa(True) if num==1 else repasa(False) if num in (2,3) else repasa(False,REPASA_LUGAR_COMIC) if num==5 else ''
    formato={1:'Lee el recuadro amarillo y luego contesta',2:'Si no te acuerdas, abre el recuadro amarillo',3:'Si no te acuerdas, abre el recuadro amarillo',4:'Ahora sin ayuda: ¡demuestra lo que sabes!',5:'Solo el texto descriptivo y el cómic. Si no te acuerdas, abre el recuadro amarillo'}[num]
    cuerpo=''.join(preg(k+1,q) for k,q in enumerate(P))
    t=NOMBRES[num]
    return f'''<!DOCTYPE html>
<html lang="es" style="--materia:#2a8f8f;--materia-borde:#2a8f8f">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(t)} · Lengua · Ejercicios de Noa</title>
<link rel="manifest" href="../../../manifest.json">
<meta name="theme-color" content="#2a8f8f">
<link rel="stylesheet" href="../../../comun/examen.css?v={V}">
</head>
<body>
<header>
  <nav class="migas"><a href="../../../">Inicio</a> › <a href="../../">Lengua</a> › <a href="../">Tema 3</a> › <span>{e(t)}</span></nav>
  <h1>{e(t)}</h1>
  <p>Tema 3 · Describir lugares, el verbo y el cómic</p>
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
    for n,P in E.items():
        assert len(P)==10,(n,len(P))
        d=os.path.join(RAIZ,'examen%d'%n);os.makedirs(d,exist_ok=True)
        open(os.path.join(d,'index.html'),'w').write(pagina(n,P))
    print('ok')
