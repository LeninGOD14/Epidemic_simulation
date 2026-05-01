from app import App
import tkinter as tk

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)

    # Obtener el tamaño de la pantalla
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    # Establecer el tamaño de la ventana (1100x600)
    window_width = 1100
    window_height = 720

    # Calcular la posición para centrar la ventana
    position_top = int((screen_height / 2) - (window_height / 2))
    position_right = int((screen_width / 2) - (window_width / 2))

    # Aplicar la geometría con la posición calculada
    root.geometry(f'{window_width}x{window_height}+{position_right}+{position_top}')

    root.mainloop()
