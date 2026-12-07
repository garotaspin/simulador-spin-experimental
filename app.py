import json
import streamlit as st
import streamlit.components.v1 as components
import numpy as np

st.set_page_config(page_title="Explorando o spin", page_icon="🧭", layout="wide")

AXES = {
    "X": np.array([1.0, 0.0, 0.0]),
    "Y": np.array([0.0, 1.0, 0.0]),
    "Z": np.array([0.0, 0.0, 1.0]),
}

def state_from_angles(theta_deg, phi_deg):
    theta, phi = np.deg2rad(theta_deg), np.deg2rad(phi_deg)
    return np.array([np.sin(theta)*np.cos(phi), np.sin(theta)*np.sin(phi), np.cos(theta)])

def angles_from_state(r):
    r = np.asarray(r, dtype=float)
    r = r / np.linalg.norm(r)
    theta = np.arccos(np.clip(r[2], -1, 1))
    phi = np.arctan2(r[1], r[0])
    return int(round(np.rad2deg(theta))), int(round(np.rad2deg(phi) % 360))

def probability_plus(r, axis):
    return float(np.clip((1 + np.dot(r, AXES[axis])) / 2, 0, 1))

def amplitudes_z(theta_deg, phi_deg):
    theta, phi = np.deg2rad(theta_deg), np.deg2rad(phi_deg)
    return np.cos(theta/2), np.exp(1j*phi)*np.sin(theta/2)

def sphere_component(start, target, animate):
    data = json.dumps({"start": np.asarray(start).tolist(),
                       "target": np.asarray(target).tolist(),
                       "animate": bool(animate)})
    html = r"""
<div id="bloch" style="width:100%;height:440px;"></div>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<script>
const cfg = PAYLOAD;
const u=Array.from({length:40},(_,i)=>2*Math.PI*i/39);
const v=Array.from({length:28},(_,i)=>Math.PI*i/27);
const x=[],y=[],z=[];
for(let i=0;i<u.length;i++){x[i]=[];y[i]=[];z[i]=[];
 for(let j=0;j<v.length;j++){x[i][j]=Math.cos(u[i])*Math.sin(v[j]);
 y[i][j]=Math.sin(u[i])*Math.sin(v[j]);z[i][j]=Math.cos(v[j]);}}
const t=Array.from({length:120},(_,i)=>2*Math.PI*i/119);
const traces=[
 {type:"surface",x,y,z,opacity:.13,showscale:false,hoverinfo:"skip",
  colorscale:[[0,"#9ecae1"],[1,"#9ecae1"]]},
 {type:"scatter3d",x:t.map(Math.cos),y:t.map(Math.sin),z:t.map(()=>0),
  mode:"lines",line:{color:"#94a3b8",width:3},hoverinfo:"skip",showlegend:false},
 {type:"scatter3d",x:[-1.12,1.12],y:[0,0],z:[0,0],mode:"lines+text",
  text:["","X"],textposition:"top center",line:{color:"#dc2626",width:5},hoverinfo:"skip",showlegend:false},
 {type:"scatter3d",x:[0,0],y:[-1.12,1.12],z:[0,0],mode:"lines+text",
  text:["","Y"],textposition:"top center",line:{color:"#16a34a",width:5},hoverinfo:"skip",showlegend:false},
 {type:"scatter3d",x:[0,0],y:[0,0],z:[-1.12,1.12],mode:"lines+text",
  text:["","Z"],textposition:"top center",line:{color:"#2563eb",width:5},hoverinfo:"skip",showlegend:false},
 {type:"scatter3d",x:[0,cfg.start[0]],y:[0,cfg.start[1]],z:[0,cfg.start[2]],
  mode:"lines+markers",line:{color:"#f59e0b",width:8},marker:{size:[2,6],color:"#f59e0b"},
  name:"Estado",hoverinfo:"skip"},
 {type:"scatter3d",x:[cfg.start[0]],y:[cfg.start[1]],z:[cfg.start[2]],
  mode:"text",text:["|ψ⟩"],textposition:"top center",textfont:{size:15,color:"#92400e"},
  showlegend:false,hoverinfo:"skip"}
];
const layout={height:440,margin:{l:0,r:0,t:0,b:0},showlegend:false,
 scene:{xaxis:{title:"X",range:[-1.2,1.2],zeroline:false},
 yaxis:{title:"Y",range:[-1.2,1.2],zeroline:false},
 zaxis:{title:"Z",range:[-1.2,1.2],zeroline:false},
 aspectmode:"cube",camera:{eye:{x:1.5,y:1.5,z:1.25}}}};
const el=document.getElementById("bloch");
Plotly.newPlot(el,traces,layout,{responsive:true,displaylogo:false}).then(async()=>{
 const a=cfg.start,b=cfg.target;
 const distance=Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
 if(!cfg.animate || distance<0.0005){return;}
 // Frames nativos do Plotly: as atualizações são sequenciadas pelo próprio motor,
 // sem disparar várias chamadas de restyle concorrentes.
 const frames=[];
 const steps=22;
 for(let k=1;k<=steps;k++){
   const p=k/steps, e=p*p*(3-2*p);
   const r=a.map((q,i)=>q+(b[i]-q)*e);
   frames.push({name:"f"+k,data:[
     {x:[0,r[0]],y:[0,r[1]],z:[0,r[2]]},
     {x:[r[0]],y:[r[1]],z:[r[2]]}
   ],traces:[5,6]});
 }
 await Plotly.addFrames(el,frames);
 await Plotly.animate(el,frames.map(f=>f.name),{
   transition:{duration:0},
   frame:{duration:18,redraw:false},
   mode:"immediate"
 });
});
</script>
""".replace("PAYLOAD", data)
    components.html(html, height=450, scrolling=False)

def reset():
    st.session_state.r = state_from_angles(0, 0)
    st.session_state.theta = 0
    st.session_state.phi = 0
    st.session_state.history = []
    st.session_state.locked = False
    st.session_state.previous_r = state_from_angles(0, 0)
    st.session_state.animate = False

if "r" not in st.session_state:
    reset()

st.title("Explorando o spin: a esfera de Bloch")
st.caption("Prepare um estado, escolha um eixo de medida e observe como a medição altera o estado quântico.")

# Organização em três colunas: controles | esfera | resultados
st.subheader("Preparação e visualização do estado")
controls, visualization, results = st.columns([1.05, 2.15, 1.25], gap="medium")

with controls:
    st.markdown("**Prepare o estado**")
    theta_new = st.slider("Ângulo θ", 0, 180, int(st.session_state.theta), 1,
                          disabled=st.session_state.locked,
                          help="θ = 0° corresponde a +Z; θ = 180° corresponde a −Z.")
    phi_new = st.slider("Ângulo φ", 0, 360, int(st.session_state.phi), 1,
                        disabled=st.session_state.locked,
                        help="φ define a direção no plano XY.")
    if not st.session_state.locked:
        new_r = state_from_angles(theta_new, phi_new)
        old_r = np.asarray(st.session_state.r, dtype=float)
        st.session_state.animate = not np.allclose(new_r, old_r, atol=1e-8)
        st.session_state.previous_r = old_r
        st.session_state.r = new_r
        st.session_state.theta, st.session_state.phi = theta_new, phi_new

with visualization:
    sphere_component(st.session_state.previous_r, st.session_state.r, st.session_state.animate)
    st.caption("O vetor representa o estado quântico na esfera de Bloch, não a posição nem a trajetória física da partícula.")

with results:
    st.markdown("**Medição**")
    axis = st.radio("Eixo de medida", ["X", "Y", "Z"], horizontal=True)
    r_now = np.asarray(st.session_state.r, dtype=float)
    pplus = probability_plus(r_now, axis)
    pminus = 1-pplus
    st.write(f"P(+{axis}) = **{100*pplus:.1f}%**")
    st.progress(pplus)
    st.write(f"P(−{axis}) = **{100*pminus:.1f}%**")
    st.progress(pminus)
    measure = st.button(f"Medir no eixo {axis}", type="primary", use_container_width=True)
    restart = st.button("Reiniciar experimento", use_container_width=True)

    st.divider()
    st.markdown("**Coeficientes na base Z**")
    th, ph = angles_from_state(st.session_state.r)
    a, b = amplitudes_z(th, ph)
    st.latex(r"|\psi\rangle=a|+z\rangle+b|-z\rangle")
    st.write(f"a = {a.real:.3f} {a.imag:+.3f}i")
    st.write(f"b = {b.real:.3f} {b.imag:+.3f}i")
    st.write(f"|a|² = {abs(a)**2:.3f}  ·  |b|² = {abs(b)**2:.3f}")

    st.divider()
    st.markdown("**Histórico de medidas**")
    if st.session_state.history:
        for item in st.session_state.history:
            st.write(f"{item['n']}. Eixo {item['axis']} → **{item['outcome']}** "
                     f"(P(+{item['axis']}) antes da medida = {100*item['probability']:.1f}%)")
    else:
        st.info("Nenhuma medida realizada ainda.")

if measure:
    outcome = "+1" if np.random.random() < pplus else "−1"
    collapsed = AXES[axis] if outcome == "+1" else -AXES[axis]
    st.session_state.history.append({
        "n": len(st.session_state.history)+1,
        "axis": axis,
        "outcome": outcome,
        "probability": pplus
    })
    st.session_state.r = collapsed
    st.session_state.previous_r = collapsed
    st.session_state.theta, st.session_state.phi = angles_from_state(collapsed)
    st.session_state.locked = True
    st.session_state.animate = False
    st.rerun()

if restart:
    reset()
    st.rerun()

st.caption("As probabilidades seguem a regra de Born; cada medida individual é simulada por sorteio.")
