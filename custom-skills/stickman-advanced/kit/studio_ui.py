"""studio_ui.py: Local visual 3D Stickman Studio + Multi-Shot Camera Angle Editor + AI Kokoro Dubber.

Run:
    PY kit/studio_ui.py [--port 8765]

Opens http://localhost:8765 in your browser."""
import http.server, json, os, socketserver, subprocess, sys, threading, time, urllib.parse, webbrowser
from email.parser import BytesParser
from email.policy import default as email_default

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
ENV = json.load(open(os.path.join(KIT, "env.json"), encoding="utf-8"))
PY = ENV["python"]
BL = ENV["blender"]
JOBS = {}
JOB_LOCK = threading.Lock()
PROJECTS_DIR = os.path.join(ROOT, "studio_projects")
os.makedirs(PROJECTS_DIR, exist_ok=True)


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Stickman 3D Studio Pro</title>
<style>
  :root { --bg:#0f1117; --card:#181b24; --border:#2a2f3d; --accent:#ff6b35; --accent2:#3b82f6; --text:#f1f5f9; --muted:#94a3b8; }
  * { box-sizing:border-box; font-family:Inter,system-ui,-apple-system,sans-serif; }
  body { margin:0; background:var(--bg); color:var(--text); display:flex; flex-direction:column; height:100vh; overflow:hidden; }
  header { display:flex; align-items:center; justify-content:space-between; padding:10px 20px; background:var(--card); border-bottom:1px solid var(--border); }
  header h1 { margin:0; font-size:17px; display:flex; align-items:center; gap:8px; }
  .tabs { display:flex; gap:8px; }
  .tab { background:transparent; color:var(--muted); border:1px solid var(--border); padding:7px 14px; border-radius:8px; cursor:pointer; font-weight:600; font-size:13px; }
  .tab.active { background:var(--accent); color:#fff; border-color:var(--accent); }
  main { flex:1; display:flex; overflow:hidden; }
  .panel { display:none; width:100%; height:100%; }
  .panel.active { display:flex; }
  .sidebar { width:395px; background:var(--card); border-right:1px solid var(--border); padding:14px; overflow-y:auto; display:flex; flex-direction:column; gap:12px; }
  .viewport { flex:1; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:14px; position:relative; background:radial-gradient(circle at center,#1b2030,#0c0e14); }
  .section { background:#12151d; border:1px solid var(--border); border-radius:10px; padding:11px; display:flex; flex-direction:column; gap:7px; }
  .section h3 { margin:0 0 2px; font-size:11px; text-transform:uppercase; letter-spacing:.07em; color:var(--muted); display:flex; justify-content:space-between; align-items:center; }
  label { font-size:11px; color:var(--muted); display:flex; flex-direction:column; gap:3px; }
  input, select, textarea { background:#0b0d12; color:var(--text); border:1px solid var(--border); border-radius:6px; padding:6px 8px; font-size:12px; }
  input[type=range] { padding:0; accent-color:var(--accent); }
  textarea { resize:vertical; min-height:80px; font-family:inherit; }
  .row { display:flex; gap:7px; align-items:end; }
  .row > * { flex:1; }
  button.btn { background:var(--accent); color:#fff; border:none; border-radius:8px; padding:8px 12px; font-weight:600; font-size:12px; cursor:pointer; }
  button.btn.sec { background:#262b38; color:var(--text); }
  button.btn.blue { background:var(--accent2); }
  button.btn:disabled { opacity:.5; cursor:not-allowed; }
  .list-item { display:flex; align-items:center; justify-content:space-between; background:#181b24; padding:5px 9px; border-radius:6px; font-size:12px; border:1px solid var(--border); cursor:pointer; }
  .list-item.sel { border-color:var(--accent); background:#231b1a; }
  .list-item button { background:#3b1d24; color:#fda4af; border:none; border-radius:4px; padding:2px 7px; cursor:pointer; font-size:11px; }
  #canvasWrap { width:348px; height:618px; border-radius:16px; overflow:hidden; border:2px solid #2e3446; box-shadow:0 20px 60px rgba(0,0,0,.6); background:#000; position:relative; cursor:grab; }
  #canvasWrap:active { cursor:grabbing; }
  canvas { width:100%; height:100%; display:block; }
  .hud-pill { position:absolute; top:10px; left:10px; background:rgba(0,0,0,.6); color:#fff; font-size:11px; padding:4px 9px; border-radius:99px; pointer-events:none; border:1px solid rgba(255,255,255,.15); }
  .controls-bar { margin-top:10px; display:flex; gap:8px; align-items:center; width:348px; }
  .status-box { font-size:11px; color:#a5f3fc; background:#0b1622; border:1px solid #164e63; border-radius:8px; padding:8px 10px; white-space:pre-wrap; max-height:110px; overflow:auto; }
  .dub-wrap { max-width:980px; margin:24px auto; width:100%; display:grid; grid-template-columns:1fr 1fr; gap:20px; padding:0 20px; overflow-y:auto; }
  video { width:100%; max-height:540px; border-radius:12px; background:#000; border:1px solid var(--border); }
</style>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
</head>
<body>
<header>
  <h1>🎬 Stickman 3D Studio Pro <span style="font-size:12px;color:var(--muted);font-weight:400">Drag Viewport to Orbit Camera · Multi-Shot Angles · Kokoro Dubber</span></h1>
  <div class="tabs">
    <button class="tab active" onclick="switchTab('studio', this)">1. 3D Scene & Camera Studio</button>
    <button class="tab" onclick="switchTab('dub', this)">2. AI Voiceover & Subtitles</button>
  </div>
</header>

<main>
  <!-- TAB 1: 3D STUDIO -->
  <div id="tab-studio" class="panel active">
    <div class="sidebar">
      <div class="section">
        <h3>1. World & Lighting</h3>
        <div class="row">
          <label>Location Preset
            <select id="locPreset" onchange="rebuildPreview()">
              <option value="downtown">Downtown City</option>
              <option value="airport">Airport Runway</option>
              <option value="highway_bridge">Highway Bridge</option>
              <option value="harbor">Harbor Dock</option>
              <option value="bank_vault">Bank Vault</option>
              <option value="prison">Prison Cell</option>
              <option value="courtroom">Courtroom</option>
              <option value="lab">Science Lab</option>
            </select>
          </label>
          <label>Lighting
            <select id="lookMood" onchange="rebuildPreview()">
              <option value="sunny">Sunny Day</option>
              <option value="golden_hour">Golden Hour</option>
              <option value="night">Night</option>
              <option value="interior">Interior</option>
            </select>
          </label>
          <label style="max-width:68px">Sec
            <input id="sceneDur" type="number" value="12" min="4" max="65" onchange="rebuildShotTargets()">
          </label>
        </div>
      </div>

      <div class="section">
        <h3>2. Camera Shots & Angles <button class="btn sec" style="padding:3px 8px;font-size:11px" onclick="addShot()">+ Shot</button></h3>
        <div id="shotList"></div>
        <div id="shotEditor" style="display:flex;flex-direction:column;gap:6px;margin-top:4px;padding-top:6px;border-top:1px solid var(--border)">
          <div class="row">
            <label>Start (s)<input id="shT0" type="number" step="0.5" onchange="saveShotEdit()"></label>
            <label>End (s)<input id="shT1" type="number" step="0.5" onchange="saveShotEdit()"></label>
            <label>Aim Target<select id="shTarget" onchange="saveShotEdit()"></select></label>
          </div>
          <div class="row">
            <label>Framing
              <select id="shSize" onchange="applyPresetDist();saveShotEdit()">
                <option value="cu">Close-Up</option><option value="mcu">Med Close</option>
                <option value="medium">Medium</option><option value="full">Full Body</option>
                <option value="wide">Wide</option><option value="set">Whole Set</option>
              </select>
            </label>
            <label>Angle Height
              <select id="shHeight" onchange="applyPresetPitch();saveShotEdit()">
                <option value="low">Low Angle</option><option value="chest">Chest</option>
                <option value="eye">Eye Level</option><option value="high">High Crane</option>
                <option value="top">Top-Down</option>
              </select>
            </label>
            <label>Camera Move
              <select id="shMove" onchange="saveShotEdit()">
                <option value="arc_r">Orbit Right</option><option value="arc_l">Orbit Left</option>
                <option value="push">Push In</option><option value="pull">Pull Out</option>
                <option value="crane">Crane Up</option>
              </select>
            </label>
          </div>
          <div class="row">
            <label>Yaw <span id="lblYaw"></span><input id="shYaw" type="range" min="-180" max="180" oninput="saveShotEdit()"></label>
            <label>Pitch <span id="lblPitch"></span><input id="shPitch" type="range" min="-25" max="75" oninput="saveShotEdit()"></label>
            <label>Dist <span id="lblDist"></span><input id="shDist" type="range" min="1.2" max="28" step="0.4" oninput="saveShotEdit()"></label>
          </div>
          <button class="btn sec" onclick="useCurrentOrbit()" style="font-size:11px">📷 Snap Shot to Current Mouse View</button>
        </div>
      </div>

      <div class="section">
        <h3>3. 3D Stickmen</h3>
        <div class="row">
          <input id="chName" placeholder="name (e.g. hero)" value="hero">
          <input id="chCol" type="color" value="#e67e22" style="padding:2px;height:30px;max-width:44px">
          <select id="chHat">
            <option value="flat_cap">Flat Cap</option><option value="police_cap">Police Cap</option>
            <option value="top_hat">Top Hat</option><option value="bowler">Bowler</option>
            <option value="hard_hat">Hard Hat</option><option value="crown">Crown</option><option value="none">No Hat</option>
          </select>
          <select id="chProp">
            <option value="none">No Prop</option><option value="briefcase">Briefcase</option>
            <option value="phone">Phone</option><option value="money_bag">Money Bag</option>
            <option value="wrench">Wrench</option><option value="megaphone">Megaphone</option><option value="sword">Sword</option>
          </select>
        </div>
        <div class="row">
          <label>Start X,Y <input id="chStart" value="-4,-6"></label>
          <label>Walk To X,Y <input id="chEnd" value="4,-6"></label>
          <button class="btn sec" onclick="addChar()" style="flex:0.8">+ Add</button>
        </div>
        <div id="charList"></div>
      </div>

      <div class="section">
        <h3>4. 3D Cars / Planes / Boats</h3>
        <div class="row">
          <select id="vehKind">
            <option value="supercar">Supercar (Glass)</option><option value="taxi_pro">Taxi Pro (Glass)</option>
            <option value="police_pro">Police Pro (Siren)</option><option value="muscle">Muscle Car</option>
            <option value="bus">City Bus</option><option value="pickup">Pickup Truck</option>
            <option value="helicopter">Helicopter</option><option value="airliner">Airliner Jet</option>
            <option value="speedboat">Speedboat</option>
          </select>
          <input id="vehCol" type="color" value="#e84118" style="padding:2px;height:30px;max-width:44px">
        </div>
        <div class="row">
          <label>Start X,Y <input id="vehStart" value="-16,2"></label>
          <label>Move To X,Y <input id="vehEnd" value="18,2"></label>
          <button class="btn sec" onclick="addVeh()" style="flex:0.8">+ Add</button>
        </div>
        <div id="vehList"></div>
      </div>

      <div class="section">
        <h3>5. Script & Export</h3>
        <textarea id="studioScript">In the middle of downtown, a red supercar roared past the crosswalk.
[bm_george] Stop that car right now!</textarea>
        <div class="row">
          <button class="btn blue" onclick="recordWebM()">⚡ Instant Record (No Wait)</button>
          <button class="btn" onclick="renderBlender()">🎥 Blender Render</button>
        </div>
        <div id="studioStatus" class="status-box">Drag the 3D viewport to inspect any angle! Play runs your multi-shot camera timeline.</div>
      </div>
    </div>

    <div class="viewport">
      <div id="canvasWrap">
        <div class="hud-pill" id="hudShot">Shot 1 · Free/Timeline</div>
      </div>
      <div class="controls-bar">
        <button class="btn sec" onclick="togglePlay()" id="playBtn">Pause</button>
        <button class="btn sec" onclick="timeSec=0">Restart</button>
        <input id="scrubBar" type="range" min="0" max="12" step="0.1" value="0" style="flex:1" oninput="playing=false;document.getElementById('playBtn').textContent='Play';timeSec=Number(this.value)">
        <span id="timeLbl" style="font-size:12px;color:var(--muted);min-width:42px;text-align:right">0.0 s</span>
      </div>
    </div>
  </div>

  <!-- TAB 2: AI VOICEOVER & SUBTITLES DUBBER -->
  <div id="tab-dub" class="panel">
    <div class="dub-wrap">
      <div class="section" style="padding:18px;gap:12px">
        <h2 style="margin:0;font-size:18px">🎙️ Add Kokoro Voiceover + Subtitles to Any Video</h2>
        <label>1. Upload Any Video (.mp4 / .webm / .mov)
          <input id="dubFile" type="file" accept="video/*" onchange="previewLocalVideo(this)">
        </label>
        <label>Or pick a Project Video from Disk
          <select id="dubServerPath"><option value="">-- upload above or pick --</option></select>
        </label>
        <label>2. Script (one line per sentence; optional <code>[bm_george]</code> voice tag for quotes)
          <textarea id="dubScript" style="min-height:140px">In 1997, a London cabbie drove three miles backward through rush hour.
[bm_george] Pull over right now!
Every time the patrol car lunged forward, the yellow taxi whipped around the corner tail first.</textarea>
        </label>
        <div class="row">
          <label>Narrator Voice
            <select id="dubVoice">
              <option value="am_liam+am_puck">am_liam+am_puck (Lively Storyteller)</option>
              <option value="am_michael">am_michael (Deep Male)</option>
              <option value="bm_george">bm_george (British Male)</option>
              <option value="am_fenrir">am_fenrir (Dramatic Male)</option>
              <option value="af_heart">af_heart (Warm Female)</option>
              <option value="bf_emma">bf_emma (British Female)</option>
            </select>
          </label>
          <label>Speed <input id="dubSpeed" type="number" step="0.05" value="1.18" min="0.8" max="1.45"></label>
        </div>
        <div class="row">
          <label>Optional SFX (comma list: kind@sec)
            <input id="dubSfx" placeholder="siren@1.5, tire_screech@4.0" value="">
          </label>
          <label>Caption Y (0.2 top - 0.85 bottom)
            <input id="dubCapY" type="number" step="0.05" value="0.72" min="0.15" max="0.90">
          </label>
        </div>
        <button class="btn" id="dubBtn" onclick="runDub()">✨ Generate Kokoro Voiceover + Subtitles</button>
        <div id="dubStatus" class="status-box">Upload any video & paste your script to dub it with Kokoro-82M + Whisper captions.</div>
      </div>

      <div class="section" style="padding:18px;gap:12px">
        <h2 style="margin:0;font-size:18px">📺 Video Preview & Download</h2>
        <video id="dubVideo" controls playsinline></video>
        <a id="dubDownload" style="display:none;text-align:center;text-decoration:none" class="btn blue" download="final_dubbed.mp4">⬇️ Download Dubbed MP4</a>
      </div>
    </div>
  </div>
</main>

<script>
const state = {
  chars: [
    {name:'hero', color:'#e67e22', hat:'flat_cap', prop:'briefcase', sx:-4, sy:-6, ex:4, ey:-6}
  ],
  vehs: [
    {kind:'supercar', color:'#e84118', sx:-16, sy:2, ex:18, ey:2}
  ],
  shots: [
    {t0:0, t1:6, target:'veh_0', size:'wide', height:'low', yaw:-35, pitch:8, dist:7.5, move:'arc_r'},
    {t0:6, t1:12, target:'char_0', size:'full', height:'eye', yaw:20, pitch:4, dist:3.2, move:'push'}
  ]
};
let selShot = 0;
let playing = true, timeSec = 0, lastTs = performance.now();
let freeOrbit = false, orbYaw = -30, orbPitch = 15, orbDist = 11;

function switchTab(id, btn){
  document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.panel').forEach(p=>p.classList.remove('active'));
  btn.classList.add('active');
  document.getElementById('tab-'+id).classList.add('active');
  if(id==='dub') refreshVideos();
}

function rebuildShotTargets(){
  const sel = document.getElementById('shTarget');
  const opts = ['<option value="center">Scene Center</option>'];
  state.chars.forEach((c,i)=>opts.push(`<option value="char_${i}">🧑 ${c.name}</option>`));
  state.vehs.forEach((v,i)=>opts.push(`<option value="veh_${i}">🚗 ${v.kind}</option>`));
  sel.innerHTML = opts.join('');
  renderShots();
}

function renderShots(){
  document.getElementById('shotList').innerHTML = state.shots.map((s,i)=>
    `<div class="list-item ${i===selShot?'sel':''}" onclick="selectShot(${i})">
      <span>🎥 Shot ${i+1}: ${s.t0}s–${s.t1}s (${s.size}, ${s.height})</span>
      ${state.shots.length>1?`<button onclick="event.stopPropagation();state.shots.splice(${i},1);selShot=Math.max(0,selShot-1);renderShots()">x</button>`:''}
    </div>`).join('');
  const s = state.shots[selShot]; if(!s) return;
  document.getElementById('shT0').value = s.t0;
  document.getElementById('shT1').value = s.t1;
  document.getElementById('shTarget').value = s.target;
  document.getElementById('shSize').value = s.size;
  document.getElementById('shHeight').value = s.height;
  document.getElementById('shMove').value = s.move;
  document.getElementById('shYaw').value = s.yaw;
  document.getElementById('shPitch').value = s.pitch;
  document.getElementById('shDist').value = s.dist;
  document.getElementById('lblYaw').textContent = s.yaw+'°';
  document.getElementById('lblPitch').textContent = s.pitch+'°';
  document.getElementById('lblDist').textContent = s.dist+'m';
}

function selectShot(i){ selShot=i; freeOrbit=false; timeSec=state.shots[i].t0+0.1; renderShots(); }
function addShot(){
  const last = state.shots[state.shots.length-1];
  const dur = Number(document.getElementById('sceneDur').value)||12;
  const t0 = last ? last.t1 : 0;
  state.shots.push({t0, t1:Math.max(t0+3, dur), target:'center', size:'wide', height:'high', yaw:-25, pitch:24, dist:9.0, move:'arc_r'});
  selShot = state.shots.length-1; renderShots();
}
function applyPresetDist(){
  const map = {cu:1.4, mcu:1.8, medium:2.6, full:3.4, wide:6.5, set:14.0};
  document.getElementById('shDist').value = map[document.getElementById('shSize').value] || 5.0;
}
function applyPresetPitch(){
  const map = {low:-10, chest:0, eye:5, high:26, top:62};
  document.getElementById('shPitch').value = map[document.getElementById('shHeight').value] ?? 5;
}
function saveShotEdit(){
  const s = state.shots[selShot]; if(!s) return;
  freeOrbit = false;
  s.t0 = Number(document.getElementById('shT0').value)||0;
  s.t1 = Number(document.getElementById('shT1').value)||6;
  s.target = document.getElementById('shTarget').value;
  s.size = document.getElementById('shSize').value;
  s.height = document.getElementById('shHeight').value;
  s.move = document.getElementById('shMove').value;
  s.yaw = Number(document.getElementById('shYaw').value);
  s.pitch = Number(document.getElementById('shPitch').value);
  s.dist = Number(document.getElementById('shDist').value);
  renderShots();
}
function useCurrentOrbit(){
  const s = state.shots[selShot]; if(!s) return;
  s.yaw = Math.round(orbYaw); s.pitch = Math.round(orbPitch); s.dist = Math.round(orbDist*10)/10;
  freeOrbit = false; renderShots();
}

function renderLists(){
  document.getElementById('charList').innerHTML = state.chars.map((c,i)=>`<div class="list-item"><span>🧑 ${c.name} (${c.hat})</span><button onclick="state.chars.splice(${i},1);renderLists();rebuildShotTargets();rebuildPreview()">x</button></div>`).join('');
  document.getElementById('vehList').innerHTML = state.vehs.map((v,i)=>`<div class="list-item"><span>🚗 ${v.kind}</span><button onclick="state.vehs.splice(${i},1);renderLists();rebuildShotTargets();rebuildPreview()">x</button></div>`).join('');
}

function addChar(){
  const [sx,sy] = document.getElementById('chStart').value.split(',').map(Number);
  const [ex,ey] = document.getElementById('chEnd').value.split(',').map(Number);
  state.chars.push({
    name: document.getElementById('chName').value.trim() || ('char'+(state.chars.length+1)),
    color: document.getElementById('chCol').value,
    hat: document.getElementById('chHat').value,
    prop: document.getElementById('chProp').value,
    sx:sx||0, sy:sy||-6, ex:ex||0, ey:ey||-6
  });
  renderLists(); rebuildShotTargets(); rebuildPreview();
}

function addVeh(){
  const [sx,sy] = document.getElementById('vehStart').value.split(',').map(Number);
  const [ex,ey] = document.getElementById('vehEnd').value.split(',').map(Number);
  state.vehs.push({
    kind: document.getElementById('vehKind').value,
    color: document.getElementById('vehCol').value,
    sx:sx||-12, sy:sy||0, ex:ex||12, ey:ey||0
  });
  renderLists(); rebuildShotTargets(); rebuildPreview();
}

// --- Three.js Live 3D Viewport + Mouse Orbit ---
const wrap = document.getElementById('canvasWrap');
const renderer = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true});
renderer.setSize(348, 618);
renderer.shadowMap.enabled = true;
wrap.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(48, 348/618, 0.1, 300);

let dragging=false, lx=0, ly=0;
wrap.addEventListener('mousedown', e=>{ dragging=true; lx=e.clientX; ly=e.clientY; freeOrbit=true; });
window.addEventListener('mouseup', ()=>dragging=false);
window.addEventListener('mousemove', e=>{
  if(!dragging) return;
  orbYaw -= (e.clientX - lx)*0.45;
  orbPitch = Math.max(-20, Math.min(78, orbPitch + (e.clientY - ly)*0.35));
  lx=e.clientX; ly=e.clientY;
});
wrap.addEventListener('wheel', e=>{ e.preventDefault(); freeOrbit=true; orbDist=Math.max(1.5, Math.min(32, orbDist + e.deltaY*0.01)); }, {passive:false});

const sun = new THREE.DirectionalLight(0xfff4dc, 1.4);
sun.position.set(14, 24, 15);
sun.castShadow = true;
scene.add(sun, new THREE.AmbientLight(0x9fb3d6, 0.72));

const dynamicGroup = new THREE.Group();
scene.add(dynamicGroup);
const actors = {chars:[], vehs:[]};

function rebuildPreview(){
  while(dynamicGroup.children.length) dynamicGroup.remove(dynamicGroup.children[0]);
  actors.chars=[]; actors.vehs=[];
  const mood = document.getElementById('lookMood').value;
  scene.background = new THREE.Color(mood==='night'?0x0d1526 : mood==='golden_hour'?0xf5b895 : mood==='interior'?0x2a241e : 0x7cb0f0);
  const loc = document.getElementById('locPreset').value;

  const gnd = new THREE.Mesh(new THREE.PlaneGeometry(140, 140), new THREE.MeshStandardMaterial({
    color: loc==='airport'?0x486b3f : (loc==='harbor'||loc==='highway_bridge')?0x1b4f72 : (loc==='lab'?0xeef2f6 : loc==='courtroom'?0x6b472c : loc==='prison'?0x4b5362 : loc==='bank_vault'?0xd5cbb8 : 0x3b4252)
  }));
  gnd.rotation.x = -Math.PI/2; gnd.receiveShadow = true; dynamicGroup.add(gnd);

  if(loc==='downtown' || loc==='highway_bridge' || loc==='airport'){
    const road = new THREE.Mesh(new THREE.BoxGeometry(90, 0.12, loc==='airport'?16:10), new THREE.MeshStandardMaterial({color:0x22252a}));
    road.receiveShadow = true; dynamicGroup.add(road);
    for(let x=-36;x<=36;x+=6){
      const dash = new THREE.Mesh(new THREE.BoxGeometry(2.5, 0.14, 0.25), new THREE.MeshStandardMaterial({color:loc==='airport'?0xf5f6fa:0xf0b92b}));
      dash.position.set(x, 0, 0); dynamicGroup.add(dash);
    }
  }
  if(loc==='downtown'){
    for(let i=-3;i<=3;i++){
      const h = 8 + Math.abs(i*3)%10;
      const b = new THREE.Mesh(new THREE.BoxGeometry(5.5, h, 5.5), new THREE.MeshStandardMaterial({color: i%2?0xd8dee9:0x4c566a}));
      b.position.set(i*7.5, h/2, -12); b.castShadow = true; dynamicGroup.add(b);
    }
  } else if(loc==='airport'){
    const twr = new THREE.Mesh(new THREE.BoxGeometry(4, 14, 4), new THREE.MeshStandardMaterial({color:0xdfe6e9}));
    twr.position.set(-14, 7, -14); dynamicGroup.add(twr);
    const hng = new THREE.Mesh(new THREE.BoxGeometry(16, 7, 12), new THREE.MeshStandardMaterial({color:0x7f8c8d}));
    hng.position.set(12, 3.5, -16); dynamicGroup.add(hng);
  } else if(loc==='prison'){
    for(let x=-4;x<=4;x++){
      const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.05,0.05,4), new THREE.MeshStandardMaterial({color:0x2c3e50}));
      bar.position.set(x*0.6, 2, -2); dynamicGroup.add(bar);
    }
  } else if(loc==='bank_vault' || loc==='courtroom'){
    for(let x=-5;x<=5;x+=5){
      const col = new THREE.Mesh(new THREE.CylinderGeometry(0.35,0.35,4.5), new THREE.MeshStandardMaterial({color:0xe8e2d5}));
      col.position.set(x, 2.25, -4); dynamicGroup.add(col);
    }
  }

  // 3D Stickmen
  state.chars.forEach(c=>{
    const g = new THREE.Group();
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 16), new THREE.MeshStandardMaterial({color:c.color}));
    body.scale.set(0.85, 1.35, 0.75); body.position.y = 0.95; body.castShadow = true;
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.32, 18, 18), new THREE.MeshStandardMaterial({color:0xfaf7f0}));
    head.position.y = 1.68; head.castShadow = true;
    const eyeL = new THREE.Mesh(new THREE.SphereGeometry(0.035), new THREE.MeshBasicMaterial({color:0x111111}));
    eyeL.position.set(-0.1, 1.72, 0.29);
    const eyeR = eyeL.clone(); eyeR.position.x = 0.1;
    if(c.hat!=='none'){
      const hat = new THREE.Mesh(new THREE.CylinderGeometry(0.28,0.34,0.25,16), new THREE.MeshStandardMaterial({color: c.hat==='police_cap'?0x1f2d4d : c.hat==='crown'?0xe8b730 : 0x333333}));
      hat.position.y = 1.98; g.add(hat);
    }
    const legL = new THREE.Mesh(new THREE.CylinderGeometry(0.03,0.03,0.6), new THREE.MeshStandardMaterial({color:0x1a1a1a}));
    legL.position.set(-0.1, 0.3, 0);
    const legR = legL.clone(); legR.position.x = 0.1;
    g.add(body, head, eyeL, eyeR, legL, legR);
    dynamicGroup.add(g);
    actors.chars.push({obj:g, legL, legR, sx:c.sx, sy:-c.sy, ex:c.ex, ey:-c.ey});
  });

  // 3D Vehicles + Wheels + Glass
  state.vehs.forEach(v=>{
    const g = new THREE.Group();
    const isAir = v.kind==='helicopter'||v.kind==='airliner';
    const bod = new THREE.Mesh(new THREE.BoxGeometry(isAir?5:3.8, isAir?1.2:0.7, isAir?1.5:1.8), new THREE.MeshStandardMaterial({color:v.color, roughness:0.28}));
    bod.position.y = isAir?7:0.65; bod.castShadow = true;
    const cab = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.65, 1.5), new THREE.MeshStandardMaterial({color:0x9be0f5, transparent:true, opacity:0.45}));
    cab.position.set(0, isAir?7.6:1.3, 0);
    g.add(bod, cab);
    if(!isAir && v.kind!=='speedboat'){
      [[-1.2,0.9],[-1.2,-0.9],[1.2,0.9],[1.2,-0.9]].forEach(([wx,wz])=>{
        const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.35,0.35,0.24,16), new THREE.MeshStandardMaterial({color:0x191b1f}));
        wh.rotation.x = Math.PI/2; wh.position.set(wx, 0.35, wz); g.add(wh);
      });
    }
    dynamicGroup.add(g);
    actors.vehs.push({obj:g, sx:v.sx, sy:-v.sy, ex:v.ex, ey:-v.ey});
  });
}

function animate(now){
  requestAnimationFrame(animate);
  const dt = Math.min(0.1, (now - lastTs)/1000); lastTs = now;
  const dur = Math.max(2, Number(document.getElementById('sceneDur').value)||12);
  document.getElementById('scrubBar').max = dur;
  if(playing) timeSec = (timeSec + dt) % dur;
  const u = timeSec / dur;
  document.getElementById('timeLbl').textContent = timeSec.toFixed(1) + ' s';
  if(playing) document.getElementById('scrubBar').value = timeSec.toFixed(1);

  actors.chars.forEach(a=>{
    a.obj.position.x = a.sx + (a.ex - a.sx)*u;
    a.obj.position.z = a.sy + (a.ey - a.sy)*u;
    const sw = Math.sin(timeSec*9)*0.55;
    a.legL.rotation.x = sw; a.legR.rotation.x = -sw;
  });
  actors.vehs.forEach(a=>{
    a.obj.position.x = a.sx + (a.ex - a.sx)*u;
    a.obj.position.z = a.sy + (a.ey - a.sy)*u;
  });

  // Camera from active Shot or Free Mouse Orbit
  let yaw = orbYaw, pitch = orbPitch, dist = orbDist, tx=0, ty=1.2, tz=0;
  let hudTxt = 'Free Mouse View (click Snap Shot to save)';
  if(!freeOrbit){
    const si = Math.max(0, state.shots.findIndex(s=>timeSec>=s.t0 && timeSec<=s.t1));
    const sh = state.shots[si] || state.shots[0];
    if(sh){
      const su = Math.max(0, Math.min(1, (timeSec - sh.t0)/Math.max(0.1, sh.t1 - sh.t0)));
      yaw = sh.yaw + (sh.move==='arc_r'?18*su : sh.move==='arc_l'?-18*su : 0);
      pitch = sh.pitch + (sh.move==='crane'?14*su : 0);
      dist = sh.dist * (sh.move==='push'?(1-0.25*su) : sh.move==='pull'?(1+0.3*su) : 1);
      if(sh.target.startsWith('char_')){
        const ac = actors.chars[Number(sh.target.split('_')[1])];
        if(ac){ tx=ac.obj.position.x; tz=ac.obj.position.z; ty=1.25; }
      } else if(sh.target.startsWith('veh_')){
        const av = actors.vehs[Number(sh.target.split('_')[1])];
        if(av){ tx=av.obj.position.x; tz=av.obj.position.z; ty=1.1; }
      }
      orbYaw=yaw; orbPitch=pitch; orbDist=dist;
      hudTxt = `Shot ${state.shots.indexOf(sh)+1} · ${sh.size} · ${sh.height}`;
    }
  }
  document.getElementById('hudShot').textContent = hudTxt;
  const ry = yaw*Math.PI/180, rp = pitch*Math.PI/180;
  camera.position.set(tx + dist*Math.sin(ry)*Math.cos(rp), ty + dist*Math.sin(rp), tz + dist*Math.cos(ry)*Math.cos(rp));
  camera.lookAt(tx, ty, tz);
  renderer.render(scene, camera);
}
renderLists(); rebuildShotTargets(); rebuildPreview(); requestAnimationFrame(animate);

function togglePlay(){
  playing = !playing;
  document.getElementById('playBtn').textContent = playing ? 'Pause' : 'Play';
}

function recordWebM(){
  const dur = Math.max(2, Number(document.getElementById('sceneDur').value)||12);
  freeOrbit = false; timeSec = 0; playing = true;
  const stream = renderer.domElement.captureStream(30);
  const rec = new MediaRecorder(stream, {mimeType:'video/webm'});
  const chunks = [];
  rec.ondataavailable = e=>{ if(e.data.size) chunks.push(e.data); };
  rec.onstop = ()=>{
    const blob = new Blob(chunks, {type:'video/webm'});
    document.getElementById('studioStatus').textContent = 'Recorded WebM! Switch to Tab 2 (AI Voiceover & Subtitles) — it is already loaded!';
    document.getElementById('dubVideo').src = URL.createObjectURL(blob);
    const dt = new DataTransfer();
    dt.items.add(new File([blob], 'studio_recording.webm', {type:'video/webm'}));
    document.getElementById('dubFile').files = dt.files;
  };
  rec.start();
  document.getElementById('studioStatus').textContent = `Recording multi-shot 3D canvas for ${dur}s...`;
  setTimeout(()=>rec.stop(), dur*1000);
}

async function renderBlender(){
  const payload = {
    location: document.getElementById('locPreset').value,
    look: document.getElementById('lookMood').value,
    duration: Number(document.getElementById('sceneDur').value)||12,
    chars: state.chars, vehs: state.vehs, shots: state.shots,
    script: document.getElementById('studioScript').value
  };
  document.getElementById('studioStatus').textContent = 'Starting Blender render (auto EEVEE/Cycles)...';
  const res = await fetch('/api/render_blender', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
  const j = await res.json();
  pollJob(j.job_id, 'studioStatus', (out)=>{
    document.getElementById('studioStatus').textContent = 'DONE: ' + out;
  });
}

async function refreshVideos(){
  const r = await fetch('/api/videos'); const j = await r.json();
  const sel = document.getElementById('dubServerPath');
  sel.innerHTML = '<option value="">-- upload above or pick --</option>' + j.videos.map(p=>`<option value="${p}">${p}</option>`).join('');
}

function previewLocalVideo(inp){
  if(inp.files && inp.files[0]) document.getElementById('dubVideo').src = URL.createObjectURL(inp.files[0]);
}

async function runDub(){
  const fd = new FormData();
  const f = document.getElementById('dubFile').files[0];
  const sp = document.getElementById('dubServerPath').value;
  if(f) fd.append('video', f);
  else if(sp) fd.append('server_path', sp);
  else { alert('Please upload a video or pick one from the list.'); return; }
  fd.append('script', document.getElementById('dubScript').value);
  fd.append('voice', document.getElementById('dubVoice').value);
  fd.append('speed', document.getElementById('dubSpeed').value);
  fd.append('sfx', document.getElementById('dubSfx').value);
  fd.append('cap_y', document.getElementById('dubCapY').value);

  document.getElementById('dubBtn').disabled = true;
  document.getElementById('dubStatus').textContent = 'Generating Kokoro voiceover, Whisper word timing & captions...';
  const r = await fetch('/api/dub', {method:'POST', body:fd});
  const j = await r.json();
  pollJob(j.job_id, 'dubStatus', (outUrl)=>{
    document.getElementById('dubBtn').disabled = false;
    const v = document.getElementById('dubVideo'); v.src = outUrl; v.play();
    const a = document.getElementById('dubDownload'); a.href = outUrl; a.style.display = 'block';
  }, ()=>{ document.getElementById('dubBtn').disabled = false; });
}

async function pollJob(id, boxId, onDone, onErr){
  const iv = setInterval(async ()=>{
    const r = await fetch('/api/job?id='+id); const j = await r.json();
    document.getElementById(boxId).textContent = j.log || j.status;
    if(j.status==='done'){ clearInterval(iv); onDone(j.result); }
    if(j.status==='error'){ clearInterval(iv); if(onErr) onErr(); }
  }, 1500);
}
</script>
</body>
</html>
"""


def _build_scene_from_ui(proj_dir, data):
    os.makedirs(proj_dir, exist_ok=True)
    lines = [{"text": ln.strip()} for ln in data.get("script", "Hello world!").splitlines() if ln.strip()]
    json.dump({"title": "Studio Project", "voice": "am_liam+am_puck", "speed": 1.2, "pause": 0.08, "lines": lines},
              open(os.path.join(proj_dir, "script.json"), "w", encoding="utf-8"), indent=1)
    chars_spec = {}
    for c in data.get("chars", []):
        chars_spec[c["name"]] = {"outfit": c.get("color", "#e67e22"), "hat": c.get("hat", "flat_cap"), "extras": ["belt"]}
    json.dump({"chars": chars_spec}, open(os.path.join(proj_dir, "cast.json"), "w", encoding="utf-8"), indent=1)

    loc = data.get("location", "downtown")
    look = data.get("look", "sunny")
    dur = float(data.get("duration", 12))
    py_lines = [
        "from studio import *",
        "use_3d_world(True, stickman_3d=True, pbr=True, outline=True)",
        "A = V(0, 0, 0)",
        f"set_{loc}(A)",
        "t_end = max(T.dur, " + str(dur) + ")",
    ]
    for idx, c in enumerate(data.get("chars", [])):
        nm = c["name"]
        z = 0.14 if loc in ("downtown", "highway_bridge") else 0.02
        py_lines.append(f"char_{idx} = char({nm!r}, A + V({c['sx']}, {c['sy']}, {z}), face=1, expr='grin')")
        py_lines.append(f"char_{idx}.walk(0.0, t_end, A + V({c['ex']}, {c['ey']}, {z}))")
        if c.get("prop") and c["prop"] != "none":
            py_lines.append(f"char_{idx}.hold_3d({c['prop']!r}, side='r')")
    for idx, v in enumerate(data.get("vehs", [])):
        kd = v["kind"]
        if kd in ("helicopter", "airliner"):
            py_lines.append(f"veh_{idx} = aircraft({kd!r}, at=A + V({v['sx']}, {v['sy']}, 10), color={v['color']!r}).fly_path(0.0, t_end, [A + V({v['ex']}, {v['ey']}, 10)])")
        elif kd == "speedboat":
            py_lines.append(f"veh_{idx} = boat({kd!r}, at=A + V({v['sx']}, {v['sy']}, -0.8), color={v['color']!r}).sail_path(0.0, t_end, [A + V({v['ex']}, {v['ey']}, -0.8)])")
        else:
            py_lines.append(f"veh_{idx} = vehicle({kd!r}, at=A + V({v['sx']}, {v['sy']}, 0.04), color={v['color']!r}, headlights=True).drive(0.0, t_end, A + V({v['ex']}, {v['ey']}, 0.04))")

    shots = data.get("shots") or [{"t0": 0, "t1": dur, "target": "center", "size": "wide", "height": "eye", "yaw": -30, "pitch": 10, "dist": 7.0, "move": "arc_r"}]
    for i, sh in enumerate(shots):
        tg = "A" if sh.get("target", "center") == "center" else sh["target"]
        t0, t1 = float(sh["t0"]), float(sh["t1"])
        if i == len(shots) - 1:
            t1_expr = f"max({t1}, t_end)"
        else:
            t1_expr = str(t1)
        mv = sh.get("move", "arc_r")
        beat = ".arc(18)" if mv == "arc_r" else ".arc(-18)" if mv == "arc_l" else ".push(0.35)" if mv == "push" else ".pull(0.35)" if mv == "pull" else ".crane(12)"
        follow_s = f".follow({tg}, lag=0.18)" if tg != "A" else ""
        py_lines.append(f"Cam({t0}, {t1_expr}, {tg}, size={sh['size']!r}, height={sh['height']!r}, yaw={sh['yaw']}, pitch={sh['pitch']}, dist={sh['dist']}, look={look!r}, into='cut'){follow_s}{beat}")
    open(os.path.join(proj_dir, "scene.py"), "w", encoding="utf-8").write("\n".join(py_lines) + "\n")


class StudioHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        b = json.dumps(obj).encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/":
            b = HTML.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b); return
        if u.path == "/api/videos":
            vids = []
            for base in (PROJECTS_DIR, os.path.join(ROOT, "examples")):
                for r, _, fs in os.walk(base):
                    for fn in fs:
                        if fn.lower().endswith((".mp4", ".webm")):
                            vids.append(os.path.relpath(os.path.join(r, fn), ROOT).replace("\\", "/"))
            return self._json({"videos": sorted(vids)})
        if u.path == "/api/job":
            jid = urllib.parse.parse_qs(u.query).get("id", [""])[0]
            with JOB_LOCK:
                return self._json(JOBS.get(jid, {"status": "error", "log": "unknown job"}))
        if u.path.startswith("/files/"):
            rel = urllib.parse.unquote(u.path[7:]).lstrip("/")
            fp = os.path.abspath(os.path.join(ROOT, rel))
            if not fp.startswith(os.path.abspath(ROOT)) or not os.path.exists(fp):
                self.send_error(404); return
            data = open(fp, "rb").read()
            self.send_response(200); self.send_header("Content-Type", "video/mp4" if fp.endswith(".mp4") else "video/webm")
            self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
        self.send_error(404)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/api/render_blender":
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n).decode("utf-8"))
            jid = str(int(time.time() * 1000))
            proj = os.path.join(PROJECTS_DIR, f"proj_{jid}")
            _build_scene_from_ui(proj, data)
            with JOB_LOCK:
                JOBS[jid] = {"status": "running", "log": "Building cast & voice...", "result": ""}
            def worker():
                try:
                    for cmd in (
                        [PY, os.path.join(KIT, "chars.py"), proj],
                        [PY, os.path.join(KIT, "voice.py"), proj],
                        [BL, "-b", "--factory-startup", "--python", os.path.join(KIT, "render.py"), "--", proj, "--preview"],
                        [PY, os.path.join(KIT, "finish.py"), proj],
                    ):
                        with JOB_LOCK: JOBS[jid]["log"] = f"Running {os.path.basename(cmd[1] if cmd[0]==PY else cmd[4])}..."
                        subprocess.run(cmd, check=True)
                    rel = os.path.relpath(os.path.join(proj, "final.mp4"), ROOT).replace("\\", "/")
                    with JOB_LOCK: JOBS[jid] = {"status": "done", "log": f"Finished: {rel}", "result": "/files/" + rel}
                except Exception as e:
                    with JOB_LOCK: JOBS[jid] = {"status": "error", "log": str(e), "result": ""}
            threading.Thread(target=worker, daemon=True).start()
            return self._json({"job_id": jid})

        if u.path == "/api/dub":
            n = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(n)
            ct = self.headers.get("Content-Type", "")
            msg = BytesParser(policy=email_default).parsebytes(f"Content-Type: {ct}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8") + raw_body)
            fields, files = {}, {}
            for part in msg.iter_parts():
                name_p = part.get_param("name", header="content-disposition")
                if not name_p: continue
                fn_p = part.get_filename()
                if fn_p:
                    files[name_p] = (fn_p, part.get_payload(decode=True))
                else:
                    fields[name_p] = part.get_content()
            jid = str(int(time.time() * 1000))
            out_dir = os.path.join(PROJECTS_DIR, f"dub_{jid}"); os.makedirs(out_dir, exist_ok=True)
            if "video" in files:
                fn_p, payload_b = files["video"]
                in_vid = os.path.join(out_dir, os.path.basename(fn_p))
                open(in_vid, "wb").write(payload_b)
            else:
                sp = fields.get("server_path", "")
                in_vid = os.path.abspath(os.path.join(ROOT, sp))
            script = fields.get("script", "")
            voice = fields.get("voice", "am_liam+am_puck")
            speed = float(fields.get("speed", "1.18"))
            cap_y = float(fields.get("cap_y", "0.72"))
            sfx_raw = fields.get("sfx", "").strip()
            cues = []
            for part in sfx_raw.split(","):
                if "@" in part:
                    k, ts = part.split("@", 1)
                    cues.append({"kind": k.strip(), "t": float(ts.strip()), "vol": 0.6})
            out_vid = os.path.join(out_dir, "final_dubbed.mp4")
            with JOB_LOCK:
                JOBS[jid] = {"status": "running", "log": "Synthesizing Kokoro voiceover & Whisper timing...", "result": ""}
            def worker():
                try:
                    sys.path.insert(0, KIT)
                    import dub
                    dub.dub_video(in_vid, script, out_path=out_vid, voice=voice, speed=speed, sfx_cues=cues or None, cap_y=cap_y,
                                  progress_cb=lambda p: JOBS[jid].update(log=f"Burning captions & encoding: {p}%"))
                    rel = os.path.relpath(out_vid, ROOT).replace("\\", "/")
                    with JOB_LOCK: JOBS[jid] = {"status": "done", "log": f"Dubbed video ready: {rel}", "result": "/files/" + rel}
                except Exception as e:
                    with JOB_LOCK: JOBS[jid] = {"status": "error", "log": str(e), "result": ""}
            threading.Thread(target=worker, daemon=True).start()
            return self._json({"job_id": jid})
        self.send_error(404)


if __name__ == "__main__":
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8765
    print(f"Stickman 3D Studio running at http://localhost:{port}", flush=True)
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(f"http://localhost:{port}")).start()
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("127.0.0.1", port), StudioHandler) as httpd:
        httpd.serve_forever()
