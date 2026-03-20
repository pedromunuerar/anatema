# Agent Executor

Ejecuta automáticamente las acciones generadas por el Agente de Coding.

## Uso rápido

```bash
# Desde archivo JSON
python agent_executor.py respuesta.json

# Desde string JSON
python agent_executor.py '{"accion": "crear_proyecto", "proyecto": {...}}'

# Desde stdin
cat respuesta.json | python agent_executor.py --stdin

# Generar ejemplo
python agent_executor.py --ejemplo