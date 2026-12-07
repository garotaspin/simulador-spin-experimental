import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Explorando o spin",
    page_icon="🧭",
    layout="wide",
)

# Toda a interação acontece dentro deste componente no navegador.
# Assim, mover os controles não provoca rerun do Streamlit nem recria a esfera.
html = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  * { box-sizing: border-box; }
  body { margin:0; padding:10px 12px 18px; font-family:Arial,sans-serif; color:#202124; }
  h2 { font-size:25px; margin:8px 0 12px; font-weight:650; }
  h3 { font-size:18px; margin:0 0 16px; }
  .intro { color:#666; margin:0 0 22px; font-size:14px; }
  .main { display:grid; grid-template-columns:minmax(290px,0.9fr) minmax(380px,1.35fr); gap:24px; align-items:start; }
  .panel { min-width:0; }
  .control { margin:20px 0 26px; }
  .control label { display:block; font-size:15px; margin-bottom:8px; }
  .value { color:#b83245; font-weight:600; margin-left:7px; }
  input[type=range] { width:100%; accent-color:#c33b4b; cursor:pointer; }
  .hint { color:#777; font-size:12px; margin-top:5px; }
  hr { border:0; border-top:1px solid #ddd; margin:26px 0; }
  .radio-line { display:flex; gap:22px; margin:12px 0 18px; }
  .radio-line label { display:flex; align-items:center; gap:6px; cursor:pointer; }
  input[type=radio] { accent-color:#c33b4b; }
  .prob { margin:14px 0 16px; font-size:14px; }
  .bar { height:9px; background:#eee; border-radius:8px; overflow:hidden; margin-top:8px; }
  .bar > div { height:100%; background:#2785d8; transition:width .15s; }
  button { border:0; border-radius:7px; padding:12px 15px; font-size:14px; cursor:pointer; width:100%; margin:6px 0; }
  button:disabled { opacity:.45; cursor:not-allowed; }
  .primary { background:#c33b4b; color:white; font-weight:600; }
  .secondary { background:#f0f1f3; color:#222; }
  #bloch { width:100%; height:490px; }
  .caption { color:#888; text-align:center; font-size:13px; margin-top:0; line-height:1.4; }
  .bottom { display:grid; grid-template-columns:1fr 1fr; gap:34px; margin-top:24px; border-top:1px solid #ddd; padding-top:20px; }
  .bottom h3 { margin-bottom:10px; }
  .math { font-family:Georgia,serif; font-size:19px; margin:14px 0; }
  .data { font-size:14px; line-height:1.8; }
  #history { font-size:14px; line-height:1.7; }
  .empty { color:#777; }
  @media(max-width:800px) {
    .main,.bottom { grid-template-columns:1fr; }
    #bloch { height:410px; }
  }
</style>
</head>
<body>
  <h2>Preparação e visualização do estado</h2>
  <p class="intro">Prepare um estado, escolha um eixo de medida e observe como a medição altera o estado quântico.</p>

  <div class="main">
    <section class="panel">
      <h3>Prepare o estado</h3>
      <div class="control">
        <label for="theta">Ângulo θ <span class="value" id="thetaVal">23°</span></label>
        <input id="theta" type="range" min="0" max="180" step="1" value="23">
        <div class="hint">θ = 0° corresponde a +Z; θ = 180° corresponde a −Z.</div>
      </div>
      <div class="control">
        <label for="phi">Ângulo φ <span class="value" id="phiVal">0°</span></label>
        <input id="phi" type="range" min="0" max="360" step="1" value="0">
        <div class="hint">φ define a direção no plano XY.</div>
      </div>
      <hr>
      <h3>Medição</h3>
      <div>Eixo de medida</div>
      <div class="radio-line">
        <label><input type="radio" name="axis" value="X" checked> X</label>
        <label><input type="radio" name="axis" value="Y"> Y</label>
        <label><input type="radio" name="axis" value="Z"> Z</label>
      </div>
      <div class="prob">P(+<span id="axisPlus">X</span>) = <b id="pplus">69.5%</b><div class="bar"><div id="barplus" style="width:69.5%"></div></div></div>
      <div class="prob">P(−<span id="axisMinus">X</span>) = <b id="pminus">30.5%</b><div class="bar"><div id="barminus" style="width:30.5%"></div></div></div>
      <button class="primary" id="measure">Medir no eixo X</button>
      <button class="secondary" id="restart">Reiniciar experimento</button>
    </section>

    <section class="panel">
      <div id="bloch"></div>
      <p class="caption">O vetor representa o estado quântico na esfera de Bloch, não a posição nem a trajetória física da partícula.</p>
    </section>
  </div>

  <div class="bottom">
    <section>
      <h3>Coeficientes na base Z</h3>
      <div class="hint">Painel opcional de curiosidade matemática.</div>
      <div class="math">|ψ⟩ = a|+z⟩ + b|−z⟩</div>
      <div class="data" id="coeff"></div>
    </section>
    <section>
      <h3>Histórico de medidas</h3>
      <div id="history" class="empty">Nenhuma medida realizada ainda.</div>
    </section>
  </div>

<script>
(function(){
  const $ = id => document.getElementById(id);
  const thetaInput=$("theta"), phiInput=$("phi");
  const axisVectors={X:[1,0,0],Y:[0,1,0],Z:[0,0,1]};
  let r=stateFromAngles(23,0), locked=false, history=[];
  let animationId=null;

  function stateFromAngles(td,pd){
    const t=td*Math.PI/180, p=pd*Math.PI/180;
    return [Math.sin(t)*Math.cos(p),Math.sin(t)*Math.sin(p),Math.cos(t)];
  }
  function dot(a,b){return a.reduce((s,v,i)=>s+v*b[i],0);}
  function norm(a){return Math.sqrt(dot(a,a));}
  function unit(a){const n=norm(a)||1;return a.map(v=>v/n);}
  function clamp(v,a,b){return Math.max(a,Math.min(b,v));}
  function slerp(a,b,t){
    const ua=unit(a), ub=unit(b), c=clamp(dot(ua,ub),-1,1);
    if(c>0.999999) return unit(ua.map((v,i)=>v+(ub[i]-v)*t));
    const omega=Math.acos(c);
    let tangent=ub.map((v,i)=>v-c*ua[i]), tn=norm(tangent);
    if(tn<1e-7){
      const basis=Math.abs(ua[0])<0.8?[1,0,0]:[0,1,0];
      const proj=dot(basis,ua);
      tangent=basis.map((v,i)=>v-proj*ua[i]); tn=norm(tangent);
    }
    tangent=tangent.map(v=>v/tn);
    const ang=omega*t;
    return unit(ua.map((v,i)=>v*Math.cos(ang)+tangent[i]*Math.sin(ang)));
  }

  const u=Array.from({length:40},(_,i)=>2*Math.PI*i/39);
  const v=Array.from({length:28},(_,i)=>Math.PI*i/27);
  const sx=[],sy=[],sz=[];
  for(let i=0;i<u.length;i++){
    sx[i]=[];sy[i]=[];sz[i]=[];
    for(let j=0;j<v.length;j++){
      sx[i][j]=Math.cos(u[i])*Math.sin(v[j]);
      sy[i][j]=Math.sin(u[i])*Math.sin(v[j]);
      sz[i][j]=Math.cos(v[j]);
    }
  }
  const circle=Array.from({length:120},(_,i)=>2*Math.PI*i/119);
  const traces=[
    {type:"surface",x:sx,y:sy,z:sz,opacity:.15,showscale:false,hoverinfo:"skip",colorscale:[[0,"#9ecae1"],[1,"#9ecae1"]]},
    {type:"scatter3d",x:circle.map(Math.cos),y:circle.map(Math.sin),z:circle.map(()=>0),mode:"lines",line:{color:"#94a3b8",width:3},hoverinfo:"skip",showlegend:false},
    {type:"scatter3d",x:[-1.12,1.12],y:[0,0],z:[0,0],mode:"lines+text",text:["","X"],textposition:"top center",line:{color:"#dc2626",width:5},hoverinfo:"skip",showlegend:false},
    {type:"scatter3d",x:[0,0],y:[-1.12,1.12],z:[0,0],mode:"lines+text",text:["","Y"],textposition:"top center",line:{color:"#16a34a",width:5},hoverinfo:"skip",showlegend:false},
    {type:"scatter3d",x:[0,0],y:[0,0],z:[-1.12,1.12],mode:"lines+text",text:["","Z"],textposition:"top center",line:{color:"#2563eb",width:5},hoverinfo:"skip",showlegend:false},
    {type:"scatter3d",x:[0,r[0]],y:[0,r[1]],z:[0,r[2]],mode:"lines+markers",line:{color:"#f59e0b",width:10},marker:{size:[2,6],color:"#f59e0b"},name:"Estado",hoverinfo:"skip"},
    {type:"scatter3d",x:[r[0]],y:[r[1]],z:[r[2]],mode:"text",text:["|ψ⟩"],textposition:"top center",textfont:{size:15,color:"#92400e"},showlegend:false,hoverinfo:"skip"}
  ];
  const layout={height:490,margin:{l:0,r:0,t:0,b:0},showlegend:false,
    scene:{xaxis:{title:"X",range:[-1.2,1.2],zeroline:false},yaxis:{title:"Y",range:[-1.2,1.2],zeroline:false},zaxis:{title:"Z",range:[-1.2,1.2],zeroline:false},aspectmode:"cube",camera:{eye:{x:1.5,y:1.5,z:1.25}}}};

  function drawVector(vec){
    Plotly.restyle($("bloch"),{
      x:[[0,vec[0]],[vec[0]]],
      y:[[0,vec[1]],[vec[1]]],
      z:[[0,vec[2]],[vec[2]]]
    },[5,6]);
  }
  function animateTo(target){
    if(animationId!==null) cancelAnimationFrame(animationId);
    const start=r.slice(), end=unit(target), began=performance.now(), duration=360;
    function step(now){
      const p=clamp((now-began)/duration,0,1);
      const eased=p*p*(3-2*p);
      const current=slerp(start,end,eased);
      drawVector(current);
      if(p<1) animationId=requestAnimationFrame(step);
      else {r=end;animationId=null;updateReadouts();}
    }
    animationId=requestAnimationFrame(step);
  }
  function selectedAxis(){return document.querySelector('input[name="axis"]:checked').value;}
  function probabilities(){
    const axis=selectedAxis(), p=clamp((1+dot(r,axisVectors[axis]))/2,0,1);
    $("axisPlus").textContent=axis;$("axisMinus").textContent=axis;
    $("pplus").textContent=(100*p).toFixed(1)+"%";
    $("pminus").textContent=(100*(1-p)).toFixed(1)+"%";
    $("barplus").style.width=(100*p)+"%";$("barminus").style.width=(100*(1-p))+"%";
    $("measure").textContent="Medir no eixo "+axis;
    $("measure").disabled=locked;
  }
  function updateCoefficients(){
    const th=Math.acos(clamp(r[2],-1,1)), ph=Math.atan2(r[1],r[0]);
    const a=[Math.cos(th/2),0], b=[Math.sin(th/2)*Math.cos(ph),Math.sin(th/2)*Math.sin(ph)];
    const fmt=(re,im)=>re.toFixed(3)+(im<0?" − ":" + ")+Math.abs(im).toFixed(3)+"i";
    $("coeff").innerHTML="a = "+fmt(a[0],a[1])+"<br>b = "+fmt(b[0],b[1])+"<br>|a|² = "+(a[0]*a[0]).toFixed(3)+" &nbsp;·&nbsp; |b|² = "+(b[0]*b[0]+b[1]*b[1]).toFixed(3);
  }
  function updateHistory(){
    if(!history.length){$("history").className="empty";$("history").textContent="Nenhuma medida realizada ainda.";return;}
    $("history").className="";
    $("history").innerHTML=history.map((item,i)=>(i+1)+". Eixo "+item.axis+" → <b>"+item.outcome+"</b> (P(+"+item.axis+" antes da medida = "+item.probability.toFixed(1)+"%)").join("<br>");
  }
  function updateReadouts(){probabilities();updateCoefficients();updateHistory();}
  function updateAngleLabels(){
    $("thetaVal").textContent=thetaInput.value+"°";
    $("phiVal").textContent=phiInput.value+"°";
  }
  function onAngleChange(){
    updateAngleLabels();
    if(!locked) animateTo(stateFromAngles(+thetaInput.value,+phiInput.value));
  }
  thetaInput.addEventListener("input",onAngleChange);
  phiInput.addEventListener("input",onAngleChange);
  document.querySelectorAll('input[name="axis"]').forEach(el=>el.addEventListener("change",probabilities));

  $("measure").addEventListener("click",()=>{
    if(locked)return;
    const axis=selectedAxis(), p=clamp((1+dot(r,axisVectors[axis]))/2,0,1);
    const outcome=Math.random()<p?"+1":"−1";
    const collapsed=axisVectors[axis].map(v=>v*(outcome==="+1"?1:-1));
    history.push({axis,outcome,probability:100*p});
    thetaInput.disabled=true;phiInput.disabled=true;;thetaInput.disabled=true;phiInput.disabled=true;
    animateTo(collapsed);updateReadouts();
  });
  $("restart").addEventListener("click",()=>{
    if(animationId!==null)cancelAnimationFrame(animationId);
    animationId=null;locked=false;history=[];r=stateFromAngles(0,0);
    thetaInput.value=0;phiInput.value=0;thetaInput.disabled=false;phiInput.disabled=false;
    updateAngleLabels();drawVector(r);updateReadouts();
  });

  Plotly.newPlot($("bloch"),traces,layout,{responsive:true,displaylogo:false,scrollZoom:false}).then(()=>{
    updateAngleLabels();updateReadouts();
  });
})();
</script>
</body>
</html>
"""

components.html(html, height=1120, scrolling=True)
