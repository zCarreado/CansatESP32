# app.py  →  pip install flask
from flask import Flask, jsonify, render_template_string
import sqlite3

app = Flask(__name__)
DB_PATH = "vuelo.db"

HTML = """
<!DOCTYPE html><html><head>
<title>Sonda</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
  body { font-family: sans-serif; padding: 20px; background: #f5f5f5; }
  .card { background: white; border-radius: 8px; padding: 16px; margin-bottom: 16px; }
  canvas { max-height: 200px; }
</style>
</head><body>
<h2>Telemetría de vuelo</h2>
<div class="card"><canvas id="cAlt"></canvas></div>
<div class="card"><canvas id="cTemp"></canvas></div>
<div class="card"><canvas id="cAcel"></canvas></div>
<script>
async function cargar() {
  const r = await fetch('/datos?n=300');
  const d = await r.json();
  const labels = d.map(x => x.ts_pc.substr(11,8));
  const opts = { animation: false, elements: { point: { radius: 0 }},
                 scales: { x: { ticks: { maxTicksLimit: 8 }}}};

  new Chart(document.getElementById('cAlt'), {
    type:'line', options: {...opts, plugins:{title:{display:true,text:'Altitud (m)'}}},
    data:{ labels, datasets:[{ data: d.map(x=>x.alt), borderColor:'#378ADD',
           borderWidth:1.5, fill:false, tension:0.2 }]}
  });
  new Chart(document.getElementById('cTemp'), {
    type:'line', options:{...opts, plugins:{title:{display:true,text:'Temperatura (°C)'}}},
    data:{ labels, datasets:[{ data: d.map(x=>x.temp), borderColor:'#D85A30',
           borderWidth:1.5, fill:false, tension:0.2 }]}
  });
  new Chart(document.getElementById('cAcel'), {
    type:'line', options:{...opts, plugins:{title:{display:true,text:'Aceleración (m/s²)'}}},
    data:{ labels, datasets:[
      { label:'X', data:d.map(x=>x.ax), borderColor:'#7F77DD', borderWidth:1.5, fill:false, tension:0.2 },
      { label:'Y', data:d.map(x=>x.ay), borderColor:'#1D9E75', borderWidth:1.5, fill:false, tension:0.2 },
      { label:'Z', data:d.map(x=>x.az), borderColor:'#E8593C', borderWidth:1.5, fill:false, tension:0.2 }
    ]}
  });
}
cargar();
setInterval(cargar, 2000);   // refresca cada 2 segundos
</script>
</body></html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/datos")
def datos():
    n = request.args.get("n", 300, type=int)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT * FROM mediciones ORDER BY id DESC LIMIT ?", (n,)
    ).fetchall()
    return jsonify([dict(r) for r in reversed(rows)])

if __name__ == "__main__":
    from flask import request
    app.run(debug=True, port=5000)