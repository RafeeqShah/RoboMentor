"""Lessons: 3D scenes (three.js) and flip flashcards."""
import json

LESSONS = {
    "Sense, think, act": {"scene": "car", "intro": "Move the wall and watch the robot decide what to do.", "cards": [
        ("What is a sensor?", "A part that measures the world, like distance or light."),
        ("What is a controller?", "The small computer that reads sensors and decides."),
        ("What is an actuator?", "A part that moves something, like a motor."),
        ("Why does a motor need a driver?", "A controller pin cannot supply enough current.")]},
    "Robot arm": {"scene": "arm", "intro": "Turn each joint and see where the hand goes.", "cards": [
        ("What is a joint?", "A place where the robot can bend or turn."),
        ("Degrees of freedom?", "The number of independent movements."),
        ("Forward kinematics?", "Joint angles in, hand position out."),
        ("Inverse kinematics?", "Hand position in, joint angles out.")]},
    "PID balance": {"scene": "pid", "intro": "A constant wind pushes the ball; raise I to remove the leftover error. Set D to zero and watch it keep swinging.", "cards": [
        ("What is error?", "Target position minus actual position."),
        ("What does P do?", "Pushes harder when the error is bigger."),
        ("What does D do?", "Brakes when the error changes quickly."),
        ("What does I do?", "Removes a small error that stays for a long time.")]},
}

CONTROLS = {"car": [("Wall distance", "a", 1, 8, 6)],
            "arm": [("Base", "a", -3, 3, .5), ("Shoulder", "b", -1.2, 1.2, .4), ("Elbow", "c", 0, 2.4, 1)],
            "pid": [("P", "a", 0, 8, 3), ("D", "b", 0, 6, 1.5), ("I", "c", 0, 3, 0)]}

SCENES = {
"car": """const car=new T.Group();S.add(car);box(2,.5,1.4,0x3b82f6,0,.6,0,car);box(.5,.4,.9,0x67e8f9,.9,1,0,car);
const wh=[[-.7,.8],[.7,.8],[-.7,-.8],[.7,-.8]].map(p=>{const w=new T.Mesh(new T.CylinderGeometry(.35,.35,.25,20),mat(0x94a3b8));
w.rotation.x=Math.PI/2;w.position.set(p[0],.35,p[1]);box(.5,.27,.08,0x0f172a,0,0,0,w);car.add(w);return w});
const wall=box(.3,2,3,0xf59e0b,4,1,0);let x=-3;
function step(dt){wall.position.x=V.a-3;const gap=wall.position.x-x-1.3;const go=gap>1.5;
if(go)x+=dt*1.5;else if(gap<1.2)x-=dt*1.5;car.position.x=x;wh.forEach(w=>w.rotation.y-=go?dt*5:0);
info.textContent='SENSE: '+Math.max(gap,0).toFixed(1)+' m  →  THINK: '+(go?'path clear':'too close')+'  →  ACT: '+(go?'drive':'stop / back up')}""",
"arm": """function link(parent,len,col){const g=new T.Group();parent.add(g);box(.35,len,.35,col,0,len/2,0,g);return g}
const base=new T.Group();S.add(base);box(1.4,.4,1.4,0x475569,0,.2,0,base);const s=link(base,2,0x3b82f6);s.position.y=.4;
const e=link(s,1.6,0x2563eb);e.position.y=2;const hand=box(.5,.3,.5,0xf59e0b,0,1.6,0,e);const p=new T.Vector3();
function step(){base.rotation.y=V.a;s.rotation.z=-V.b;e.rotation.z=-V.c;S.updateMatrixWorld();hand.getWorldPosition(p);
info.textContent='Hand position  x '+p.x.toFixed(1)+'  y '+p.y.toFixed(1)+'  z '+p.z.toFixed(1)}""",
"pid": """const beam=new T.Group();beam.position.y=1.5;S.add(beam);box(7,.2,1,0x3b82f6,0,0,0,beam);box(.4,1.4,.8,0x475569,0,.7,0);
const ball=new T.Mesh(new T.SphereGeometry(.4,24,24),mat(0xf59e0b));beam.add(ball);box(.08,.05,1.1,0x67e8f9,0,.12,0,beam);
let x=2.5,v=0,tilt=0,sum=0;window.kick=()=>{x=2.5;v=0;sum=0};
function step(dt){const want=Math.max(-.35,Math.min(.35,(V.a*x+V.b*v+V.c*sum)*.08));tilt+=(want-tilt)*Math.min(1,dt*8);
sum=Math.max(-8,Math.min(8,sum+x*dt));v+=(-7*Math.sin(tilt)+.5)*dt;x+=v*dt;if(Math.abs(x)>3.2){x=Math.sign(x)*3.2;v=0}beam.rotation.z=tilt;ball.position.set(x,.5,0);
info.textContent='Error: '+x.toFixed(2)+'   Tilt: '+(tilt*57.3).toFixed(1)+'°'}""",
}


LABELS = {"car": [["Wall", 3, 2.6, 0]], "arm": [["Base", 0, .2, 1.8]], "pid": [["Beam", -3, 2.3, 0]],
          "gear": [["Motor gear", -2.5, 4, 0]], "line": [["Line", 4, .4, 1]]}


def scene_html(kind):
    sliders = "".join(f"<label>{n} <input type=range min={lo} max={hi} step=.1 value={val} oninput=\"V.{k}=+this.value\"></label> "
                      for n, k, lo, hi, val in CONTROLS[kind])
    values = json.dumps({k: val for _, k, _, _, val in CONTROLS[kind]})
    extra = "<button onclick=kick()>Push the ball</button>" if kind == "pid" else ""
    return f"""<body style="margin:0;font-family:sans-serif;background:#0f172a;color:#e2e8f0">
<div id=info style="padding:8px">3D is loading. If this stays, check your internet.</div><div id=view></div><div style="padding:8px">{sliders}{extra} <button onclick=\"paused=!paused\">Pause / play</button><br><small>Teaching model, not exact physics.</small></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script><script>
const T=THREE,V={values},S=new T.Scene(),W=innerWidth,cam=new T.PerspectiveCamera(45,W/360,.1,100),
R=new T.WebGLRenderer({{antialias:true,alpha:true}});R.setSize(W,360);view.appendChild(R.domElement);
S.add(new T.HemisphereLight(0xffffff,0x334155,1.1));S.add(new T.GridHelper(14,14,0x334155,0x1e293b));
const mat=c=>new T.MeshStandardMaterial({{color:c}});
function box(w,h,d,c,x,y,z,p){{const m=new T.Mesh(new T.BoxGeometry(w,h,d),mat(c));m.position.set(x,y,z);(p||S).add(m);return m}}
{SCENES[kind]}
function tag(t,x,y,z){{const c=document.createElement('canvas');c.width=256;c.height=64;const g=c.getContext('2d');g.font='32px sans-serif';g.fillStyle='#fff';g.textAlign='center';g.fillText(t,128,42);
const s=new T.Sprite(new T.SpriteMaterial({{map:new T.CanvasTexture(c)}}));s.position.set(x,y,z);s.scale.set(3,.75,1);S.add(s)}}
{json.dumps(LABELS.get(kind,[]))}.forEach(a=>tag(...a));
let paused=false;R.domElement.style.touchAction="none";let ang=.3,drag=null,last=0;R.domElement.onpointerdown=e=>drag=e.clientX;onpointerup=()=>drag=null;
onpointermove=e=>{{if(drag!==null){{ang-=(e.clientX-drag)*.01;drag=e.clientX}}}};
function loop(t){{const dt=Math.min((t-last)/1000,.05);last=t;if(!paused)step(dt);cam.position.set(Math.sin(ang)*10,5,Math.cos(ang)*10);
cam.lookAt(0,1.5,0);R.render(S,cam);requestAnimationFrame(loop)}}requestAnimationFrame(loop);</script></body>"""


def cards_html(cards):
    return ("""<style>body{font-family:sans-serif;text-align:center}button{border:0;border-radius:12px;padding:10px 16px;margin:4px;cursor:pointer}
#c{display:block;width:100%;height:130px;background:#2563eb;color:#fff;font-size:18px;transition:transform .3s;overflow:auto}</style>
<button id=c></button><button onclick=rate(1)>I knew it</button><button onclick=rate(0)>Show again</button><div id=n></div><script>
let q=""" + json.dumps(cards) + """,side=0;function draw(){side=0;c.style.background='#2563eb';c.textContent=q.length?q[0][0]:'All done!';n.textContent=q.length+' cards left'}
c.onclick=()=>{if(!q.length)return;c.style.transform='rotateY(90deg)';setTimeout(()=>{side^=1;c.textContent=q[0][side];c.style.background=side?'#0f766e':'#2563eb';c.style.transform=''},300)};
function rate(ok){if(!q.length)return;const x=q.shift();if(!ok)q.push(x);draw()}draw()</script>""")


# question, options (first is correct), project idea
EXTRA = {
    "Sense, think, act": ([("Which part measures distance?", ["Ultrasonic sensor", "Motor driver", "Battery"]),
        ("Who makes the decision?", ["Controller", "Wheel", "Wire"])], "An obstacle avoiding car with Arduino Uno"),
    "Robot arm": ([("Angles in, hand position out is...", ["Forward kinematics", "Inverse kinematics", "PID"]),
        ("A base, shoulder and elbow give how many degrees of freedom?", ["3", "1", "6"])], "A 3 servo robot arm with Arduino Uno"),
    "PID balance": ([("Which term brakes fast changes?", ["D", "P", "I"]),
        ("Which term removes a lasting error?", ["I", "D", "P"])], "A ball and beam balancer with a servo and distance sensor"),
}

def _more(name, scene, intro, cards, controls, js, quiz, project):
    LESSONS[name] = {"scene": scene, "intro": intro, "cards": cards}
    CONTROLS[scene] = controls; SCENES[scene] = js; EXTRA[name] = (quiz, project)

_more("Motors and gears", "gear", "Change motor speed and gear size.",
 [("What does a big driven gear give?", "More torque, less speed."), ("What is RPM?", "Turns per minute.")],
 [("Motor speed", "a", 0, 5, 2), ("Gear ratio", "b", 1, 4, 2)],
 """const g=r=>{const m=new T.Mesh(new T.CylinderGeometry(r,r,.4,32),mat(0x3b82f6));m.rotation.x=Math.PI/2;S.add(m);box(r*1.8,.45,.2,0xf59e0b,0,0,0,m);return m};
const s=g(.7),big=g(1);s.position.set(-2,2,0);function step(dt){big.scale.set(V.b*.7,1,V.b*.7);big.position.set(-1.3+V.b*.7,2,0);s.rotation.y+=V.a*dt;big.rotation.y-=V.a*dt/V.b;
info.textContent='Output speed '+(V.a/V.b).toFixed(2)+'x, torque '+V.b.toFixed(1)+'x (ideal). Goal: output speed below 1'}""",
 [("A 3:1 reduction does what to ideal torque?", ["Triples it", "Divides it by 3", "Nothing"])], "A geared DC motor lift with L298N")
_more("Line follower", "line", "Tune the steering so the robot stays on the line.",
 [("Which sensor sees a line?", "An infrared reflectance sensor."), ("Too much steering gain?", "The robot wobbles.")],
 [("Steering gain", "a", 0, 6, 2)],
 """box(14,.05,.3,0xffffff,0,.03,0);const car=new T.Group();S.add(car);box(1.2,.4,.8,0x3b82f6,0,.4,0,car);let x=-6,z=2,h=0;
function step(dt){h+=(-V.a*z-2*h)*dt;x+=1.5*dt;z+=1.5*Math.sin(h)*dt;if(x>6){x=-6;z=2;h=0}car.position.set(x,0,z);car.rotation.y=-h;
info.textContent='Distance from line '+Math.abs(z).toFixed(2)+(Math.abs(z)<.15?'  ✔ on the line':'')}""",
 [("The robot wobbles. What do you try first?", ["Lower the gain", "Raise the gain", "Remove the sensor"])], "A line follower with two IR sensors")
