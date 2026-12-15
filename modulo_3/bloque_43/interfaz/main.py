"""Interfaz web mínima de nexo_desk: una página que envía la pregunta a la API.

La dirección de la API llega por la variable API_URL. Dentro de Compose es
http://api:8000 (el nombre del servicio), nunca localhost.
"""
import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
app = FastAPI(title="Interfaz de nexo_desk")

PAGINA = """<!doctype html>
<html lang="es"><meta charset="utf-8">
<title>nexo_desk</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 16px;color:#1f2937}
 h1{margin-bottom:4px} p.sub{color:#6b7280;margin-top:0}
 input{width:75%;padding:8px;font-size:15px} button{padding:8px 14px;font-size:15px}
 pre{white-space:pre-wrap;background:#f3f4f6;padding:14px;border-radius:6px;line-height:1.5}
 .fuentes{font-size:13px;color:#4b5563}
 h2{margin-top:36px;border-top:1px solid #e5e7eb;padding-top:20px}
 select{padding:8px;font-size:15px;max-width:100%}
 table{border-collapse:collapse;width:100%;margin-top:12px;font-size:14px}
 td,th{border-bottom:1px solid #e5e7eb;padding:6px 8px;text-align:left;vertical-align:top}
 .OK{color:#047857;font-weight:600} .ALERTA{color:#b91c1c;font-weight:600}
 details pre{font-size:13px}
</style>
<h1>nexo_desk</h1>
<p class="sub">Asistente para el operador junior de Control-M. Solo guía: no ejecuta nada.</p>
<input id="q" placeholder="Ej.: Se cayeron los microservicios del Control-M/Server, ¿qué hago?">
<button onclick="preguntar()">Preguntar</button>
<pre id="r"></pre>
<div class="fuentes" id="f"></div>

<h2>Revisión diaria</h2>
<p class="sub">Revisa un estado simulado del ambiente. Cada ALERTA trae los pasos a seguir y su fuente.</p>
<select id="estado"></select>
<button onclick="revisar()">Revisar</button>
<p id="resumen"></p>
<table id="tabla"></table>
<script>
function esc(t) {
  return String(t).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
}
async function cargarEstados() {
  const r = await fetch("/estados");
  if (!r.ok) return;
  const sel = document.getElementById("estado");
  for (const e of await r.json()) {
    const o = document.createElement("option");
    o.value = e.estado; o.textContent = e.estado + " — " + e.descripcion;
    sel.appendChild(o);
  }
}
async function revisar() {
  const tabla = document.getElementById("tabla");
  document.getElementById("resumen").textContent = "Revisando...";
  tabla.innerHTML = "";
  const estado = encodeURIComponent(document.getElementById("estado").value);
  const r = await fetch("/revisar?estado=" + estado);
  const d = await r.json();
  if (!r.ok) { document.getElementById("resumen").textContent = JSON.stringify(d); return; }
  document.getElementById("resumen").textContent =
    `${d.fecha} ${d.hora} · ${d.resumen.ok} OK, ${d.resumen.alerta} ALERTA · guardado en ${d.informe}`;
  let html = "<tr><th>Punto</th><th>Resultado</th><th>Detalle</th></tr>";
  for (const p of d.puntos) {
    let detalle = esc(p.detalle);
    if (p.procedimiento) {
      detalle += `<details><summary>Qué hacer</summary><pre>${esc(p.procedimiento.pasos)}</pre>` +
        `<div class="fuentes">Fuentes: ${esc(p.procedimiento.fuentes.join(", "))}</div></details>`;
    }
    html += `<tr><td>${esc(p.punto)}</td><td class="${esc(p.resultado)}">${esc(p.resultado)}</td><td>${detalle}</td></tr>`;
  }
  tabla.innerHTML = html;
}
cargarEstados();

async function preguntar() {
  document.getElementById("r").textContent = "Consultando...";
  document.getElementById("f").textContent = "";
  const q = encodeURIComponent(document.getElementById("q").value);
  const r = await fetch("/preguntar?texto=" + q);
  const datos = await r.json();
  if (r.ok) {
    document.getElementById("r").textContent = datos.respuesta;
    document.getElementById("f").textContent =
      datos.fuentes.length ? "Fuentes: " + datos.fuentes.join(", ") : "Sin fuentes.";
  } else {
    document.getElementById("r").textContent = JSON.stringify(datos, null, 2);
  }
}
</script></html>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


def llamar_api(ruta, cuerpo=None):
    """Llama a la API y devuelve su respuesta tal cual, con el mismo estado HTTP."""
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    peticion = urllib.request.Request(
        API_URL + ruta, data=datos, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(peticion, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return JSONResponse(json.loads(e.read()), status_code=e.code)
    except OSError:
        return JSONResponse(
            {"codigo": "api_no_disponible", "mensaje": "No se pudo contactar a la API."},
            status_code=502,
        )


@app.get("/preguntar")
def preguntar(texto: str):
    return llamar_api("/consultas", {"pregunta": texto})


@app.get("/estados")
def estados():
    return llamar_api("/revision/estados")


@app.get("/revisar")
def revisar(estado: str):
    return llamar_api("/revision", {"estado": estado})
