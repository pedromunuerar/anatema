#!/usr/bin/env python3
"""
Agent Executor - Ejecuta las acciones generadas por el Agente de Coding

Este script toma la salida JSON del agente y ejecuta las acciones correspondientes:
- Crear proyectos (carpetas y archivos)
- Instalar dependencias
- Ejecutar comandos
- etc.
"""

import json
import os
import sys
import subprocess
import argparse
from pathlib import Path
from typing import Dict, Any, List


class AgentExecutor:
    """Ejecuta las acciones definidas en el JSON del agente."""
    
    def __init__(self, json_input: str):
        """
        Inicializa el ejecutor con el JSON del agente.
        
        Args:
            json_input: String JSON o ruta a archivo JSON
        """
        self.data = self._load_json(json_input)
        self.current_dir = Path.cwd()
        self.project_root = None
        
    def _load_json(self, json_input: str) -> Dict[str, Any]:
        """Carga el JSON desde string o archivo."""
        try:
            # Intentar cargar como archivo primero
            if os.path.isfile(json_input):
                with open(json_input, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # Intentar cargar como string JSON
                return json.loads(json_input)
        except json.JSONDecodeError as e:
            raise ValueError(f"Error decodificando JSON: {e}")
        except Exception as e:
            raise ValueError(f"Error cargando JSON: {e}")
    
    def execute(self):
        """Ejecuta la acción principal del agente."""
        accion = self.data.get('accion')
        
        if not accion:
            raise ValueError("El JSON no contiene una clave 'accion'")
        
        print(f"\n🚀 Ejecutando acción: {accion}")
        
        if accion == 'crear_proyecto':
            self._ejecutar_crear_proyecto()
        elif accion == 'generar_codigo':
            self._ejecutar_generar_codigo()
        elif accion == 'instalar_dependencias':
            self._ejecutar_instalar_dependencias()
        elif accion == 'ejecutar_comandos':
            self._ejecutar_comandos()
        else:
            print(f"⚠️  Acción '{accion}' no implementada aún")
    
    def _crear_estructura(self, base_path: Path, estructura: List[str]):
        """Crea la estructura de carpetas."""
        print(f"\n📁 Creando estructura de carpetas...")
        
        for item in estructura:
            # Limpiar el item de marcadores visuales
            rel_path = item.replace('📁 ', '').replace('📄 ', '').rstrip('/')
            full_path = base_path / rel_path
            
            # Si termina en '/' en la lista original o tiene marcador de carpeta, es directorio
            if item.endswith('/') or '📁 ' in item:
                full_path.mkdir(parents=True, exist_ok=True)
                print(f"  📁 Creada: {rel_path}/")
    
    def _crear_archivos(self, base_path: Path, archivos: List[Dict]):
        """Crea los archivos con su contenido."""
        print(f"\n📝 Creando archivos...")
        
        for archivo in archivos:
            ruta = base_path / archivo['ruta']
            contenido = archivo['contenido']
            
            # Asegurar que el directorio padre existe
            ruta.parent.mkdir(parents=True, exist_ok=True)
            
            # Escribir el archivo
            with open(ruta, 'w', encoding='utf-8') as f:
                f.write(contenido)
            
            print(f"  📄 Creado: {archivo['ruta']}")
    
    def _ejecutar_instrucciones(self, instrucciones: Dict[str, str]):
        """Muestra las instrucciones de ejecución."""
        print(f"\n📋 Instrucciones:")
        
        if 'crear_entorno' in instrucciones:
            print(f"  \n🔧 Entorno virtual:")
            print(f"    {instrucciones['crear_entorno']}")
        
        if 'activar_entorno_windows' in instrucciones:
            print(f"  \n🪟 Windows:")
            print(f"    {instrucciones['activar_entorno_windows']}")
        
        if 'activar_entorno_mac_linux' in instrucciones:
            print(f"  \n🍏 Mac/Linux:")
            print(f"    {instrucciones['activar_entorno_mac_linux']}")
        
        if 'instalar_dependencias' in instrucciones:
            print(f"  \n📦 Instalar dependencias:")
            print(f"    {instrucciones['instalar_dependencias']}")
        
        # Mostrar otros comandos
        otros_comandos = [k for k in instrucciones.keys() 
                         if k not in ['crear_entorno', 'activar_entorno_windows', 
                                    'activar_entorno_mac_linux', 'instalar_dependencias']]
        
        if otros_comandos:
            print(f"  \n⚙️  Otros comandos:")
            for cmd in otros_comandos:
                print(f"    {cmd}: {instrucciones[cmd]}")
    
    def _ejecutar_crear_proyecto(self):
        """Ejecuta acción crear_proyecto."""
        proyecto = self.data.get('proyecto', {})
        nombre = proyecto.get('nombre', 'proyecto')
        
        # Crear directorio del proyecto
        self.project_root = self.current_dir / nombre
        self.project_root.mkdir(exist_ok=True)
        
        print(f"\n🎯 Creando proyecto: {nombre}")
        print(f"📂 Ruta: {self.project_root}")
        
        # Crear estructura
        if 'estructura' in proyecto:
            self._crear_estructura(self.project_root, proyecto['estructura'])
        
        # Crear archivos
        if 'archivos' in proyecto:
            self._crear_archivos(self.project_root, proyecto['archivos'])
        
        # Mostrar instrucciones
        if 'instrucciones' in proyecto:
            self._ejecutar_instrucciones(proyecto['instrucciones'])
        
        # Mostrar notas
        if 'notas' in proyecto:
            print(f"\n📌 Notas:")
            for nota in proyecto['notas']:
                print(f"  • {nota}")
        
        print(f"\n✅ Proyecto '{nombre}' creado exitosamente!")
    
    def _ejecutar_generar_codigo(self):
        """Ejecuta acción generar_codigo."""
        archivos = self.data.get('archivos', [])
        
        if not archivos:
            print("⚠️  No hay archivos para generar")
            return
        
        # Usar directorio actual o el especificado
        base_path = self.current_dir
        if 'ruta_base' in self.data:
            base_path = self.current_dir / self.data['ruta_base']
        
        self._crear_archivos(base_path, archivos)
        print(f"\n✅ Archivos generados en {base_path}")
    
    def _ejecutar_instalar_dependencias(self):
        """Ejecuta acción instalar_dependencias."""
        paquetes = self.data.get('paquetes', [])
        
        if not paquetes:
            print("⚠️  No hay paquetes para instalar")
            return
        
        print(f"\n📦 Instalando dependencias: {', '.join(paquetes)}")
        
        try:
            cmd = [sys.executable, '-m', 'pip', 'install'] + paquetes
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Dependencias instaladas correctamente")
            else:
                print(f"❌ Error instalando dependencias:")
                print(result.stderr)
        except Exception as e:
            print(f"❌ Error ejecutando pip: {e}")
    
    def _ejecutar_comandos(self):
        """Ejecuta acción ejecutar_comandos."""
        comandos = self.data.get('comandos', [])
        
        if not comandos:
            print("⚠️  No hay comandos para ejecutar")
            return
        
        for i, cmd in enumerate(comandos, 1):
            print(f"\n⚙️  Ejecutando comando {i}: {cmd}")
            
            try:
                # Preguntar antes de ejecutar
                respuesta = input("¿Ejecutar este comando? (s/n): ")
                if respuesta.lower() == 's':
                    result = subprocess.run(cmd, shell=True, text=True)
                    if result.returncode == 0:
                        print(f"✅ Comando {i} ejecutado")
                    else:
                        print(f"⚠️  Comando {i} terminó con código {result.returncode}")
                else:
                    print(f"⏭️  Comando {i} omitido")
            except Exception as e:
                print(f"❌ Error ejecutando comando: {e}")


def guardar_json_ejemplo():
    """Guarda un archivo JSON de ejemplo."""
    ejemplo = {
        "accion": "crear_proyecto",
        "proyecto": {
            "nombre": "ejemplo_flask",
            "estructura": [
                "ejemplo_flask/",
                "ejemplo_flask/app.py",
                "ejemplo_flask/templates/"
            ],
            "archivos": [
                {
                    "ruta": "ejemplo_flask/app.py",
                    "contenido": "print('Hola mundo')"
                }
            ],
            "instrucciones": {
                "ejecutar": "python app.py"
            }
        }
    }
    
    with open('ejemplo_agente.json', 'w', encoding='utf-8') as f:
        json.dump(ejemplo, f, indent=2, ensure_ascii=False)
    
    print("✅ Archivo 'ejemplo_agente.json' creado")


def main():
    """Función principal."""
    parser = argparse.ArgumentParser(description='Ejecuta las acciones del Agente de Coding')
    parser.add_argument('input', nargs='?', help='JSON string o ruta a archivo JSON')
    parser.add_argument('--ejemplo', action='store_true', help='Genera un archivo JSON de ejemplo')
    parser.add_argument('--stdin', action='store_true', help='Leer JSON desde stdin')
    
    args = parser.parse_args()
    
    if args.ejemplo:
        guardar_json_ejemplo()
        return
    
    if args.stdin:
        # Leer desde stdin
        json_input = sys.stdin.read()
    elif args.input:
        json_input = args.input
    else:
        parser.print_help()
        return
    
    try:
        executor = AgentExecutor(json_input)
        executor.execute()
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()