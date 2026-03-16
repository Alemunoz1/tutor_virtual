# main.py
import os
import tkinter as tk
from tkinter import scrolledtext
from tkinter import messagebox
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
import re

# --- Cargar API Key ---
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key else None

# --- Variables globales ---
contador = 0
modo_oscuro = False
historial_file = "historial.txt"

# --- Colores ---
claro = {"bg": "white", "fg": "black", "entrada_bg": "white", "entrada_fg": "black"}
oscuro = {"bg": "#2E2E2E", "fg": "white", "entrada_bg": "#3C3F41", "entrada_fg": "white"}

# --- Función de simulación ---
def respuesta_simulada(pregunta):
    pregunta_lower = pregunta.lower()
    # Matemáticas
    match = re.findall(r'(\d+)\s*([\+\-\*/])\s*(\d+)', pregunta_lower)
    if match:
        a, op, b = match[0]
        a, b = int(a), int(b)
        if op == '+': return f"La suma es: {a + b}"
        if op == '-': return f"La resta es: {a - b}"
        if op == '*': return f"El producto es: {a * b}"
        if op == '/': return f"La división es: {a / b:.2f}"
    # Geografía
    if "hong kong" in pregunta_lower:
        return "Hong Kong es una Región Administrativa Especial de China, ubicada en la costa sur del país."
    if "capital de francia" in pregunta_lower:
        return "La capital de Francia es París."
    if "mexico" in pregunta_lower:
        return "México es un país de América del Norte, su capital es Ciudad de México."
    # Ciencias
    if "agua" in pregunta_lower and "h2o" in pregunta_lower:
        return "El agua está compuesta por dos átomos de hidrógeno y uno de oxígeno: H2O."
    if "gravedad" in pregunta_lower:
        return "La gravedad es la fuerza que atrae los cuerpos hacia el centro de la Tierra."
    # Área de triángulo
    if "triángulo" in pregunta_lower or "área" in pregunta_lower:
        return "Para calcular el área de un triángulo: (base * altura) / 2"
    return "Lo siento, no tengo suficiente información para responder eso ahora."

# --- Función principal ---
def enviar_pregunta(event=None):
    global contador
    pregunta = entrada.get()
    if not pregunta.strip(): return

    contador += 1
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    chat_area.config(state='normal')
    chat_area.insert(tk.END, f"{contador}. Tú [{timestamp}]: {pregunta}\n")
    chat_area.config(state='disabled')
    entrada.delete(0, tk.END)

    respuesta_texto = ""
    if client:
        try:
            respuesta = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Eres un tutor inteligente que explica conceptos claramente."},
                    {"role": "user", "content": pregunta}
                ],
                max_tokens=300
            )
            respuesta_texto = respuesta.choices[0].message.content.strip()
        except Exception:
            respuesta_texto = respuesta_simulada(pregunta)
    else:
        respuesta_texto = respuesta_simulada(pregunta)

    chat_area.config(state='normal')
    chat_area.insert(tk.END, f"{contador}. Tutor [{timestamp}]: {respuesta_texto}\n\n")
    chat_area.config(state='disabled')
    chat_area.see(tk.END)

    # Guardar en historial.txt
    with open(historial_file, "a", encoding="utf-8") as f:
        f.write(f"{contador}. Tú [{timestamp}]: {pregunta}\n")
        f.write(f"{contador}. Tutor [{timestamp}]: {respuesta_texto}\n\n")

# --- Funciones de operaciones rápidas ---
def operacion_rapida(op):
    a = entrada.get()
    if not a.isdigit():
        messagebox.showinfo("Error", "Ingresa un número en el cuadro de entrada.")
        return
    b = 10  # ejemplo de operación rápida con 10
    resultado = 0
    if op == '+': resultado = int(a) + b
    if op == '-': resultado = int(a) - b
    if op == '*': resultado = int(a) * b
    if op == '/': resultado = int(a) / b
    entrada.delete(0, tk.END)
    entrada.insert(0, str(resultado))

# --- Función modo oscuro ---
def toggle_dark():
    global modo_oscuro
    modo_oscuro = not modo_oscuro
    colores = oscuro if modo_oscuro else claro
    ventana.config(bg=colores["bg"])
    chat_area.config(bg=colores["bg"], fg=colores["fg"])
    entrada.config(bg=colores["entrada_bg"], fg=colores["entrada_fg"])
    boton_enviar.config(bg=colores["bg"], fg=colores["fg"])
    boton_dark.config(bg=colores["bg"], fg=colores["fg"])
    for b in botones_ops:
        b.config(bg=colores["bg"], fg=colores["fg"])

# --- Configuración ventana ---
ventana = tk.Tk()
ventana.title("Tutor Virtual Inteligente")
ventana.geometry("700x600")
ventana.config(bg=claro["bg"])

chat_area = scrolledtext.ScrolledText(ventana, wrap=tk.WORD, state='disabled', font=("Arial", 11),
                                      bg=claro["bg"], fg=claro["fg"])
chat_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

entrada = tk.Entry(ventana, width=80, font=("Arial", 12),
                   bg=claro["entrada_bg"], fg=claro["entrada_fg"])
entrada.pack(side=tk.LEFT, padx=(10,0), pady=(0,10), fill=tk.X, expand=True)
entrada.focus()

boton_enviar = tk.Button(ventana, text="Enviar", command=enviar_pregunta, font=("Arial", 11),
                         bg=claro["bg"], fg=claro["fg"])
boton_enviar.pack(side=tk.RIGHT, padx=(0,10), pady=(0,10))

# Botón modo oscuro
boton_dark = tk.Button(ventana, text="🌙 Dark/Light", command=toggle_dark, font=("Arial", 11),
                       bg=claro["bg"], fg=claro["fg"])
boton_dark.pack(side=tk.BOTTOM, pady=(0,10))

# Botones operaciones rápidas
botones_ops = []
frame_ops = tk.Frame(ventana, bg=claro["bg"])
frame_ops.pack(side=tk.BOTTOM, pady=(0,10))
for op in ['+', '-', '*', '/']:
    b = tk.Button(frame_ops, text=op, width=4, command=lambda o=op: operacion_rapida(o),
                  bg=claro["bg"], fg=claro["fg"])
    b.pack(side=tk.LEFT, padx=2)
    botones_ops.append(b)

entrada.bind("<Return>", enviar_pregunta)

chat_area.config(state='normal')
chat_area.insert(tk.END, "Tutor: Hola, ¿con qué te puedo ayudar el día de hoy?\n\n")
chat_area.config(state='disabled')
ventana.mainloop()