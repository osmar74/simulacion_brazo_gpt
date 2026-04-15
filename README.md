# Simulación de Brazo Robótico con FastAPI y Python

## 1. Descripción general
Este proyecto consiste en una aplicación web full stack para simular el control de un brazo robótico.  
El sistema permite mover distintas articulaciones mediante sliders y visualizar el resultado en una escena gráfica sobre una malla plana o cuadrícula, mostrando también los ejes X, Y y Z.

La lógica matemática del movimiento y la proyección de la escena se calcula completamente en Python.  
El frontend solo se encarga de enviar los datos al backend y dibujar la escena en un canvas.

---

## 2. Tecnologías utilizadas
- Python
- FastAPI
- Uvicorn
- Jinja2
- HTML
- CSS
- JavaScript
- Canvas 2D
- Pytest
- Git
- GitHub

---

## 3. Características principales
- Backend con FastAPI
- Patrón MVC
- Programación orientada a objetos
- Sin base de datos
- Cálculos matemáticos en Python
- Visualización en canvas
- Sliders para articulaciones y escena
- Rotación global del brazo y la grilla
- Control de escala de la escena
- Panel técnico de diagnóstico
- Pruebas automáticas básicas

---

## 4. Arquitectura del proyecto

```text
simulacion_brazo_gpt/
│
├── run.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── page_controller.py
│   │   └── simulation_controller.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── vector3.py
│   │   ├── joint.py
│   │   ├── segment.py
│   │   └── robotic_arm.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── kinematics_service.py
│   │   ├── projection_service.py
│   │   └── simulation_service.py
│   │
│   ├── templates/
│   │   └── index.html
│   │
│   └── static/
│       ├── css/
│       │   └── styles.css
│       └── js/
│           ├── api.js
│           ├── ui.js
│           └── canvas_renderer.js
│
└── tests/
    ├── __init__.py
    ├── test_kinematics.py
    └── test_simulation_api.py

    5. Patrón de diseño aplicado

El proyecto se organiza con una estructura MVC adaptada a FastAPI:

Model

Representa la estructura del brazo robótico:

Vector3
Joint
Segment
RoboticArm
View

Representa la interfaz del usuario:

HTML
CSS
JavaScript
Canvas
Controller

Controla la comunicación entre frontend y backend:

page_controller.py
simulation_controller.py
Services

Contienen la lógica matemática y de simulación:

cálculo de posiciones
proyección
generación de escena

6. Requisitos previos

Antes de ejecutar el proyecto necesitas tener instalado:

Python 3.11 o superior
Git
Visual Studio Code
Windows 11
Command Prompt

7. Instalación del proyecto
7.1 Ir a la carpeta del proyecto
cd /d D:\Develop\simulacion_brazo_gpt
7.2 Crear entorno virtual
py -m venv venv
7.3 Activar entorno virtual
venv\Scripts\activate
7.4 Instalar dependencias
pip install -r requirements.txt
8. Ejecución del proyecto
8.1 Ejecutar el servidor
py run.py
8.2 Abrir en el navegador
http://127.0.0.1:8000/
9. Ejecutar las pruebas
9.1 Activar entorno virtual
venv\Scripts\activate
9.2 Ejecutar pruebas
pytest -v
10. Funcionalidad del simulador

El simulador permite:

mover la base
mover hombro
mover codo
mover muñeca
girar toda la escena
inclinar toda la escena
cambiar la escala de visualización

Además:

dibuja malla o cuadrícula
dibuja ejes X, Y, Z
dibuja base y pedestal
dibuja articulaciones y herramienta final
muestra diagnóstico técnico en tiempo real
11. Lógica matemática

Toda la matemática se calcula en Python:

posiciones 3D
cinemática simplificada
transformación global de escena
proyección isométrica
generación de líneas y puntos del canvas

JavaScript no realiza cálculos geométricos.
Solo envía datos y dibuja la escena recibida.