/* Dibujos para los ejercicios de Lengua. Se declaran en el HTML y se pintan al cargar.
   El dibujo sale de los mismos datos que la respuesta (los tests lo recalculan desde aquí).
   <div class="escena" data-filas="3" data-cols="4" data-cosas="0,1,pájaro;1,1,casa;1,2,conejo"></div>
        cuadrícula de un paisaje (fila 0 arriba, columna 0 a la izquierda) con un dibujo y su nombre en cada casilla.
        Sirve para «encima/debajo» (misma columna, casillas pegadas) y «a la izquierda/a la derecha» (misma fila, pegadas).
   <div class="comic" data-nombres="1"></div>  con números y la lista de nombres debajo
   <div class="comic" data-letras="A=viñeta;B=cuadro de texto;C=bocadillo de diálogo;D=bocadillo de pensamiento"></div>
        tira de dos viñetas con un cuadro de texto, un bocadillo de diálogo y uno de pensamiento; la letra va en cada elemento
*/
(function(){
'use strict';
const NS='http://www.w3.org/2000/svg';
function el(tag,attrs,parent){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e;}
function texto(s,x,y,t,attrs){const e=el('text',Object.assign({x,y,'font-family':'Arial, sans-serif','font-size':15,fill:'#333','text-anchor':'middle'},attrs||{}),s);e.textContent=t;return e;}
const norm=s=>String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/\s+/g,' ').trim();
function letras(div){return (div.dataset.letras||'').split(';').map(p=>p.trim()).filter(Boolean).map(p=>{const i=p.indexOf('=');return {letra:p.slice(0,i).trim(),valor:p.slice(i+1).trim()};});}
function letraDe(div,valor){const l=letras(div).find(x=>norm(x.valor)===norm(valor));return l?l.letra:null;}
function letra(s,x,y,L){const g=el('g',{class:'letra'},s);el('circle',{cx:x,cy:y,r:17,fill:'#fff',stroke:'#e4452c','stroke-width':3},g);texto(g,x,y+7,L,{'font-size':21,'font-weight':'bold',fill:'#e4452c'});return g;}

// ---------- Escena para las palabras de posición ----------
const COSAS={'pájaro':'🐦','casa':'🏠','conejo':'🐇','árbol':'🌳','roca':'🪨','flor':'🌸','nube':'☁️','seta':'🍄','zorro':'🦊','sol':'☀️','barca':'⛵','pez':'🐟','tortuga':'🐢','silla':'🪑','perro':'🐕','mariposa':'🦋'};
function dibujarEscena(div){
  const F=+div.dataset.filas||3,C=+div.dataset.cols||4;
  const t=document.createElement('div');t.className='escena-rejilla';t.style.gridTemplateColumns=`repeat(${C},1fr)`;t.setAttribute('aria-hidden','true');
  const celdas={};(div.dataset.cosas||'').split(';').filter(Boolean).forEach(p=>{const [f,c,n]=p.split(',').map(x=>x.trim());celdas[f+','+c]=n;});
  for(let f=0;f<F;f++)for(let c=0;c<C;c++){const d=document.createElement('div');d.className='escena-celda'+(f===F-1?' suelo':'');const n=celdas[f+','+c];
    if(n){const e=document.createElement('span');e.className='escena-emoji';e.textContent=COSAS[n]||'❓';const b=document.createElement('span');b.className='escena-nombre';b.textContent=n;d.appendChild(e);d.appendChild(b);}
    t.appendChild(d);}
  div.appendChild(t);
}

// ---------- Tira de cómic con sus elementos ----------
const ELEMENTOS={'viñeta':[262,168],'cuadro de texto':[160,36],'bocadillo de diálogo':[150,140],'bocadillo de pensamiento':[388,96]};
function dibujarComic(div){
  const W=460,H=280;const s=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',style:`max-width:${W}px;display:block;margin:8px auto`});
  el('rect',{x:0,y:0,width:W,height:H,rx:10,fill:'#fff'},s);
  // dos viñetas
  [[10,10],[236,10]].forEach(([x,y])=>{el('rect',{x,y,width:214,height:260,fill:'#eef7ff',stroke:'#333','stroke-width':4},s);el('rect',{x:x+2,y:y+200,width:210,height:58,fill:'#bfe3a0'},s);});
  // cuadro de texto (arriba de la primera viñeta)
  el('rect',{x:14,y:14,width:150,height:44,fill:'#ffe9a8',stroke:'#c79a1e','stroke-width':2},s);
  texto(s,89,33,'En un bosque,',{'font-size':16});texto(s,89,52,'una mañana…',{'font-size':16});
  // personajes
  const p1=texto(s,70,222,'🐻',{'font-size':54});const p2=texto(s,160,226,'🦊',{'font-size':46});const p3=texto(s,330,222,'🐻',{'font-size':54});
  [p1,p2,p3].forEach(x=>x.setAttribute('role','img'));
  // bocadillo de diálogo (del zorro)
  el('ellipse',{cx:150,cy:110,rx:60,ry:30,fill:'#fff',stroke:'#333','stroke-width':2.5},s);
  el('path',{d:'M150,138 L160,170 L170,136',fill:'#fff',stroke:'#333','stroke-width':2.5},s);el('rect',{x:146,y:131,width:26,height:8,fill:'#fff'},s);
  texto(s,150,117,'¡Hola, oso!',{'font-size':18});
  // bocadillo de pensamiento (del oso, segunda viñeta)
  [[300,52,26],[330,40,30],[366,44,28],[392,60,22],[362,72,28],[322,74,26]].forEach(([cx,cy,r])=>el('circle',{cx,cy,r,fill:'#fff',stroke:'#333','stroke-width':2.5},s));
  [[300,52,24],[330,40,28],[366,44,26],[392,60,20],[362,72,26],[322,74,24]].forEach(([cx,cy,r])=>el('circle',{cx,cy,r,fill:'#fff'},s));
  texto(s,346,64,'¡Qué hambre!',{'font-size':17});
  [[330,112,7],[324,128,5],[320,142,3.5]].forEach(([cx,cy,r])=>el('circle',{cx,cy,r,fill:'#fff',stroke:'#333','stroke-width':2},s));
  for(const e in ELEMENTOS){const L=letraDe(div,e);if(L)letra(s,ELEMENTOS[e][0],ELEMENTOS[e][1],L);}
  // con data-nombres: un número azul en cada elemento y, debajo, la lista con sus nombres (para repasar)
  if(div.dataset.nombres){const ul=document.createElement('ol');ul.className='leyenda-comic';let n=0;
    for(const e in ELEMENTOS){n++;const [x,y]=ELEMENTOS[e];el('circle',{cx:x,cy:y,r:16,fill:'#2471a3',stroke:'#fff','stroke-width':2},s);texto(s,x,y+6,String(n),{'font-size':19,'font-weight':'bold',fill:'#fff'});
      const li=document.createElement('li');li.textContent=e;ul.appendChild(li);}
    div.appendChild(s);div.appendChild(ul);return;}
  div.appendChild(s);
}

document.querySelectorAll('.escena').forEach(dibujarEscena);
document.querySelectorAll('.comic').forEach(dibujarComic);
window.noatestsLengua={COSAS,ELEMENTOS};
})();
