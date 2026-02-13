import customtkinter as ctk
from pypresence import Presence
import threading, time, sys, os
import pystray
from PIL import Image
import json

# ---------- CONFIG ----------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

rpc = None
running = False
tray_icon = None

BLACK = "#000000"
DARKER = "#050505"
BLUE = "#3b82f6"  # NextUI accent

# ---------- RESOURCE PATH ----------
def resource_path(filename):
    """Get absolute path to resource (works in Python and PyInstaller EXE)."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)

# ---------- PERSISTENT DATA PATH ----------
if getattr(sys, 'frozen', False):
    # Running as EXE
    DATA_DIR = os.path.dirname(sys.executable)
else:
    # Running as script
    DATA_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FILE = os.path.join(DATA_DIR, "presence_data.json")

# ---------- SAVE/LOAD DATA ----------
def save_inputs():
    data = {
        "client_id": client_id_entry.get(),
        "details": details_entry.get(),
        "state": state_entry.get(),
        "hover": hover_entry.get()
    }
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(data, f)
    except Exception as e:
        print("Error saving inputs:", e)

def load_inputs():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                client_id_entry.insert(0, data.get("client_id", ""))
                details_entry.insert(0, data.get("details", ""))
                state_entry.insert(0, data.get("state", ""))
                hover_entry.insert(0, data.get("hover", ""))
        except Exception as e:
            print("Error loading inputs:", e)

# ---------- THREAD-SAFE GUI UPDATE ----------
def set_status(text, color="gray"):
    app.after(0, lambda: status_label.configure(text=text, text_color=color))

# ---------- PRESENCE ----------
def start_presence():
    global rpc, running
    save_inputs()
    client_id = client_id_entry.get()
    details = details_entry.get()
    state = state_entry.get()
    hover = hover_entry.get()

    if not client_id:
        set_status("Client ID required", "red")
        return

    try:
        rpc = Presence(client_id)
        rpc.connect()
        running = True

        def loop():
            while running:
                try:
                    rpc.update(
                        details=details,
                        state=state,
                        large_image="large",
                        large_text=hover
                    )
                except Exception as e:
                    set_status(str(e), "red")
                time.sleep(15)

        threading.Thread(target=loop, daemon=True).start()
        set_status("Presence running", "lime")
    except Exception as e:
        set_status(str(e), "red")

def stop_presence():
    global running, rpc
    running = False
    if rpc:
        rpc.clear()
        rpc.close()
    set_status("Presence stopped", "red")

# ---------- TRAY ----------
def create_tray_icon():
    global tray_icon
    icon_path = os.path.join(DATA_DIR, "icon.ico")
    if not os.path.exists(icon_path):
        print("Tray icon not found:", icon_path)
        return

    image = Image.open(icon_path)
    tray_icon = pystray.Icon(
        "presence",
        image,
        "Discord Presence",
        menu=pystray.Menu(
            pystray.MenuItem("Open", show_window),
            pystray.MenuItem("Quit", quit_app)
        )
    )
    tray_icon.run()
    tray_icon = None  # allow re-creating tray icon

def show_window(icon=None, item=None):
    global tray_icon
    app.after(0, app.deiconify)
    if tray_icon:
        tray_icon.stop()
        tray_icon = None

def quit_app(icon=None, item=None):
    global tray_icon
    save_inputs()
    stop_presence()
    if tray_icon:
        tray_icon.stop()
        tray_icon = None
    app.destroy()
    sys.exit()

def minimize_to_tray():
    global tray_icon
    if tray_icon is None:
        app.withdraw()
        threading.Thread(target=create_tray_icon, daemon=True).start()

# ---------- APP ----------
app = ctk.CTk()
app.geometry("420x460")
app.title("Discord Presence")
app.resizable(False, False)
app.attributes("-alpha", 0.95)

# ---------- WINDOW ICON ----------
window_icon_path = os.path.join(DATA_DIR, "icon.ico")
if os.path.exists(window_icon_path):
    app.iconbitmap(window_icon_path)

# ---------- MAIN FRAME ----------
main = ctk.CTkFrame(app, corner_radius=0, fg_color=BLACK)
main.pack(fill="both", expand=True, padx=15, pady=15)

# ---------- CONTROLS ----------
title = ctk.CTkLabel(main, text="Discord Rich Presence", font=("Segoe UI", 20, "bold"), text_color="white")
title.pack(pady=(15, 15))

client_id_entry = ctk.CTkEntry(main, placeholder_text="Discord Client ID", fg_color=DARKER, corner_radius=0)
client_id_entry.pack(fill="x", padx=20, pady=6)

details_entry = ctk.CTkEntry(main, placeholder_text="Top text (Details)", fg_color=DARKER, corner_radius=0)
details_entry.pack(fill="x", padx=20, pady=6)

state_entry = ctk.CTkEntry(main, placeholder_text="Bottom text (State)", fg_color=DARKER, corner_radius=0)
state_entry.pack(fill="x", padx=20, pady=6)

hover_entry = ctk.CTkEntry(main, placeholder_text="Image hover text", fg_color=DARKER, corner_radius=0)
hover_entry.pack(fill="x", padx=20, pady=6)

start_btn = ctk.CTkButton(main, text="Start Presence", fg_color=BLUE, hover_color="#2563eb", corner_radius=0, command=start_presence)
start_btn.pack(fill="x", padx=20, pady=(15,5))

stop_btn = ctk.CTkButton(main, text="Stop Presence", fg_color="#7f1d1d", hover_color="#991b1b", corner_radius=0, command=stop_presence)
stop_btn.pack(fill="x", padx=20, pady=5)

tray_btn = ctk.CTkButton(main, text="Minimize to Tray", fg_color=BLUE, hover_color="#2563eb", corner_radius=0, command=minimize_to_tray)
tray_btn.pack(fill="x", padx=20, pady=5)

status_label = ctk.CTkLabel(main, text="Idle", text_color="gray")
status_label.pack(pady=8)

# ---------- FOOTER ----------
footer = ctk.CTkFrame(main, fg_color="transparent", corner_radius=0)
footer.pack(side="bottom", pady=10)

heart_label = ctk.CTkLabel(footer, text="🖤", font=("Segoe UI", 14))
heart_label.pack(side="left")

footer_text = ctk.CTkLabel(footer, text=" Made with love by feelsorrow", font=("Segoe UI", 12), text_color="gray")
footer_text.pack(side="left")

hearts = ["🖤", "🖤 ", " 🖤", "  🖤", " 🖤", "🖤 "]
i = 0
def animate_heart():
    global i
    heart_label.configure(text=hearts[i % len(hearts)])
    i += 1
    app.after(300, animate_heart)

animate_heart()

# ---------- LOAD INPUTS ----------
load_inputs()

# ---------- HANDLE WINDOW CLOSE ----------
app.protocol("WM_DELETE_WINDOW", minimize_to_tray)
app.mainloop()