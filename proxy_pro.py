from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse, Response
import requests
import json
import time

app = FastAPI()

# Configuración
OLLAMA_URL = "http://localhost:11434"  # URL base de Ollama
OPENAI_URL = "https://api.openai.com/v1/chat/completions"
OPENAI_KEY = "TU_API_KEY"

# 🔺 routing inteligente
def route(body):
    text = json.dumps(body).lower()
    """if len(text) > 4000:
        return "cloud"
    if "analyze entire repo" in text:
        return "cloud"
    """
    return "local"

# 🧠 logging limpio
def log_request(endpoint, body, target):
    print("\n====================")
    print(f"📩 ENDPOINT: {endpoint}")
    print(f"📩 TARGET: {target}")
    if body:
        print(json.dumps(body, indent=2))
    print("====================\n")

# 🔥 STREAMING handler
def stream_response(response):
    for chunk in response.iter_lines():
        if chunk:
            yield chunk + b"\n"

# 📋 Función auxiliar para proxy GET
async def proxy_ollama_get(endpoint: str):
    url = f"{OLLAMA_URL}{endpoint}"
    response = requests.get(url, headers={"Content-Type": "application/json"})
    return JSONResponse(content=response.json(), status_code=response.status_code)

# 📋 Función auxiliar para proxy POST
async def proxy_ollama_post(endpoint: str, request: Request):
    url = f"{OLLAMA_URL}{endpoint}"
    body = await request.json()
    response = requests.post(url, headers={"Content-Type": "application/json"}, json=body)
    return JSONResponse(content=response.json(), status_code=response.status_code)

# 🎯 Endpoints específicos de Ollama
@app.get("/api/tags")
async def get_tags():
    """Endpoint para listar modelos disponibles"""
    return await proxy_ollama_get("/api/tags")

@app.post("/api/chat")
async def chat_completion(request: Request):
    """Endpoint de chat de Ollama (no compatible con OpenAI)"""
    body = await request.json()
    log_request("/api/chat", body, "local")
    
    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json=body,
        stream=body.get("stream", False)
    )
    
    if body.get("stream", False):
        return StreamingResponse(
            stream_response(response),
            media_type="application/x-ndjson"
        )
    else:
        return JSONResponse(content=response.json())

@app.post("/api/generate")
async def generate(request: Request):
    """Endpoint de generación de Ollama"""
    body = await request.json()
    log_request("/api/generate", body, "local")
    
    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json=body,
        stream=body.get("stream", False)
    )
    
    if body.get("stream", False):
        return StreamingResponse(
            stream_response(response),
            media_type="application/x-ndjson"
        )
    else:
        return JSONResponse(content=response.json())

@app.get("/api/ps")
async def ps():
    """Endpoint para ver modelos en ejecución"""
    return await proxy_ollama_get("/api/ps")

@app.post("/api/pull")
async def pull(request: Request):
    """Endpoint para descargar modelos"""
    body = await request.json()
    log_request("/api/pull", body, "local")
    
    response = requests.post(
        f"{OLLAMA_URL}/api/pull",
        json=body,
        stream=True
    )
    
    return StreamingResponse(
        stream_response(response),
        media_type="application/x-ndjson"
    )

# 🎯 Endpoint compatible con OpenAI (para Roo Code)
@app.post("/v1/chat/completions")
async def proxy_openai_compatible(request: Request):
    body = await request.json()
    use_stream = body.get("stream", False)
    target = route(body)
    
    # cambiar modelo según destino
    if target == "local":
        url = f"{OLLAMA_URL}/v1/chat/completions"  # Usa el endpoint compatible de Ollama
        body["model"] = body.get("model", "mistral")
        headers = {"Content-Type": "application/json"}
    else:
        url = OPENAI_URL
        body["model"] = "gpt-4o"
        headers = {
            "Authorization": f"Bearer {OPENAI_KEY}",
            "Content-Type": "application/json"
        }
    
    log_request("/v1/chat/completions", body, target)
    
    # 🚀 STREAMING
    if use_stream:
        response = requests.post(url, headers=headers, json=body, stream=True)
        return StreamingResponse(
            stream_response(response),
            media_type="text/event-stream"
        )
    
    # 📦 NORMAL
    else:
        start = time.time()
        response = requests.post(url, headers=headers, json=body)
        duration = time.time() - start
        print(f"⏱️ Tiempo: {duration:.2f}s")
        return JSONResponse(content=response.json())

# 🔄 Health check
@app.get("/")
@app.get("/health")
async def health():
    return {"status": "ok", "service": "ollama-proxy"}

# 🚀 Punto de entrada para compatibilidad total con Ollama
@app.api_route("/{path:path}", methods=["GET", "POST"])
async def catch_all(path: str, request: Request):
    """Captura cualquier otro endpoint y lo reenvía a Ollama"""
    url = f"{OLLAMA_URL}/{path}"
    
    # Log para debug
    print(f"🔄 Proxy genérico: {request.method} /{path}")
    
    if request.method == "GET":
        response = requests.get(url)
        # Intentar parsear como JSON, si no, devolver raw
        try:
            return JSONResponse(content=response.json(), status_code=response.status_code)
        except:
            return Response(content=response.content, status_code=response.status_code)
    else:  # POST
        try:
            body = await request.json()
            response = requests.post(url, json=body)
            return JSONResponse(content=response.json(), status_code=response.status_code)
        except:
            # Si no es JSON, reenviar raw
            body = await request.body()
            response = requests.post(url, data=body)
            return Response(content=response.content, status_code=response.status_code)