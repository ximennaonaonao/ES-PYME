"use strict";
const D = window.ATLAS;
const asset = path => window.ATLAS_ASSETS?.[path] || D.charts[path] || path;
const $ = id => document.getElementById(id);
const esc = s => String(s).replaceAll("&","&amp;").replaceAll("<","&lt;")
  .replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;");
const na = '<span class="na">no consta</span>';
const fmt = (val, n=1) => val == null ? "no consta" : val.toLocaleString("es-ES",
  {minimumFractionDigits:n, maximumFractionDigits:n, useGrouping:"always"});
const pct = n => fmt(100*n,2).replace(/,00$/,"").replace(/(,\d)0$/,"$1") + " %";
const millions = n => n == null ? "no consta" : n>0 && n<50000 ? "<0,1" : fmt(n/1e6);
const dateStr = d => d ? new Date(d+"T00:00:00Z").toLocaleDateString("es-ES",
  {day:"numeric",month:"short",year:"numeric",timeZone:"UTC"}) : "no consta";
const fold = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
const palette = {"UE-27":"#009584","América Latina":"#e8862b","CCG":"#9756cc","Asia":"#4279df"};
const color = region => palette[region] || "#65788a";
const dot = name => '<i class="dot" style="background:'+color(name)+'"></i>';
const flag = m => '<span class="flag" aria-hidden="true">'+Array.from(m.iso2,
  c=>String.fromCodePoint(c.charCodeAt(0)+127397)).join("")+'</span>';
const paths = {
  download:"M12 3v12m-5-5 5 5 5-5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4",
  compass:"M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM16.3 7.7l-2.6 6-6 2.6 2.6-6Z",
  sliders:"M3 6h4m4 0h10M3 12h10m4 0h4M3 18h5m4 0h9M7 6a2 2 0 1 0 4 0 2 2 0 0 0-4 0M13 12a2 2 0 1 0 4 0 2 2 0 0 0-4 0M8 18a2 2 0 1 0 4 0 2 2 0 0 0-4 0",
  book:"M12 6q-4-3-10-1v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14",
  calendar:"M4 5h16q1 0 1 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 1-2Zm3-2v4m10-4v4M3 10h18",
  general:"m12 3 10 5-10 5L2 8Zm-10 9 10 5 10-5M2 16l10 5 10-5",
  robotica:"M7 7h10q4 0 4 4v6q0 3-3 3H6q-3 0-3-3v-6q0-4 4-4Zm5 0V3H9M8.5 12v2m7-2v2M1 12v3m22-3v3",
  asistiva:"M20.5 5.2c-2.6-2.5-6.2-1.6-8.5 1-2.3-2.6-5.9-3.5-8.5-1C-.9 9.5 5 15 12 21c7-6 12.9-11.5 8.5-15.8ZM5 12h4l2-3 2 6 2-3h4",
  dispositivos:"M6 4h12q2 0 2 2v12q0 2-2 2H6q-2 0-2-2V6q0-2 2-2Zm2 0V1m8 3V1M8 23v-3m8 3v-3M1 8h3m-3 8h3M20 8h3m-3 8h3M9 9h6v6H9Z",
  globe:"M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM2 12h20M12 2c-5.7 5-5.7 15 0 20 5.7-5 5.7-15 0-20Z",
  down:"m6 9 6 6 6-6", right:"m9 6 6 6-6 6",left:"m15 6-6 6 6 6",close:"m6 6 12 12M6 18 18 6",
  info:"M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 11v5m0-9v.4",
  arrowdown:"M12 4v16m-6-6 6 6 6-6",arrowup:"M12 20V4m-6 6 6-6 6 6",
  sort:"m8 9 4-4 4 4m-8 6 4 4 4-4",search:"M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0ZM16 16l5 5",
  bubbles:"M11 15a4 4 0 1 1-8 0 4 4 0 0 1 8 0Zm11-6a6 6 0 1 1-12 0 6 6 0 0 1 12 0Zm-3 10a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z",
  external:"M13 4h7v7m0-7L10 14m0-9H5q-2 0-2 2v12q0 2 2 2h12q2 0 2-2v-5"
};
function icon(name) {
  return `<svg class="ico" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name]||paths.general}"/></svg>`;
}
const titles = {mercados:"Atractivo de mercados", sensibilidad:"Sensibilidad del índice", metodologia:"Metodología y fuentes"};
let tab = "mercados", sector = "general", variable = "", change = 20;
let page = 1, order = "rank", dir = 1, rows = [], scenario;
const profile = () => D.profiles[sector];
const PAGE = 10;
const variables = p => [...new Set(p.scenarios.map(s=>s.key))];
const titleOf = k => k==="imports" ? "Importaciones · todas las partidas" : k.startsWith("hs_") ? D.meta[k].series + " · " + D.meta[k].label : D.meta[k].label;
const rankSort = (a,b) => (a.rank??Infinity)-(b.rank??Infinity) || a.iso3.localeCompare(b.iso3);
const bar = width => `<span class="track"><i style="width:${width}%"></i></span>`;
const range = m => m.rank==null ? na : m.best===m.worst ? m.best : m.best+"–"+m.worst;
const delta = n => n==null ? na : n===0 ? "0" :
  `<b class="${n>0?"gain":"loss"}">${n>0?"+":"−"}${Math.abs(n)}</b>`;
function updateRows(){
  const p = profile();
  if (!variables(p).includes(variable)) variable = variables(p)[0];
  scenario = p.scenarios.find(s=>s.key===variable && s.change===change);
  rows = Object.values(D.markets).filter(m=>!$("region").value || m.region===$("region").value)
    .map(m=>{
      const r = p.rows[m.iso3], v = scenario.rows[m.iso3];
      return {...m,...r,gdp:m.obs.gdp.value,newRank:v.rank,newScore:v.score,
        gain:r.rank==null?null:r.rank-v.rank,spread:r.rank==null?null:r.worst-r.best};
    }).sort(rankSort);
}

function showPlot(){
  if(tab!=="mercados") return;
  const host=$("scatter"), w=host.clientWidth, h=host.clientHeight;
  const valid=rows.filter(m=>m.gdp>0 && m.score!=null && m.imports!=null);
  if(!valid.length){host.innerHTML='<p class="empty">No hay puntos con datos completos.</p>';return;}
  const narrow=w<510, l=narrow?44:54, r=w-20, t=23, b=h-48;
  const min=Math.min(2000,...valid.map(m=>m.gdp))*.92, max=Math.max(160000,...valid.map(m=>m.gdp))*1.025;
  const x = n => l+(r-l)*Math.log(n/min)/Math.log(max/min), y = n => b-(b-t)*n/100;
  const peak=Math.max(1,...valid.map(m=>m.imports));
  const points=valid.map(m=>({m,x:x(m.gdp),y:y(m.score),r:4+(narrow?7:11)*Math.sqrt(m.imports/peak)}));
  let svg=`<svg width="${w}" height="${h}" role="group" aria-label="Índice por PIB por habitante e importaciones">`;
  const line = (x1,y1,x2,y2)=>`<path d="M${x1} ${y1}L${x2} ${y2}" stroke="#dce4e9" stroke-dasharray="3 4"/>`;
  for(let n=0;n<=100;n+=20) svg+=line(l,y(n),r,y(n))+`<text x="${l-10}" y="${y(n)+4}" text-anchor="end">${n}</text>`;
  const ticks=narrow?[2500,10000,40000,160000]:[2500,5000,10000,20000,40000,80000,160000];
  ticks.forEach(n=>{svg+=line(x(n),t,x(n),b)+`<text x="${x(n)}" y="${b+19}" text-anchor="middle">${fmt(n,0)}</text>`;});
  svg+=`<text class="axis" text-anchor="middle" transform="translate(13 ${(b+t)/2}) rotate(-90)">Índice de atractivo</text>
    <text class="axis" text-anchor="middle" x="${(l+r)/2}" y="${h-4}">PIB por habitante (USD) · escala log.</text>`;
  for(const p of [...points].sort((a,b)=>b.r-a.r)){
    const m=p.m;
    svg+=`<circle data-iso="${m.iso3}" role="button" tabindex="0"
      aria-label="${esc(m.market)}, índice ${fmt(m.score)}" cx="${p.x}" cy="${p.y}" r="${p.r}"
      fill="${color(m.region)}" fill-opacity=".79" stroke="${m.iso3==='ESP'?'#243745':'white'}" stroke-width="1.4"/>`;
  }
  // Etiquetar mercados destacados sin tapar otras etiquetas o centros.
  const boxes=[];
  const priority=[points[0],...Object.keys(palette).map(k=>points.find(p=>p.m.region===k)),
    ...[...points].sort((a,b)=>b.r-a.r)];
  for(const p of new Set(priority)){
    if(!p||boxes.length>=(narrow?4:9)) continue;
    const label=p.m.market, tw=label.length*6.6+5;
    const offsets=[[p.r+4,0],[-tw-p.r-3,0],[-tw/2,-p.r-9],[-tw/2,p.r+10]];
    for(const [dx,dy] of offsets){
      const X=p.x+dx,Y=p.y+dy,R=X+tw;
      if(X<l || R>w-2 || Y<8 || Y>b-6) continue;
      if(boxes.some(q=>Y>q.y-19&&Y<q.y+19&&X<q.r+5&&R>q.x-5)) continue;
      if(points.some(q=>q!==p&&Math.abs(q.y-Y)<q.r+6&&q.x+q.r>X-1&&q.x-q.r<R+1)) continue;
      boxes.push({x:X,y:Y,r:R});
      svg+=`<text class="label" x="${X+tw/2}" text-anchor="middle" y="${Y+4}">${esc(label)}</text>`;
      break;
    }
  }
  host.innerHTML=svg+"</svg>";
}
function tooltip(e){
  const node=e.target.closest("circle[data-iso]");
  if(!node) return;
  const m=rows.find(m=>m.iso3===node.dataset.iso), tip=$("tooltip");
  tip.innerHTML=`<strong>${esc(m.market)}</strong><br>Índice · ${fmt(m.score,2)}
    <br>PIB/hab. · ${fmt(m.gdp,0)} USD<br>Importaciones · ${esc(millions(m.imports))} M USD`;
  tip.hidden=false;
  const box=node.getBoundingClientRect();
  tip.style.left=Math.max(5,Math.min(innerWidth-tip.offsetWidth-7,box.right+7))+"px";
  tip.style.top=Math.max(5,Math.min(innerHeight-tip.offsetHeight-7,box.top-30))+"px";
}
function hideTip(){$("tooltip").hidden=true;}
function explorer(){
  $("legend").innerHTML=Array.from(new Set(rows.map(m=>m.region)))
    .map(r=>`<span>${dot(r)}${esc(r)}</span>`).join("");
  $("size-note").textContent="Tamaño según importaciones de "+D.tradeYear+" (USD)";
  $("top").innerHTML=rows.filter(m=>m.rank!=null).slice(0,5).map(m=>
    `<button class="leader" data-iso="${m.iso3}"><span class="pos">${m.rank}</span>${flag(m)}
    <span class="name">${esc(m.market)}</span><strong>${fmt(m.score,2)}</strong>${bar(m.score)}</button>`
  ).join("")||'<p class="empty">No hay destinos con índice.</p>';
  showPlot();
}
function sensitivity(){
  const p=profile();
  $("variable").innerHTML=variables(p).map(k=>
    `<option value="${k}">${esc(titleOf(k))}</option>`).join("");
  $("variable").value=variable;
  for(const el of $("changes").children) el.setAttribute("aria-pressed",Number(el.dataset.change)===change);
  const moved=rows.filter(m=>m.gain).sort((a,b)=>Math.abs(b.gain)-Math.abs(a.gain));
  const ranked=rows.filter(m=>m.rank!=null);
  $("experiment").innerHTML=`El peso de <b>${esc(titleOf(variable))}</b> pasa del ${pct(scenario.baseWeight)} al
    ${pct(scenario.weight)} tras reajustar el total. Cambian de puesto <b>${moved.length} de ${ranked.length}</b> destinos.`;
  $("movers").innerHTML=moved.slice(0,4).map(m=>`<button data-iso="${m.iso3}">
    ${flag(m)}<b>${esc(m.market)}</b><span>${m.rank} → ${m.newRank}</span>${delta(m.gain)}</button>`).join("")
    || '<p class="muted">Ningún destino cambia de puesto en este escenario.</p>';
}

function table(){
  $("tabla").dataset.view=tab;
  const columns = [
    ["rank",tab==="mercados"?"#":"Base","",m=>m.iso3==="ESP"?"Ref.":m.rank??na],
    ["market","Mercado","",m=>`<button data-iso="${m.iso3}" class="cellmarket">${flag(m)}${esc(m.market)}</button>`]
  ];
  if(tab==="mercados"){
    columns.push(
      ["region","Región","",m=>`<span class="tag">${dot(m.region)}${esc(m.region)}</span>`],
      ["score","Índice","",m=>m.score==null?na:`<div class="index">${fmt(m.score,2)}${bar(m.score)}</div>`],
      ["imports","Importaciones (M USD)","num",m=>m.imports==null?na:esc(millions(m.imports))],
      ["gdp","PIB/hab. (USD)","num",m=>m.gdp==null?na:fmt(m.gdp,0)]
    );
  }else{
    columns.push(
      ["newRank","Nuevo puesto","center",m=>m.newRank??na],
      ["gain","Puestos ganados","center",m=>delta(m.gain)],
      ["score","Índice base","num",m=>fmt(m.score,2)],
      ["newScore","Nuevo índice","num",m=>fmt(m.newScore,2)]
    );
  }
  columns.push(["spread","Rango ±20 %","center",range]);
  $("columns").innerHTML="<tr>"+columns.map(([key,label,style])=>
    `<th class="${style}" scope="col" aria-sort="${order===key?(dir===1?"ascending":"descending"):"none"}">
    <button data-sort="${key}" aria-label="Ordenar por ${key==="rank"?"puesto":key==="spread"?"amplitud del rango":label}">${label}
    ${icon(order===key?(dir===1?"arrowup":"arrowdown"):"sort")}</button></th>`
  ).join("")+'<th aria-label="Ficha"></th></tr>';
  const keyword=fold($("query").value.trim());
  const shown=rows.filter(m=>fold(m.market+" "+m.iso3).includes(keyword)).sort((a,b)=>{
    const x=a[order],y=b[order];
    if(x==null||y==null) return (x==null)-(y==null)||rankSort(a,b);
    return dir*(typeof x==="string"?x.localeCompare(y,"es"):x-y)||rankSort(a,b);
  });
  const start=(page-1)*PAGE, pages=Math.ceil(shown.length/PAGE);
  $("tabletitle").textContent=tab==="mercados"?"Clasificación de mercados":"Cambios de posición";
  $("count").textContent=shown.length;
  $("results").innerHTML=shown.slice(start,start+PAGE).map(m=>
    `<tr data-iso="${m.iso3}">${columns.map(([, ,style,cell])=>`<td class="${style}">${cell(m)}</td>`).join("")}
    <td>${icon("right")}</td></tr>`).join("")||
    '<tr><td class="empty" colspan="8">No hay mercados que coincidan con la búsqueda.</td></tr>';
  $("range").textContent=shown.length===1?"1 mercado":shown.length?`${start+1}–${Math.min(start+PAGE,shown.length)} de ${shown.length} mercados`:"0 mercados";
  $("pages").innerHTML=pages<=1?"":`<button data-num="${page-1}" aria-label="Anterior" ${page===1?"disabled":""}>${icon("left")}</button>`+
    Array.from({length:pages},(_,i)=>i+1).filter(n=>innerWidth>=620||Math.abs(n-page)<=1)
      .map(n=>`<button data-num="${n}" ${n===page?'aria-current="page"':''}>${n}</button>`).join("")+
      `<button data-num="${page+1}" aria-label="Siguiente" ${page===pages?"disabled":""}>${icon("right")}</button>`;
  $("notes").innerHTML=`Los puestos son globales. El rango recoge el mejor y el peor puesto al variar cada peso un ±20 %.
    España es la referencia nacional. «no consta» indica que falta información o que el puesto no se aplica.
    <a href="#metodologia">Consultar el método</a>`;
}

function detail(iso){
  const p=profile(), m=D.markets[iso], r=p.rows[iso];
  const missing=Object.keys(p.weights).filter(k=>m.pct[k]==null).map(k=>esc(titleOf(k)));
  const stat=(label,value)=>`<div><span>${label}</span><strong>${value}</strong></div>`;
  const list=Object.entries(D.meta).map(([k,meta])=>{
    const v=m.obs[k], active=p.weights[k], value=v.value;
    const digits=k==="gdp"?0:k.startsWith("hs_")?3:2;
    const diagnostic=v.status==="error"?" · Error de consulta":v.flags?" · Marca OCDE "+esc(v.flags):"";
    const source=`<a href="${esc(meta.url)}" target="_blank" rel="noopener">${esc(meta.source)} ${icon("external")}</a>`;
    return `<div class="observation">
      <div><b>${esc(meta.label)}</b><small>${esc(meta.series)} · ${active?"Peso "+pct(active):"Contexto"}</small></div>
      <div class="value">${value==null?na:fmt(value,digits)+" "+(meta.unit==="1–5"?"/ 5":esc(meta.unit))}<small>${v.year??"no consta"}${diagnostic}</small></div>
      <div class="trace">${source} · Consulta del ${dateStr(v.retrieved)}
        ${active && r.score!=null?" · Aporta "+fmt(active*m.pct[k],2)+" puntos":""}</div>
    </div>`;
  }).join("");
  const scenarioRows=variables(p).map(k=>{
    const pair = p.scenarios.filter(s=>s.key===k);
    return `<tr><td>${esc(titleOf(k))}</td>${pair.map(s=>`<td>${s.rows[iso].rank??na}</td>`).join("")}</tr>`;
  }).join("");
  $("sheet").innerHTML=`
    <h2 id="detail-title">${flag(m)}${esc(m.market)}</h2>
    <p class="muted">${esc(m.region)} · ${iso} · ${esc(p.label)}</p>
    <div class="stats">${stat("Puesto global",iso==="ESP"?"Ref.":r.rank??na)}${stat("Índice / 100",fmt(r.score,2))}${stat("Rango ±20 %",range(r))}</div>
    ${missing.length?`<p class="alert">Índice no disponible. Faltan datos comparables de ${missing.join(", ")}.</p>`:""}
    ${iso==="ESP"?'<p class="muted">España se utiliza como referencia y queda fuera de los puestos de exportación.</p>':""}
    <h3>Indicadores y fuentes</h3>${list}
    ${r.rank!=null?`<h3>Puesto al variar cada peso</h3><table class="scenario-table"><thead><tr><th>Indicador</th><th>−20 %</th><th>+20 %</th></tr></thead>
      <tbody>${scenarioRows}</tbody></table>`:""}
    <p class="muted">Cada enlace abre la consulta original. Busca ${iso} en la respuesta. Las cifras se muestran redondeadas.</p>`;
  hideTip();
  $("detail").showModal();
  $("detail").scrollTop=0;
}

function method(){
  const p=profile();
  const items=Object.entries(D.meta).map(([key,meta])=>{
    const count=Object.values(D.markets).filter(m=>m.obs[key].value!=null).length;
    return `<div class="weight"><div><b>${esc(meta.label)}</b><small><a target="_blank" rel="noopener" href="${esc(meta.url)}">${esc(meta.source)} · ${esc(meta.series)} ${icon("external")}</a> · ${esc(meta.unit)} · ${count} mercados</small></div>
      <strong>${p.weights[key]?pct(p.weights[key]):"Contexto"}</strong></div>`;
  }).join("");
  $("view-metodologia").innerHTML=`
    <div class="panel"><h2>Cómo interpretar el índice</h2>
    <h3>1. Preselección de mercados</h3>
    <p>Comparamos la capacidad de compra, la demografía, el gasto sanitario y la logística con datos del Banco Mundial.
    Usamos la última observación disponible por serie y mercado entre ${D.start} y ${D.end}.
    Los dos indicadores logísticos se solapan parcialmente.</p>
    <h3>2. Demanda por producto</h3>
    <p>UN Comtrade recoge las importaciones de cada mercado desde el mundo en ${D.tradeYear}, en USD corrientes.
    El gráfico suma las partidas del perfil. El índice puntúa cada partida por separado. Los códigos agrupan productos diversos,
    especialmente el 8543. La cifra no equivale a ventas accesibles para una pyme.</p>
    <h3>3. Cálculo y cobertura</h3>
    <p>Ordenamos cada variable de menor a mayor y calculamos su percentil entre los mercados con datos, incluida España.
    Los empates reciben el rango medio. La media ponderada de estos percentiles da el índice de 0 a 100.
    Sin todos los indicadores activos, el índice figura como «no consta». España no recibe puesto.</p>
    <h3>4. Sensibilidad y decisión</h3>
    <p>Probamos por separado un aumento y una reducción del 20 % relativo en cada peso activo, y reajustamos el total al 100 %.
    Si hay varias partidas, también variamos el peso de todas las importaciones como bloque. Los filtros conservan los puestos globales. Contrasta los candidatos con compradores, canales, reembolso, requisitos técnicos
    y costes de posventa antes de elegir un destino.</p>
    <p><a href="https://doi.org/10.1177/1069031X9400200103" target="_blank" rel="noopener">Kumar, Stam y Joachimsthaler (1994) ${icon("external")}</a></p></div>
    <div class="panel"><h2>Pesos de ${esc(p.label).toLocaleLowerCase("es")}</h2>
    <p>Los pesos reflejan hipótesis comerciales editables en YAML. Las variables de contexto no intervienen en el cálculo.</p>
    ${items}<p>La OCDE mide el gasto por habitante en USD ajustados por paridad del poder adquisitivo. Las marcas P, B y D indican dato provisional, ruptura de serie y definición diferente.</p></div>`;
}

function render(){
  updateRows();
  hideTip();
  const ranked=rows.filter(r=>r.rank!=null).length;
  $("title").textContent=titles[tab];
  document.title=titles[tab]+" · Atlas";
  $("subtitle").textContent={
    mercados:`${rows.length} mercados analizados  ·  ${ranked} destinos clasificados  ·  Importaciones de ${D.tradeYear}`,
    sensibilidad:`${profile().scenarios.length} escenarios  ·  ${ranked} destinos clasificados  ·  Variación relativa de ±20 %`,
    metodologia:"De la preselección macroeconómica a la evaluación del producto y del canal de venta."
  }[tab];
  for(const node of document.querySelectorAll("nav a")){
    if(node.dataset.page===tab) node.setAttribute("aria-current","page");
    else node.removeAttribute("aria-current");
  }
  for(const node of $("sectors").children) node.setAttribute("aria-pressed",node.dataset.sector===sector);
  for(const key in titles) $("view-"+key).hidden=key!==tab;
  for(const id of ["region-picker","tabla","notes"]) $(id).hidden=tab==="metodologia";
  const file=tab==="sensibilidad"?"sensitivity.csv":"markets.csv";
  $("download").href=asset(file);
  $("download").download=file;
  $("download").title=tab==="sensibilidad"?"Todos los escenarios y perfiles":"Todos los mercados, perfiles y fuentes";
  $("chart-downloads").innerHTML=["ranking","sensibilidad"].map((k,i)=>
    `<a href="${asset("charts/"+sector+"/"+k+".svg")}" download="${k}-${sector}.svg">${icon("download")}${i?"Sensibilidad":"Clasificación"} SVG</a>`).join("");
  if(tab==="metodologia") method();
  else {
    if(tab==="mercados") explorer();
    else sensitivity();
    table();
  }
}
function go(){
  const dest=location.hash.slice(1);
  tab=Object.hasOwn(titles,dest)?dest:"mercados";
  page=1;order="rank";dir=1;
  $("query").value="";
  render();
  window.scrollTo(0,0);
}
function init(){
  document.querySelectorAll("[data-icon]").forEach(node=>node.outerHTML=icon(node.dataset.icon));
  $("sectors").innerHTML=Object.entries(D.profiles).map(([key,p])=>
    `<button data-sector="${key}">${icon(key)}${esc(p.label)}</button>`).join("");
  for(const name of new Set(Object.values(D.markets).map(m=>m.region))) $("region").add(new Option(name,name));
  $("asof").textContent="Consulta del "+(D.dates.length>1?dateStr(D.dates[0])+" al ":"")+dateStr(D.dates.at(-1));
  if(Object.values(D.markets).some(m=>Object.values(m.obs).some(o=>o.status==="error"))){
    $("warning").textContent="Algunas consultas fallaron. Sus valores figuran como «no consta». Consulta las fichas para ver el detalle.";
    $("warning").hidden=false;
  }
  $("region").onchange=()=>{page=1;render();};
  $("variable").onchange=e=>{variable=e.target.value;page=1;render();};
  $("query").oninput=()=>{page=1;table();};
  $("info").onclick=()=>{
    $("plot-help").hidden=!$("plot-help").hidden;
    $("info").setAttribute("aria-expanded",!$("plot-help").hidden);
  };
  $("all").onclick=e=>{
    e.preventDefault(); page=1;order="rank";dir=1;$("query").value="";table();
    $("tabla").scrollIntoView();$("query").focus({preventScroll:true});
  };
  $("scatter").addEventListener("pointerover",tooltip);
  $("scatter").addEventListener("focusin",tooltip);
  for(const name of ["pointerout","focusout"]) $("scatter").addEventListener(name,hideTip);
  $("scatter").onkeydown=e=>{
    if((e.key==="Enter"||e.key===" ")&&e.target.dataset.iso){e.preventDefault();detail(e.target.dataset.iso);}
  };
  $("detail").querySelector("button").onclick=()=>$("detail").close();
  $("detail").onclick=e=>{if(e.target===$("detail")&&e.clientX<$("detail").getBoundingClientRect().left) $("detail").close();};
  document.addEventListener("click",e=>{
    if(!e.target.closest("#info, #plot-help")){$("plot-help").hidden=true;$("info").setAttribute("aria-expanded",false);}
    const node=e.target.closest("[data-sector],[data-sort],[data-num],[data-iso],[data-change]");
    if(!node) return;
    const a=node.dataset;
    if(a.iso) detail(a.iso);
    else if(a.sector){sector=a.sector;page=1;render();}
    else if(a.change){change=Number(a.change);page=1;render();}
    else if(a.sort){
      dir=order===a.sort?-dir:(["rank","market","region","newRank"].includes(a.sort)?1:-1);
      order=a.sort;page=1;table();
    }else if(a.num){page=Number(a.num);table();$("tabla").scrollIntoView();}
  });
  window.addEventListener("hashchange",go);
  window.addEventListener("scroll",hideTip,{passive:true});
  new ResizeObserver(showPlot).observe($("scatter"));
  go();
}
init();
