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
</style>
<h1>nexo_desk</h1>
<p class="sub">Asistente para el operador junior de Control-M. Solo guía: no ejecuta nada.</p>
<input id="q" placeholder="Ej.: Se cayeron los microservicios del Control-M/Server, ¿qué hago?">
<button onclick="preguntar()">Preguntar</button>
<pre id="r"></pre>
<div class="fuentes" id="f"></div>
<script>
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


@app.get("/preguntar")
def preguntar(texto: str):
    datos = json.dumps({"pregunta": texto}).encode()
    peticion = urllib.request.Request(
        API_URL + "/consultas", data=datos, headers={"Content-Type": "application/json"}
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
