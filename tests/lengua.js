/* Comprueba los ejercicios de Lengua recalculando cada respuesta con tablas propias sacadas del libro (no las del generador):
   infinitivos, conjugación por la terminación, singular/plural, persona y número, verbos de sonidos de animales,
   onomatopeyas, frases del cuento por partes, apartados de la ficha de un animal, orden de Pulgarcito y la conjugación regular.
   Tema 3: partes de la descripción de un lugar (fórmulas de la plantilla del libro), posiciones calculadas desde la escena dibujada,
   pasado/presente/futuro con sus propias terminaciones de verbos regulares, expresiones temporales, el intruso, sinónimos y antónimos,
   c/qu y z/c por la vocal que sigue, sonido k o z, sílabas desordenadas, partes y elementos del cómic (letras del dibujo).
   Si una pregunta trae explicación, todas la traen y no se ve ni se lee hasta entregar.
   Además: 10 preguntas, todo bien da 10,00 y una mal, menos.
   Uso: node tests/lengua.js */
const {JSDOM}=require('jsdom');const fs=require('fs');const path=require('path');
const raiz=path.join(__dirname,'..');const dir=path.join(raiz,'lengua');
const examenes=[];(function busca(d){if(!fs.existsSync(d))return;for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory())busca(p);else if(e.name==='index.html'&&/\/examen\d+\/index\.html$/.test(p))examenes.push(p);}})(dir);
let errores=0;const fallo=m=>{console.error('  ✗ '+m);errores++;};
const norm=s=>String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/\s+/g,' ').trim();
// ---- tablas del libro (páginas 44-49) ----
const INF={'pía':'piar','subirá':'subir','comían':'comer','duerme':'dormir','ladran':'ladrar','corría':'correr',
  'seca':'secar','nada':'nadar','vuelan':'volar','come':'comer','viven':'vivir','salta':'saltar','llena':'llenar','riégala':'regar','pon':'poner','espera':'esperar','haz':'hacer','introduce':'introducir','rellénala':'rellenar','mete':'meter','recibirás':'recibir'};
const ES_VERBO={cantar:true,abridor:false,piar:true,billar:false,aburrir:true,saltar:true,mesa:false,correr:true,bonito:false,escribir:true};
const N=['singular','plural'];
const PN={'pide':[3,0],'paseaban':[3,1],'salimos':[1,1],'entrenarás':[2,0],'sumó':[3,0],
  'sueño':[1,0],'entiendes':[2,0],'dice':[3,0],'responsabilizamos':[1,1],'estáis':[2,1],'crecen':[3,1]};
const ANIMAL={croa:'rana',mugía:'vaca',cacarea:'gallina',rugieron:'león',balaban:'oveja','gruñirá':'cerdo'};
const ONO={aplaudir:'plas, plas',chapotear:'chap, chap',traquetear:'traca, traca',piar:'pío, pío',mugir:'muuu',chasquear:'chas',
  'el perro':'guau','la vaca':'muuu','la rana':'croac','el gallo':'quiquiriquí','aplaudir':'plas, plas','comer algo rico':'ñam, ñam','una pelota que bota':'boing',
  'un plato que se rompe':'crac','el teléfono':'ring, ring','el reloj':'tic-tac','un perro inglés':'woof','el gato':'miau','la vaca':'muuu'};
const PARTE={'érase una vez…':'Inicio','en un país muy lejano…':'Inicio','hace muchos años…':'Inicio','pasó en…':'Inicio',
  'de repente…':'Nudo','de pronto…':'Nudo','entonces…':'Nudo','en un momento dado…':'Nudo',
  'finalmente…':'Desenlace','por fin…':'Desenlace','y así concluyó…':'Desenlace','todo terminó…':'Desenlace','y colorín colorado, este cuento se ha acabado.':'Desenlace','y fueron felices y comieron perdices.':'Desenlace'};
const VOC={'Cómo es':['pelo','plumas','patas','pezuñas','escamas','cuernos','alas','aletas','antenas','caparazón'],'Cómo se desplaza':['camina','repta','vuela','nada','salta'],
  'Qué come':['plantas','flores','frutas','otros animales','de todo'],'Dónde vive':['bosque','ciudad','mar','río']};
const PULGARCITO=[[/habia una vez un nino diminuto/,'1'],[/su padre los abandono en el bosque/,'2'],[/ayudo al rey/,'3']];
// presente de los verbos regulares (como cuidar y crecer en el libro): terminación de cada persona
const TERM={ar:{yo:'o','tú':'as','él':'a',ella:'a',nosotros:'amos',vosotros:'áis',ellos:'an',ellas:'an'},er:{yo:'o','tú':'es','él':'e',ella:'e',nosotros:'emos',vosotros:'éis',ellos:'en',ellas:'en'},ir:{yo:'o','tú':'es','él':'e',ella:'e',nosotros:'imos',vosotros:'ís',ellos:'en',ellas:'en'}};
const PRON={yo:[1,0],'tú':[2,0],'él':[3,0],ella:[3,0],nosotros:[1,1],vosotros:[2,1],ellos:[3,1],ellas:[3,1]};
// persona y número de una forma regular: se busca qué pronombre da esa forma con la raíz del infinitivo
function personaNumero(forma,inf){const t=inf.slice(-2),r=inf.slice(0,-2);const p=Object.keys(TERM[t]||{}).find(k=>norm(r+TERM[t][k])===norm(forma));return p?PRON[p]:undefined;}
const SONIDOS=new Set(['guau','miau','muuu','pio, pio','croac','quiquiriqui','beee','tic-tac','crac','ring, ring','nam, nam','ñam, ñam','boing','plas, plas','chap, chap','traca, traca','chas','woof','cri cri']);
const limpiaOno=x=>norm(x).replace(/[¡!]/g,'').trim();
const FORMAS={corren:'correr',saltan:'saltar',comes:'comer'};
// las claves se comparan sin tildes ni mayúsculas, igual que las respuestas
const sinTildes=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[norm(k),v]));
const ONOK=x=>norm(x).replace(/[^a-zñáéíóúü ,-]/g,'').trim();
const INFN=sinTildes(INF),PNN=sinTildes(PN),ANIMALN=sinTildes(ANIMAL),ONON=Object.fromEntries(Object.entries(ONO).map(([k,v])=>[ONOK(k),v])),PARTEN=sinTildes(PARTE);
const VOCN=Object.fromEntries(Object.entries(VOC).map(([k,v])=>[k,v.map(norm)]));
// ---- tema 3 (pp. 67-89) ----
// plantilla de «Nuestro reto» (p. 69): qué fórmula responde a cada pregunta (se mira en este orden)
const LUGAR=[[/se encuentra/,'Donde esta'],[/porque|me encanta|me fascina|me emociona/,'Por qué te gusta'],[/conservad|cuidados/,'Como esta conservado'],
  [/^(tiene|hay)\b|se pueden ver|\btiene\b/,'Que hay o que tiene'],[/^es\b/,'Como es']];
// terminaciones de los verbos regulares (yo, tú, él, ella, nosotros, vosotros, ellos, ellas)
const PR3=['yo','tú','él','ella','nosotros','vosotros','ellos','ellas'];
// se comparan CON tildes (salto ≠ saltó): solo minúsculas
const low=x=>String(x).toLowerCase().trim();
const TER={presente:{ar:['o','as','a','a','amos','áis','an','an'],er:['o','es','e','e','emos','éis','en','en'],ir:['o','es','e','e','imos','ís','en','en']},
  pasado:{ar:['é','aste','ó','ó','amos','asteis','aron','aron'],er:['í','iste','ió','ió','imos','isteis','ieron','ieron'],ir:['í','iste','ió','ió','imos','isteis','ieron','ieron']}};
const formaT=(inf,p,t)=>{inf=low(inf);const k=PR3.indexOf(low(p));if(k<0)return undefined;if(t==='futuro')return inf+['é','ás','á','á','emos','éis','án','án'][k];return inf.slice(0,-2)+TER[t][inf.slice(-2)][k];};
const tiemposDe=(f,inf)=>['pasado','presente','futuro'].filter(t=>PR3.some(p=>formaT(inf,p,t)===low(f)));
const EXPR3={pasado:['hace un año','ayer','el verano pasado','la semana pasada','hace una hora'],presente:['ahora','en este momento','actualmente','en este instante'],futuro:['en unos años','dentro de una semana','mañana','el próximo año','más tarde']};
const tiempoExpr=x=>Object.keys(EXPR3).find(t=>EXPR3[t].map(norm).includes(norm(x)));
const DEFT={'ya se han realizado':'pasado','en el momento en el que se habla':'presente','se realizaran despues':'futuro'};
const DEFSA={'iguales o parecidos':'sinonimos','opuestos o contrarios':'antonimos'};
const SIN3=[['pelo','cabello'],['ganador','campeon'],['contento','feliz'],['facil','sencillo'],['altas','elevadas'],['cristalinas','transparentes'],['rapido','veloz'],['bonito','precioso'],['empezar','comenzar'],['alegre','contento']];
const ANT3=[['frio','calor'],['cerca','lejos'],['feliz','triste'],['rapido','despacio'],['facil','dificil'],['abundantes','escasas'],['precioso','horrible'],['alto','bajo'],['luminoso','oscuro'],['humedo','seco'],['abrir','cerrar'],['encima','debajo']];
const esPar=(L,a,b)=>L.some(([x,y])=>(x===norm(a)&&y===norm(b))||(x===norm(b)&&y===norm(a)));
const PALABRAS3=['bicicleta','excursion','cueva'];
const COMIC3=[[/^(un dia|erase una vez|habia una vez)/,'Inicio'],[/^(de repente|de pronto|pero)/,'Nudo'],[/^(al final|por fin|finalmente)/,'Desenlace']];
const BOC={dialogo:'dicen',pensamiento:'piensan'};
const respuestaDe=f=>{const g=f.querySelector('.grupo');const i=f.querySelector('input[data-r]');return g?g.dataset.r:i?i.dataset.r:null;};

for(const f of examenes.sort()){
  const rel=path.relative(raiz,f);console.log(rel);
  const html=fs.readFileSync(f,'utf8').replace(/<script src="[^"]*"><\/script>/g,'');
  const abrir=()=>{const dom=new JSDOM(html,{url:'https://x.test/noatests/'+rel.replace('index.html',''),runScripts:'outside-only',pretendToBeVisual:true});const w=dom.window;const st={};
    Object.defineProperty(w,'localStorage',{value:{getItem:k=>st[k]??null,setItem:(k,v)=>st[k]=String(v),removeItem:k=>delete st[k],key:i=>Object.keys(st)[i],get length(){return Object.keys(st).length;}}});
    w.scrollTo=()=>{};w.Element.prototype.scrollIntoView=()=>{};w.requestAnimationFrame=()=>0;
    w.HTMLCanvasElement.prototype.getContext=()=>({clearRect(){},fillRect(){},save(){},restore(){},translate(){},rotate(){}});
    const dib=path.join(dir,'dibujos.js');if(fs.existsSync(dib))w.eval(fs.readFileSync(dib,'utf8'));
    w.eval(fs.readFileSync(path.join(raiz,'comun/examen.js'),'utf8'));return w;};
  let w;try{w=abrir();}catch(e){fallo('no carga: '+e.message);continue;}
  const d=w.document;const qs=[...d.querySelectorAll('.pregunta')];let n=0;
  if(qs.length!==10)fallo(qs.length+' preguntas, no 10');
  const nExp=d.querySelectorAll('.pregunta .explica').length;
  if(nExp&&nExp!==qs.length)fallo(nExp+' preguntas con explicación de '+qs.length);
  if(nExp){if(d.body.classList.contains('entregado'))fallo('las explicaciones se ven antes de entregar');const ex=qs[0].querySelector('.explica'),a=ex.textContent;ex.textContent='zzexplicazz';if(w.__noatestsLeer(qs[0]).includes('zzexplicazz'))fallo('la voz lee la explicación antes de entregar');ex.textContent=a;}
  d.querySelectorAll('.repasa').forEach(r=>{if(!r.querySelector('.repasa-cuerpo')||w.__noatestsLeerRepasa(r).length<100)fallo('el recuadro Repasa no se puede leer');r.querySelectorAll('.comic').forEach(c=>{if(!c.querySelector('svg'))fallo('Repasa: el cómic no se pinta');});});
  qs.forEach((q,k)=>{const P='pregunta '+(k+1)+': ';
    // dibujos: escena (posiciones) y cómic (letras)
    const esc=q.querySelector('.escena');const cosas={};
    if(esc){if(!esc.querySelector('.escena-celda'))fallo(P+'la escena no se pinta');
      esc.dataset.cosas.split(';').filter(Boolean).forEach(x=>{const [f,c,nn]=x.split(',');if(cosas[norm(nn)])fallo(P+nn+' repetido');cosas[norm(nn)]=[+f,+c];
        if(![...esc.querySelectorAll('.escena-nombre')].some(e=>e.textContent===nn))fallo(P+nn+' no se ve en la escena');});}
    const mapa={};q.querySelectorAll('.comic').forEach(c=>{const sv=c.querySelector('svg');if(!sv)return fallo(P+'el cómic no se pinta');const vis=[...sv.querySelectorAll('g.letra text')].map(t=>t.textContent);
      c.dataset.letras.split(';').forEach(x=>{const [L,v]=x.split('=');mapa[L]=v;if(!vis.includes(L))fallo(P+'la letra '+L+' no se ve');if(!(v in w.noatestsLengua.ELEMENTOS))fallo(P+v+' no es un elemento del cómic');});});
    if(/\bdibujo\b/i.test(q.querySelector('h2').textContent)&&!q.querySelector('.escena,.comic'))fallo(P+'habla de un dibujo y no lo tiene');
    q.querySelectorAll('.fila').forEach(fi=>{const r=respuestaDe(fi);const ds=fi.dataset;
      const ok=(esp,que)=>{n++;if(esp===undefined)return fallo(P+que+': no está en las tablas del libro');if(r==null)return fallo(P+que+': sin hueco');if(norm(r)!==norm(esp))fallo(P+que+': la respuesta es "'+r+'" y debería ser "'+esp+'"');};
      if(ds.inf)ok(INFN[norm(ds.inf)],'infinitivo de '+ds.inf);
      if(ds.esverbo)ok(ds.esverbo in ES_VERBO?(ES_VERBO[ds.esverbo]?'Sí':'No'):undefined,'¿es verbo '+ds.esverbo+'?');
      if(ds.conj){const t=ds.conj.slice(-2);ok({ar:'1.ª conjugación',er:'2.ª conjugación',ir:'3.ª conjugación'}[t],'conjugación de '+ds.conj);}
      if(ds.num){const [fo,inf]=ds.num.split('|');const pn=inf?personaNumero(fo,inf):PNN[norm(fo)];ok(pn?N[pn[1]]:undefined,'número de '+fo);}
      if(ds.per){const [fo,inf]=ds.per.split('|');const pn=inf?personaNumero(fo,inf):PNN[norm(fo)];ok(pn?pn[0]+'.ª persona':undefined,'persona de '+fo);}
      if(ds.esono){const ops=[...fi.querySelectorAll('.opcion')].map(o=>o.textContent);const son=ops.filter(o=>SONIDOS.has(limpiaOno(o)));n++;if(son.length!==1)fallo(P+'hay '+son.length+' onomatopeyas entre las opciones: '+ops.join(' / '));else if(norm(son[0])!==norm(r))fallo(P+'la onomatopeya es '+son[0]+' y la respuesta '+r);}
      if(ds.misteriosa){const [t,per,num]=ds.misteriosa.split('|');const ops=[...fi.querySelectorAll('.opcion')].map(o=>o.textContent);
        const val=ops.filter(o=>{const inf=FORMAS[norm(o)];if(!inf||!inf.endsWith(t))return false;const pn=personaNumero(o,inf);return pn&&pn[0]===+per&&N[pn[1]]===num;});n++;
        if(val.length!==1)fallo(P+'la palabra misteriosa tiene '+val.length+' soluciones');else if(norm(val[0])!==norm(r))fallo(P+'la palabra misteriosa es '+val[0]);}
      if(ds.pn)ok(PNN[norm(ds.pn)]?PNN[norm(ds.pn)][0]+'.ª persona del '+N[PNN[norm(ds.pn)][1]]:undefined,'persona de '+ds.pn);
      if(ds.animal){const a=ANIMALN[norm(ds.animal)];n++;if(!a)fallo(P+ds.animal+' no está en la tabla');else if(!norm(r).includes(norm(a)))fallo(P+ds.animal+' es de '+a+' y la respuesta es '+r);}
      if(ds.ono){const o=ONON[ONOK(ds.ono)];n++;if(!o)fallo(P+ds.ono+' no está en la tabla');else if(norm(r).replace(/[¡!]/g,'').trim()!==norm(o))fallo(P+ds.ono+' hace "'+o+'" y la respuesta es '+r);}
      if(ds.parte)ok(PARTEN[norm(ds.parte)],'parte de '+ds.parte);
      if(ds.voc){const ap=Object.keys(VOCN).find(a=>VOCN[a].includes(norm(ds.voc).replace(/ \(.*\)$/,'')));ok(ap,'apartado de '+ds.voc);}
      if(ds.pulgarcito){const t=norm(fi.textContent);const p=PULGARCITO.find(([re])=>re.test(t));ok(p&&p[1],'orden de Pulgarcito');}
      if(ds.lugar){const t=norm(ds.lugar);const x=LUGAR.find(([re])=>re.test(t));ok(x&&x[1],'parte de «'+ds.lugar.slice(0,30)+'»');}
      if(ds.posicion){const [a,b]=ds.posicion.split('|').map(norm);const A=cosas[a],B=cosas[b];let p;
        if(A&&B){if(A[1]===B[1]&&A[0]===B[0]-1)p='encima';else if(A[1]===B[1]&&A[0]===B[0]+1)p='debajo';else if(A[0]===B[0]&&A[1]===B[1]-1)p='a la izquierda';else if(A[0]===B[0]&&A[1]===B[1]+1)p='a la derecha';}
        ok(p,'posición de '+a+' respecto a '+b);if(!norm(fi.textContent).includes(a)||!norm(fi.textContent).includes(b))fallo(P+'la fila no nombra '+a+' y '+b);}
      if(ds.tiempo){const [f,inf]=ds.tiempo.split('|');const ts=tiemposDe(f,inf);ok(ts.length===1?ts[0]:undefined,'tiempo de '+f);}
      if(ds.expresion)ok(tiempoExpr(ds.expresion),'expresión '+ds.expresion);
      if(ds.defTiempo)ok(DEFT[norm(ds.defTiempo)],'definición de tiempo');
      if(ds.defSa)ok(DEFSA[norm(ds.defSa)],'definición de sinónimo/antónimo');
      if(ds.fraseTiempo){const [inf,ex]=ds.fraseTiempo.split('|');const t=tiempoExpr(ex);if(!norm(fi.textContent).startsWith(norm(ex)))fallo(P+'la frase no empieza por «'+ex+'»');
        const ops=[...fi.querySelectorAll('.opcion')].map(o=>o.textContent);const val=ops.filter(o=>{const ts=tiemposDe(o,inf);return ts.length===1&&ts[0]===t;});ok(val.length===1?val[0]:undefined,'verbo con «'+ex+'»');}
      if(ds.conjugaT){const [inf,p,t]=ds.conjugaT.split('|');ok(formaT(inf,p,t),inf+' con '+p+' en '+t);}
      if(ds.intruso){const tr=ds.intruso.split(';').map(x=>x.split('|'));const ts=tr.map(([f,inf])=>{const a=tiemposDe(f,inf);return a.length===1?a[0]:'?';});
        const u=tr.filter((x,k)=>ts.filter(t=>t===ts[k]).length===1);ok(u.length===1&&!ts.includes('?')?u[0][0]:undefined,'intruso');}
      if(ds.par){const [a,b]=ds.par.split('|');ok(esPar(SIN3,a,b)?'sinonimos':esPar(ANT3,a,b)?'antonimos':undefined,a+' y '+b);}
      if(ds.sin){const ops=fi.querySelector('.grupo')?[...fi.querySelectorAll('.opcion')].map(o=>o.textContent):[r];const val=ops.filter(o=>esPar(SIN3,ds.sin,o));ok(val.length===1?val[0]:undefined,'sinónimo de '+ds.sin);}
      if(ds.ant){const ops=fi.querySelector('.grupo')?[...fi.querySelectorAll('.opcion')].map(o=>o.textContent):[r];const val=ops.filter(o=>esPar(ANT3,ds.ant,o));ok(val.length===1?val[0]:undefined,'antónimo de '+ds.ant);}
      if(ds.orto){const [son,an,de]=ds.orto.split('|');const v=norm(de)[0];ok(son==='k'?('ei'.includes(v)?'qu':'c'):('ei'.includes(v)?'c':'z'),'sonido '+son+' en '+an+'_'+de);}
      if(ds.sonido){const m=norm(ds.sonido).match(/qu|c[ei]|c|z/);ok(m?(m[0]==='qu'||m[0]==='c'?'sonido k':'sonido z'):undefined,'sonido de '+ds.sonido);}
      if(ds.silabas){const sil=ds.silabas.split('|').map(norm);const pal=PALABRAS3.find(p=>sil.slice().sort().join()===sil.slice().sort().join()&&(function per(rest,acc){if(!rest.length)return acc===p;return rest.some((x,k)=>per(rest.filter((_,j)=>j!==k),acc+x));})(sil,''));
        ok(pal,'palabra de las sílabas '+ds.silabas);if(pal&&sil.join('')===pal)fallo(P+'las sílabas ya están en orden');}
      if(ds.lugarInversa){const ops=[...fi.querySelectorAll('.opcion')].map(o=>o.textContent);const parte=norm(ds.lugarInversa).replace(/[¿?]/g,'');
        const val=ops.filter(o=>{const x=LUGAR.find(([re])=>re.test(norm(o)));return x&&norm(x[1])===parte;});ok(val.length===1?val[0]:undefined,'frase para «'+ds.lugarInversa+'»');}
      if(ds.va){const t=norm(ds.va);const quien=t.split(':')[0];ok(/\bnarrador\b/.test(quien)?'cuadro de texto':/\bpiensa\b/.test(quien)?'bocadillo de pensamiento':/\b(dice|grita|pregunta|contesta)\b/.test(quien)?'bocadillo de dialogo':undefined,'dónde va «'+ds.va.slice(0,25)+'»');}
      if(ds.preguntaParte){const t=norm(ds.preguntaParte);ok(/donde ocurre|a quien/.test(t)?'Inicio':/que sucede/.test(t)?'Nudo':/como acaba/.test(t)?'Desenlace':undefined,'parte de «'+ds.preguntaParte+'»');}
      if(ds.comicParte){const t=norm(ds.comicParte);const x=COMIC3.find(([re])=>re.test(t));ok(x&&x[1],'parte del cómic');}
      if(ds.bocadillo)ok(BOC[ds.bocadillo],'bocadillo de '+ds.bocadillo);
      {const bb=[...fi.querySelectorAll('b')].find(x=>/^[A-Z]$/.test(x.textContent.trim()));if(bb&&q.querySelector('.comic')){const L=bb.textContent.trim();ok(mapa[L],'letra '+L+' del cómic');}}
      if(ds.conjuga){const [inf,pron]=ds.conjuga.split('|');const raizV=inf.slice(0,-2),t=inf.slice(-2);ok(TERM[t]&&TERM[t][pron]!==undefined?raizV+TERM[t][pron]:undefined,inf+' con '+pron);}
    });
    q.querySelectorAll('.grupo').forEach(g=>{const ops=[...g.querySelectorAll('.opcion')].map(o=>norm(o.textContent));if(!ops.includes(norm(g.dataset.r)))fallo(P+'la respuesta no está entre las opciones');if(new Set(ops).size!==ops.length)fallo(P+'opciones repetidas');});
  });
  const rellenar=(d,fallar)=>{d.querySelectorAll('input[data-r]').forEach(i=>i.value=i.dataset.r);
    d.querySelectorAll('.grupo').forEach((g,k)=>{const ops=[...g.querySelectorAll('.opcion')];(k===fallar?ops.find(o=>norm(o.textContent)!==norm(g.dataset.r)):ops.find(o=>norm(o.textContent)===norm(g.dataset.r))).click();});
    d.getElementById('corregir').click();return d.getElementById('r-nota').textContent;};
  const n1=rellenar(d,-1);if(!n1.startsWith('10,00'))fallo('con todo bien da '+n1);
  if(rellenar(abrir().document,0).startsWith('10,00'))fallo('con una mal sigue dando 10');
  if(!errores)console.log('  ✓ 10,00 · '+n+' respuestas recalculadas con las tablas del libro');
}
if(errores){console.error('\n'+errores+' error(es)');process.exit(1);}else console.log('\nTodo correcto ('+examenes.length+' ejercicios de lengua).');
