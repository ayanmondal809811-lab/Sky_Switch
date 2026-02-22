from flask import Flask, render_template_string, jsonify, request, session, redirect, url_for
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)
app.secret_key = 'sky_switch_secret_key_123'

# --- ডেটা স্টোরেজ ---
command_queue = []
# ESP8266 Pin Mapping: D0=16, D1=5, D2=4, D3=0, D4=2, D5=14, D6=12, D7=13, D8=15
pin_list = ["16", "5", "4", "0", "2", "14", "12", "13", "15"]
devices = {p: {"name": f"Switch D{pin_list.index(p)}", "state": 0} for p in pin_list}

STYLE = """
<style>
    :root { --neon-blue: #00d2ff; --neon-green: #39ff14; --bg-dark: #020617; }
    body { background: var(--bg-dark); color: white; font-family: 'Rajdhani', sans-serif; text-align: center; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 20px; padding: 20px; }
    .card { background: rgba(15, 23, 42, 0.7); border: 1px solid rgba(0, 210, 255, 0.3); border-radius: 15px; padding: 20px; backdrop-filter: blur(10px); }
    .active { border-color: var(--neon-green); box-shadow: 0 0 15px rgba(57, 255, 20, 0.2); }
    button { width: 100%; padding: 10px; border-radius: 8px; cursor: pointer; font-weight: bold; margin-top: 10px; border: 1px solid var(--neon-blue); background: transparent; color: var(--neon-blue); }
    .on { background: var(--neon-green); color: black; border: none; }
</style>
"""

HUB_PAGE = f"""
<!DOCTYPE html>
<html>
<head><title>SkySwitch Hub</title>{STYLE}</head>
<body>
    <h1>SKYSWITCH MASTER CONTROL</h1>
    <div class="grid" id="grid"></div>
    <script>
        async function load() {{
            const res = await fetch('/status');
            const data = await res.json();
            const grid = document.getElementById('grid');
            grid.innerHTML = '';
            for (const [pin, info] of Object.entries(data)) {{
                const isOn = info.state == 1;
                grid.innerHTML += `<div class="card ${{isOn ? 'active' : ''}}">
                    <h3>${{info.name}}</h3>
                    <p>GPIO: ${{pin}}</p>
                    <button onclick="toggle('${{pin}}', ${{isOn?0:1}})" class="${{isOn?'on':''}}">
                        ${{isOn ? 'TURN OFF' : 'TURN ON'}}
                    </button>
                </div>`;
            }}
        }}
        function toggle(p, s) {{ fetch(`/send/${{p}}/${{s}}`).then(() => load()); }}
        setInterval(load, 3000); load();
    </script>
</body>
</html>
"""

@app.route('/')
def index(): return render_template_string(HUB_PAGE)

@app.route('/status')
def get_status(): return jsonify(devices)

@app.route('/send/<pin>/<state>')
def send_command(pin, state):
    if pin in devices:
        devices[pin]['state'] = int(state)
        command_queue.append(f"{pin}:{state}")
        return jsonify({"status": "ok"})
    return jsonify({"status": "error"}), 400

@app.route('/get')
def get_command():
    if command_queue: return jsonify({"cmd": command_queue.pop(0)})
    return jsonify({"cmd": "none"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))