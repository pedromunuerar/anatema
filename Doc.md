1️⃣ Verificar que Ollama responde
bash

# Health check básico
curl http://localhost:11434/

# Debería responder algo como: Ollama is running

2️⃣ Listar modelos disponibles
bash

# Endpoint /api/tags
curl http://localhost:11434/api/tags

# Respuesta esperada (formato):
{
  "models": [
    {
      "name": "qwen2.5-coder:3b",
      "modified_at": "2024-...",
      "size": 1234567890
    }
  ]
}

3️⃣ Ver información de un modelo específico
bash

# Endpoint /api/show
curl -X POST http://localhost:11434/api/show \
  -d '{
    "model": "qwen2.5-coder:3b"
  }'

4️⃣ Probar generación simple (no streaming)
bash

# Endpoint /api/generate
curl -X POST http://localhost:11434/api/generate \
  -d '{
    "model": "qwen2.5-coder:3b",
    "prompt": "Hola, ¿cómo estás?",
    "stream": false
  }'

5️⃣ Probar chat (no streaming)
bash

# Endpoint /api/chat
curl -X POST http://localhost:11434/api/chat \
  -d '{
    "model": "qwen2.5-coder:3b",
    "messages": [
      {
        "role": "user",
        "content": "Hola, ¿cómo estás?"
      }
    ],
    "stream": false
  }'

6️⃣ Probar streaming
bash

# Con streaming para ver la diferencia
curl -X POST http://localhost:11434/api/chat \
  -d '{
    "model": "qwen2.5-coder:3b",
    "messages": [
      {
        "role": "user",
        "content": "Cuéntame un chiste corto"
      }
    ],
    "stream": true
  }'

7️⃣ Probar el endpoint compatible con OpenAI
bash

# Endpoint /v1/chat/completions (OpenAI compatible)
curl -X POST http://localhost:11434/v1/chat/completions \
  -d '{
    "model": "qwen2.5-coder:3b",
    "messages": [
      {
        "role": "user",
        "content": "Hola desde OpenAI compatible"
      }
    ],
    "stream": false
  }'

📝 Si todo funciona bien con Ollama directo, probamos tu proxy

Una vez que confirmes que los comandos directos a Ollama funcionan, prueba lo mismo pero apuntando a tu proxy:
bash

# Probar /api/tags a través del proxy
curl http://localhost:8000/api/tags

# Probar /api/chat a través del proxy
curl -X POST http://localhost:8000/api/chat \
  -d '{
    "model": "qwen2.5-coder:3b",
    "messages": [
      {
        "role": "user",
        "content": "Hola proxy, ¿funcionas?"
      }
    ],
    "stream": false
  }'


  https://chat.deepseek.com/a/chat/s/ec8bb8e2-1b2c-47b4-9fbd-22e1f49dcc76

source venv/bin/activate
uvicorn proxy_pro:app --port 8000 --reload