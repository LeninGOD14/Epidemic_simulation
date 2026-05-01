import tkinter as tk
from tkinter import ttk
from tkinter import filedialog, messagebox
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from scipy.interpolate import CubicSpline
from matplotlib.animation import FuncAnimation

# Declarar variables globales
S, I, R = [], [], []  # Las usamos globalmente para acceder en cualquier parte

# Función para calcular el modelo SIR con el método de Euler
def euler_method(beta, gamma, S0, I0, R0, T, dt):
    global S, I, R
    S, I, R = [S0], [I0], [R0]
    for t in range(T):
        dS = -beta * S[-1] * I[-1]
        dI = beta * S[-1] * I[-1] - gamma * I[-1]
        dR = gamma * I[-1]

        S_new = S[-1] + dS * dt
        I_new = I[-1] + dI * dt
        R_new = R[-1] + dR * dt

        S.append(S_new)
        I.append(I_new)
        R.append(R_new)
    return S, I, R

# Función para calcular el modelo SIR con el método de Taylor
def taylor_method(beta, gamma, S0, I0, R0, T, dt):
    global S, I, R
    S, I, R = [S0], [I0], [R0]
    for t in range(T):
        dS = -beta * S[-1] * I[-1]
        dI = beta * S[-1] * I[-1] - gamma * I[-1]
        dR = gamma * I[-1]

        d2S = -beta * (dI * S[-1] + I[-1] * dS)
        d2I = beta * (dS * I[-1] + S[-1] * dI) - gamma * dI
        d2R = gamma * dI

        S_new = S[-1] + dS * dt + 0.5 * d2S * dt**2
        I_new = I[-1] + dI * dt + 0.5 * d2I * dt**2
        R_new = R[-1] + dR * dt + 0.5 * d2R * dt**2

        S.append(S_new)
        I.append(I_new)
        R.append(R_new)
    return S, I, R

# Función para calcular el modelo SIR con el método de Splines
def splines_method(beta, gamma, S0, I0, R0, T, dt):
    global S, I, R
    time_points = np.arange(0, T+1, dt)
    
    S, I, R = [S0], [I0], [R0]
    for t in range(T):
        dS = -beta * S[-1] * I[-1]
        dI = beta * S[-1] * I[-1] - gamma * I[-1]
        dR = gamma * I[-1]

        S_new = S[-1] + dS * dt
        I_new = I[-1] + dI * dt
        R_new = R[-1] + dR * dt

        S.append(S_new)
        I.append(I_new)
        R.append(R_new)

    cs_S = CubicSpline(time_points, S)
    cs_I = CubicSpline(time_points, I)
    cs_R = CubicSpline(time_points, R)
    
    S_interp = cs_S(time_points)
    I_interp = cs_I(time_points)
    R_interp = cs_R(time_points)

    return S_interp, I_interp, R_interp

# Función para mostrar el popup con el significado de los parámetros
def show_parameter_info():
    # Crear una ventana emergente (Toplevel)
    info_window = tk.Toplevel(root)
    info_window.title("Significado de los Parámetros")
    info_window.geometry("400x300")
    
    # Agregar la información de los parámetros
    info_text = """
    Tasa de Transmisión (β): 
    Rango: 0 - 1. Representa la tasa de propagación del virus.

    Tasa de Recuperación (γ):
    Rango: 0 - 1. Representa la tasa de recuperación de infectados.

    Población Susceptible Inicial (S0):
    Rango: 0 - 1. Proporción de la población inicial susceptible.

    Población Infectada Inicial (I0):
    Rango: 0 - 1. Proporción de la población inicial infectada.

    Población Recuperada Inicial (R0):
    Rango: 0 - 1. Proporción de la población inicialmente recuperada.

    Número de Días (T):
    Número de días para simular la propagación de la epidemia.
    """
    
    label_info = tk.Label(info_window, text=info_text, justify="left", font=("Arial", 10), padx=10, pady=10)
    label_info.pack()

# Función para guardar el gráfico
def save_graph():
    global fig  # Asegurarnos de que fig esté accesible
    # Abrir un cuadro de diálogo para guardar el archivo
    file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg")])
    if file_path:
        fig.savefig(file_path)  # Guardar la figura en el archivo especificado
        messagebox.showinfo("Éxito", f"Gráfico guardado en: {file_path}")

# Función para generar el reporte PDF
def generate_pdf():
    global fig
    # Abrir un cuadro de diálogo para guardar el archivo PDF
    file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
    if file_path:
        c = canvas.Canvas(file_path, pagesize=letter)
        width, height = letter  # Tamaño de la página

        # Título
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 50, "Reporte de Simulación de Epidemia")

        # Datos del reporte
        c.setFont("Helvetica", 12)
        c.drawString(100, height - 100, f"Tasa de Transmisión (β): {entry_beta.get()}")
        c.drawString(100, height - 120, f"Tasa de Recuperación (γ): {entry_gamma.get()}")
        c.drawString(100, height - 140, f"Población Susceptible Inicial (S0): {entry_s0.get()}")
        c.drawString(100, height - 160, f"Población Infectada Inicial (I0): {entry_i0.get()}")
        c.drawString(100, height - 180, f"Población Recuperada Inicial (R0): {entry_r0.get()}")
        c.drawString(100, height - 200, f"Número de Días (T): {entry_days.get()}")
        c.drawString(100, height - 220, f"Método de Simulación: {method_var.get()}")

        # Resultados
        c.drawString(100, height - 260, f"Máximo de infectados: {max(I):.3f} en el día {np.argmax(I)}")

        # Guardar el gráfico como imagen temporal
        temp_image_path = "temp_plot.png"
        fig.savefig(temp_image_path, format="png")
        c.drawImage(temp_image_path, 100, height - 400, width=400, height=300)

        # Guardar el PDF
        c.save()
        messagebox.showinfo("Éxito", f"Reporte PDF generado en: {file_path}")

# Función que se ejecuta cuando se presiona el botón de ejecutar
def run_simulation():
    global fig  # Hacemos que fig sea accesible globalmente
    try:
        # Obtener los parámetros de los campos de texto
        beta = float(entry_beta.get())
        gamma = float(entry_gamma.get())
        S0 = float(entry_s0.get())
        I0 = float(entry_i0.get())
        R0 = float(entry_r0.get())
        T = int(entry_days.get())
        dt = 1  # paso de tiempo en días

        method = method_var.get()  # Obtener el método seleccionado

        if method == "Euler":
            S, I, R = euler_method(beta, gamma, S0, I0, R0, T, dt)
        elif method == "Taylor":
            S, I, R = taylor_method(beta, gamma, S0, I0, R0, T, dt)
        elif method == "Splines":
            S, I, R = splines_method(beta, gamma, S0, I0, R0, T, dt)

        # Limpiar la figura anterior si existe
        for widget in frame_graph.winfo_children():
            widget.destroy()

        # Crear una nueva figura
        fig, ax = plt.subplots()
        ax.set_xlim(0, T)
        ax.set_ylim(0, 1)
        ax.set_xlabel('Tiempo (días)')
        ax.set_ylabel('Proporción de la población')
        ax.set_title('Evolución de la Epidemia')

        # Crear la animación
        def animate(i):
            ax.clear()  # Limpiar el gráfico
            ax.plot(S[:i], label='Susceptibles', color='blue')
            ax.plot(I[:i], label='Infectados', color='orange')
            ax.plot(R[:i], label='Recuperados', color='green')
            ax.set_xlabel('Tiempo (días)')
            ax.set_ylabel('Proporción de la población')
            ax.legend()

        ani = FuncAnimation(fig, animate, frames=len(S), interval=50)

        # Mostrar la figura en la interfaz gráfica
        canvas = FigureCanvasTkAgg(fig, master=frame_graph)
        canvas.draw()
        canvas.get_tk_widget().pack()

        # Mostrar resultados clave
        peak_infected = max(I)
        peak_day = np.argmax(I)  # Usamos np.argmax para obtener el índice del máximo de infectados
        avg_infected = np.mean(I)  # Promedio de infectados a lo largo de la simulación
        recovery_rate = (R[-1] / (S[-1] + I[-1] + R[-1])) * 100  # Porcentaje de la población recuperada

        # Mostrar los resultados clave en el cuadro de resultados
        results_text.set(f"Máximo de infectados: {peak_infected:.3f} en el día {peak_day}\n"
                         f"Promedio de infectados: {avg_infected:.3f}\n"
                         f"Porcentaje de recuperados: {recovery_rate:.2f}%")

    except ValueError as e:
        # En caso de error en la entrada de datos
        error_label.config(text=f"Error: {e}")

# Crear la ventana principal
root = tk.Tk()
root.title("Simulación de Epidemias - Método de Euler")

# Estilo para los widgets
style = ttk.Style()
style.configure("TButton", padding=6, relief="flat", background="#f4a261", font=("Arial", 12, "bold"))
style.configure("TLabel", font=("Arial", 12))

# Crear un frame para los controles (entradas de datos)
frame_controls = ttk.Frame(root, padding="10")
frame_controls.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)

# Título principal de la ventana
title_label = ttk.Label(frame_controls, text="Simulación de Epidemias\nMétodo de Euler", font=("Arial", 16, "bold"))
title_label.grid(row=0, column=0, columnspan=2, pady=20)

# Etiquetas y campos de entrada para los parámetros
ttk.Label(frame_controls, text="Tasa de Transmisión (β):").grid(row=1, column=0, sticky="w", pady=5)
entry_beta = ttk.Entry(frame_controls)
entry_beta.grid(row=1, column=1, pady=5)
entry_beta.insert(0, "0.3")

ttk.Label(frame_controls, text="Tasa de Recuperación (γ):").grid(row=2, column=0, sticky="w", pady=5)
entry_gamma = ttk.Entry(frame_controls)
entry_gamma.grid(row=2, column=1, pady=5)
entry_gamma.insert(0, "0.1")

ttk.Label(frame_controls, text="Población Susceptible Inicial (S0):").grid(row=3, column=0, sticky="w", pady=5)
entry_s0 = ttk.Entry(frame_controls)
entry_s0.grid(row=3, column=1, pady=5)
entry_s0.insert(0, "0.99")

ttk.Label(frame_controls, text="Población Infectada Inicial (I0):").grid(row=4, column=0, sticky="w", pady=5)
entry_i0 = ttk.Entry(frame_controls)
entry_i0.grid(row=4, column=1, pady=5)
entry_i0.insert(0, "0.01")

ttk.Label(frame_controls, text="Población Recuperada Inicial (R0):").grid(row=5, column=0, sticky="w", pady=5)
entry_r0 = ttk.Entry(frame_controls)
entry_r0.grid(row=5, column=1, pady=5)
entry_r0.insert(0, "0.0")

ttk.Label(frame_controls, text="Número de Días (T):").grid(row=6, column=0, sticky="w", pady=5)
entry_days = ttk.Entry(frame_controls)
entry_days.grid(row=6, column=1, pady=5)
entry_days.insert(0, "160")

# Dropdown para seleccionar el método numérico
method_var = tk.StringVar(value="Euler")
method_menu = ttk.Combobox(frame_controls, textvariable=method_var, values=["Euler", "Taylor", "Splines"], state="readonly")
method_menu.grid(row=7, column=1, pady=5, sticky="w")

# Etiqueta para el método
ttk.Label(frame_controls, text="Método:").grid(row=7, column=0, sticky="w", pady=5)

# Botón para ejecutar la simulación
button_run = ttk.Button(frame_controls, text="Ejecutar Simulación", command=run_simulation)
button_run.grid(row=8, column=0, columnspan=2, pady=10)

# Etiqueta de error en caso de datos inválidos
error_label = ttk.Label(frame_controls, text="", foreground="red")
error_label.grid(row=9, column=0, columnspan=2)

# Cuadro de resultados clave
results_text = tk.StringVar()
results_label = ttk.Label(frame_controls, textvariable=results_text, font=("Arial", 14, "bold"))
results_label.grid(row=10, column=0, columnspan=2, pady=10)

# Botón para mostrar el significado de los parámetros
button_info = ttk.Button(frame_controls, text="Significado de los Parámetros", command=show_parameter_info)
button_info.grid(row=11, column=0, columnspan=2, pady=10)

# Botón para guardar el gráfico
button_save = ttk.Button(frame_controls, text="Guardar Gráfico", command=save_graph)
button_save.grid(row=12, column=0, columnspan=2, pady=10)

# Botón para generar el reporte PDF
button_pdf = ttk.Button(frame_controls, text="Generar Reporte PDF", command=generate_pdf)
button_pdf.grid(row=13, column=0, columnspan=2, pady=10)

# Crear un frame para los gráficos
frame_graph = ttk.Frame(root, padding="10")
frame_graph.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

# Configurar el tamaño de la ventana
root.geometry("1100x720")  # Tamaño de la ventana ajustado para que todo sea visible
root.mainloop()
