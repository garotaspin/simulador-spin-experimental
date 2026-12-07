import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Explorando o spin",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .block-container {
        max-width: 1500px;
        padding-top: 1rem;
        padding-bottom: .5rem;
    }
    header[data-testid="stHeader"] { height: 2.5rem; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

APP = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
:root {
  --ink:#202b3c; --muted:#64748b; --line:#e2e8f0; --red:#c43d50;
  --blue:#2878c8; --green:#15966b; --gold:#f0a51b; --panel:#ffffff;
  --soft:#f7f9fc;
}
* {box-sizing:border-box}
body {margin:0; font-family:Arial, sans-serif; color:var(--ink); background:#fff}
h1 {font-size:27px; margin:0 0 5px; letter-spacing:-.4px}
.subtitle {font-size:13px; color:var(--muted); margin-bottom:15px}
h2 {font-size:17px; margin:0 0 12px}
h3 {font-size:14px; margin:0 0 9px}
.layout {display:grid; grid-template-columns:minmax(260px, .82fr) minmax(460px, 1.55fr); gap:16px; align-items:stretch}
.card {background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:15px 17px}
.controls {display:flex; flex-direction:column; gap:13px}
.section {padding-bottom:12px; border-bottom:1px solid var(--line)}
.section:last-child {border:0; padding-bottom:0}
.range-head {display:flex; justify-content:space-between; align-items:center; font-size:13px; margin-bottom:5px}
.value {font-weight:700; color:var(--red); font-variant-numeric:tabular-nums}
input[type=range] {width:100%; accent-color:var(--red); cursor:pointer; margin:3px 0}
.hint {font-size:11px; color:var(--muted); line-height:1.35; margin-top:2px}
.axis-options {display:flex; gap:18px; margin:7px 0 12px; font-size:13px}
.axis-options label {display:flex; gap:5px; align-items:center; cursor:pointer}
input[type=radio] {accent-color:var(--red)}
.prob-row {margin:9px 0 10px}
.prob-label {display:flex; justify-content:space-between; font-size:12px; margin-bottom:5px}
.track {height:8px; background:#edf1f6; border-radius:20px; overflow:hidden}
.fill {height:100%; background:var(--blue); border-radius:20px; transition:width .15s}
button {border:0; border-radius:7px; padding:9px 12px; font-size:13px; cursor:pointer; width:100%; margin-top:6px}
.primary {background:var(--red); color:white; font-weight:700}
.secondary {background:#eef2f7; color:#263449}
button:disabled {opacity:.45; cursor:not-allowed}
.sphere-card {display:flex; flex-direction:column; min-width:0}
#bloch {width:100%; height:440px; min-height:400px}
.caption {font-size:11px; color:var(--muted); text-align:center; line-height:1.4; margin-top:1px}
.bottom {display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-top:14px}
.equation {font-family:Georgia,serif; font-size:19px; text-align:center; margin:8px 0 10px}
.data {font-size:13px; line-height:1.65}
.data strong {font-variant-numeric:tabular-nums}
.history {font-size:12px; line-height:1.55; max-height:128px; overflow:auto}
.empty {font-size:12px; color:var(--muted); background:var(--soft); padding:10px; border-radius:7px}
.note {font-size:11px; color:var(--muted); margin-top:10px}
.status {font-size:11px; color:var(--muted); min-height:14px; margin-top:4px}
@media (max-width:850px) {
 .layout {grid-template-columns:1fr}
 #bloch {height:390px; min-height:360px}
 .bottom {grid-template-columns:1fr}
 h1 {font-size:23px}
}
</style>
</head>
<body>
  <h1>Explorando o spin: a esfera de Bloch</h1>
  <div class="subtitle">Prepare um estado, escolha um eixo de medida e observe como a medição altera o estado quântico.</div>

  <div class="layout">
    <section class="card controls">
      <div class="section">
        <h2>Preparação do estado</h2>
        <div class="range-head"><label for="theta">Ângulo θ</label><span class="value" id="thetaVal">45°</span></div>
        <input id="theta" type="range" min="0" max="180" step="1" value="45">
        <div class="hint">θ = 0° corresponde a +Z; θ = 180° corresponde a −Z.</div>
        <div style="height:9px"></div>
        <div class="range-head"><label for="phi">Ângulo φ</label><span class="value" id="phiVal">45°</span></div>
        <input id="phi" type="range" min="0" max="360" step="1" value="45">
        <div class="hint">φ define a direção do estado no plano XY.</div>
      </div>

      <div class="section">
        <h2>Medição</h2>
        <div style="font-size:13px">Eixo de medida</div>
        <div class="axis-options">
          <label><input type="radio" name="axis" value="X" checked> X</label>
          <label><input type="radio" name="axis" value="Y"> Y</label>
          <label><input type="radio" name="axis" value="Z"> Z</label>
        </div>
        <div class="prob-row">
          <div class="prob-label"><span id="plusLabel">P(+X)</span><strong id="pPlus">75,0%</strong></div>
          <div class="track"><div class="fill" id="barPlus" style="width:75%"></div></div>
        </div>
        <div class="prob-row">
          <div class="prob-label"><span id="minusLabel">P(−X)</span><strong id="pMinus">25,0%</strong></div>
          <div class="track"><div class="fill" id="barMinus" style="width:25%"></div></div>
        </div>
        <button class="primary" id="measure">Medir no eixo X</button>
        <button class="secondary" id="reset">Reiniciar experimento</button>
        <div class="status" id="status"></div>
      </div>
      <div class="note">As probabilidades seguem a regra de Born. Cada medida individual é simulada por sorteio.</div>
    </section>

    <section class="card sphere-card">
      <h2>Visualização do estado</h2>
      <div id="bloch"></div>
      <div class="caption">O vetor representa o estado quântico na esfera de Bloch, não a posição nem a trajetória física da partícula.</div>
    </section>
  </div>

  <div class="bottom">
    <section class="card">
      <h2>Coeficientes na base Z</h2>
      <div class="equation">|ψ⟩ = a|+z⟩ + b|−z⟩</div>
      <div class="data" id="coeff"></div>
    </section>
    <section class="card">
      <h2>Histórico de medidas</h2>
      <div id="history" class="empty">Nenhuma medida realizada ainda.</div>
    </section>
  </div>
</body>
<script>
(() => {
  const $ = id => document.getElementById(id);
  const thetaInput = $('theta'), phiInput = $('phi');
  const axisVectors = {X:[1,0,0], Y:[0,1,0], Z:[0,0,1]};
  let r = stateFromAngles(45,45), locked = false, history = [], animationToken = 0;

  function stateFromAngles(td,pd) {
    const t=td*Math.PI/180, p=pd*Math.PI/180;
    return [Math.sin(t)*Math.cos(p),Math.sin(t)*Math.sin(p),Math.cos(t)];
  }
  function norm(a) { return Math.hypot(...a); }
  function unit(a) { const n=norm(a)||1; return a.map(v=>v/n); }
  function dot(a,b) { return a.reduce((s,v,i)=>s+v*b[i],0); }
  function clamp(v,a,b) { return Math.max(a,Math.min(b,v)); }

  // Interpolação esférica: o vetor permanece na superfície da esfera.
  function slerp(a,b,t) {
    const ua=unit(a), ub=unit(b), c=clamp(dot(ua,ub),-1,1);
    if(c>0.9995) return unit(ua.map((v,i)=>v+(ub[i]-v)*t));
    let tangent=ub.map((v,i)=>v-c*ua[i]);
    let tn=norm(tangent);
    if(tn<1e-7) {
      const basis=Math.abs(ua[0])<0.8?[1,0,0]:[0,1,0];
      const proj=dot(basis,ua);
      tangent=basis.map((v,i)=>v-proj*ua[i]);
      tn=norm(tangent);
    }
    tangent=tangent.map(v=>v/tn);
    const angle=Math.acos(c)*t;
    return unit(ua.map((v,i)=>v*Math.cos(angle)+tangent[i]*Math.sin(angle)));
  }

  const u=Array.from({length:42},(_,i)=>2*Math.PI*i/41);
  const v=Array.from({length:30},(_,i)=>Math.PI*i/29);
  const sx=[],sy=[],sz=[];
  for(let i=0;i<u.length;i++){
    sx[i]=[]; sy[i]=[]; sz[i]=[];
    for(let j=0;j<v.length;j++){
      sx[i][j]=Math.cos(u[i])*Math.sin(v[j]);
      sy[i][j]=Math.sin(u[i])*Math.sin(v[j]);
      sz[i][j]=Math.cos(v[j]);
    }
  }
  const circle=Array.from({length:140},(_,i)=>2*Math.PI*i/139);
  const traces=[
    {type:'surface',x:sx,y:sy,z:sz,opacity:.16,showscale:false,hoverinfo:'skip',
      colorscale:[[0,'#b9d9ef'],[1,'#b9d9ef']], lighting:{ambient:.9,diffuse:.25,specular:.05}},
    {type:'scatter3d',x:circle.map(Math.cos),y:circle.map(Math.sin),z:circle.map(()=>0),
      mode:'lines',line:{color:'#8a9bb0',width:3},hoverinfo:'skip',showlegend:false},
    {type:'scatter3d',x:[-1.13,1.13],y:[0,0],z:[0,0],mode:'lines+text',text:['','X'],
      textposition:'top center',textfont:{size:16,color:'#b42336'},
      line:{color:'#d12f45',width:7},hoverinfo:'skip',showlegend:false},
    {type:'scatter3d',x:[0,0],y:[-1.13,1.13],z:[0,0],mode:'lines+text',text:['','Y'],
      textposition:'top center',textfont:{size:16,color:'#087b55'},
      line:{color:'#119b70',width:7},hoverinfo:'skip',showlegend:false},
    {type:'scatter3d',x:[0,0],y:[0,0],z:[-1.13,1.13],mode:'lines+text',text:['','Z'],
      textposition:'top center',textfont:{size:16,color:'#175db5'},
      line:{color:'#246fd0',width:7},hoverinfo:'skip',showlegend:false},
    {type:'scatter3d',x:[0,r[0]],y:[0,r[1]],z:[0,r[2]],mode:'lines+markers',
      line:{color:'#f0a51b',width:10},marker:{size:[2,7],color:'#f0a51b'},
      hoverinfo:'skip',showlegend:false},
    {type:'scatter3d',x:[r[0]],y:[r[1]],z:[r[2]],mode:'text',text:['|ψ⟩'],
      textposition:'top center',textfont:{size:17,color:'#8a4b08'},
      hoverinfo:'skip',showlegend:false}
  ];
  const layout={
    height:440, autosize:true, margin:{l:0,r:0,t:0,b:0}, showlegend:false,
    paper_bgcolor:'#fff', plot_bgcolor:'#fff',
    scene:{
      xaxis:{title:{text:'X',font:{size:13,color:'#b42336'}},range:[-1.22,1.22],zeroline:false,showbackground:false,gridcolor:'#e3e8ef'},
      yaxis:{title:{text:'Y',font:{size:13,color:'#087b55'}},range:[-1.22,1.22],zeroline:false,showbackground:false,gridcolor:'#e3e8ef'},
      zaxis:{title:{text:'Z',font:{size:13,color:'#175db5'}},range:[-1.22,1.22],zeroline:false,showbackground:false,gridcolor:'#e3e8ef'},
      aspectmode:'cube',camera:{eye:{x:1.55,y:1.55,z:1.3}}
    }
  };
  const plot=$('bloch');
  Plotly.newPlot(plot,traces,layout,{responsive:true,displaylogo:false,scrollZoom:false});

  function drawVector(vec) {
    return Plotly.restyle(plot,{
      x:[[0,vec[0]],[vec[0]]],
      y:[[0,vec[1]],[vec[1]]],
      z:[[0,vec[2]],[vec[2]]]
    },[5,6]);
  }
  function animateTo(target) {
    const token=++animationToken, start=r.slice(), end=unit(target), began=performance.now(), duration=420;
    function step(now) {
      if(token!==animationToken) return;
      const p=clamp((now-began)/duration,0,1), eased=p*p*(3-2*p);
      r=slerp(start,end,eased);
      drawVector(r);
      updateReadouts();
      if(p<1) requestAnimationFrame(step);
      else { r=end; drawVector(r); updateReadouts(); }
    }
    requestAnimationFrame(step);
  }

  function selectedAxis() { return document.querySelector('input[name="axis"]:checked').value; }
  function probabilities() {
    const axis=selectedAxis(), p=clamp((1+dot(r,axisVectors[axis]))/2,0,1);
    $('plusLabel').textContent=`P(+${axis})`;
    $('minusLabel').textContent=`P(−${axis})`;
    $('pPlus').textContent=(100*p).toFixed(1).replace('.',',')+'%';
    $('pMinus').textContent=(100*(1-p)).toFixed(1).replace('.',',')+'%';
    $('barPlus').style.width=(100*p)+'%';
    $('barMinus').style.width=(100*(1-p))+'%';
    $('measure').textContent='Medir no eixo '+axis;
    $('measure').disabled=locked;
  }
  function updateCoefficients() {
    const theta=Math.acos(clamp(r[2],-1,1)), phi=Math.atan2(r[1],r[0]);
    const a=[Math.cos(theta/2),0];
    const b=[Math.sin(theta/2)*Math.cos(phi),Math.sin(theta/2)*Math.sin(phi)];
    const fmt=(re,im)=>`${re.toFixed(3)} ${im<0?'−':'+'} ${Math.abs(im).toFixed(3)}i`;
    $('coeff').innerHTML=`a = <strong>${fmt(a[0],a[1])}</strong><br>
      b = <strong>${fmt(b[0],b[1])}</strong><br>
      |a|² = <strong>${(a[0]*a[0]+a[1]*a[1]).toFixed(3)}</strong>
      &nbsp;·&nbsp; |b|² = <strong>${(b[0]*b[0]+b[1]*b[1]).toFixed(3)}</strong>`;
  }
  function updateHistory() {
    const box=$('history');
    if(!history.length){box.className='empty';box.textContent='Nenhuma medida realizada ainda.';return;}
    box.className='history';
    box.innerHTML=history.map((item,i)=>
      `${i+1}. Eixo ${item.axis} → <strong>${item.outcome}</strong>
       (P(+${item.axis}) antes da medida = ${(100*item.probability).toFixed(1).replace('.',',')}%)`
    ).join('<br>');
  }
  function updateReadouts(){probabilities();updateCoefficients();updateHistory();}
  function updateAngleLabels(){
    $('thetaVal').textContent=thetaInput.value+'°';
    $('phiVal').textContent=phiInput.value+'°';
  }
  function onAngleChange(){
    if(locked)return;
    updateAngleLabels();
    const target=stateFromAngles(+thetaInput.value,+phiInput.value);
    animateTo(target);
  }
  thetaInput.addEventListener('input',onAngleChange);
  phiInput.addEventListener('input',onAngleChange);
  document.querySelectorAll('input[name="axis"]').forEach(el=>el.addEventListener('change',probabilities));

  $('measure').addEventListener('click',()=>{
    if(locked)return;
    const axis=selectedAxis(), p=clamp((1+dot(r,axisVectors[axis]))/2,0,1);
    const outcome=Math.random()<p?'+1':'−1';
    const collapsed=axisVectors[axis].map(v=>v*(outcome==='+1'?1:-1));
    history.push({axis,outcome,probability:p});
    locked=true;
    thetaInput.disabled=true; phiInput.disabled=true;
    $('status').textContent='Estado colapsado após a medida. Reinicie para preparar outro estado.';
    animationToken++;
    r=collapsed;
    drawVector(r).then(updateReadouts);
  });
  $('reset').addEventListener('click',()=>{
    animationToken++;
    locked=false; history=[];
    thetaInput.disabled=false; phiInput.disabled=false;
    thetaInput.value=45; phiInput.value=45;
    r=stateFromAngles(45,45);
    updateAngleLabels();
    $('status').textContent='';
    drawVector(r).then(updateReadouts);
  });
  updateAngleLabels();
  updateReadouts();
})();
</script>
</html>
"""

components.html(APP, height=890, scrolling=False)
