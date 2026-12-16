import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
import os
import sys
import tempfile
from PIL import Image, ImageTk
import io

class ADBController:
    def __init__(self, root):
        self.root = root
        self.root.title("ADB Phone Controller Pro")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        self.adb_path = self.get_adb_path()
        self.device_connected = False
        self.device_serial = None
        self.streaming = False
        self.stream_thread = None
        
        self.screen_width = 1080
        self.screen_height = 2400
        self.display_width = 500
        self.display_height = 900
        
        self.drag_start = None
        self.last_image = None
        
        self.setup_ui()
        self.start_adb_server()
        self.check_device_connection()
    
    def get_adb_path(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        possible_paths = [
            os.path.join(script_dir, "adb_files", "adb.exe"),
            os.path.join(script_dir, "adb.exe"),
            "adb",
            "adb.exe"
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run([path, "version"], capture_output=True, timeout=2)
                if result.returncode == 0:
                    return path
            except:
                continue
        
        messagebox.showerror(
            "ADB Not Found",
            f"adb.exe not found!\n\nPlease place adb.exe and related files in:\n{os.path.join(script_dir, 'adb_files')}"
        )
        return "adb"
    
    def start_adb_server(self):
        try:
            subprocess.Popen([self.adb_path, "start-server"], 
                           creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
                           stdout=subprocess.DEVNULL, 
                           stderr=subprocess.DEVNULL)
            time.sleep(0.5)
        except:
            pass
    
    def execute_adb(self, command, timeout=5):
        try:
            full_command = [self.adb_path] + command
            if self.device_serial and command[0] not in ["devices", "version", "start-server"]:
                full_command.insert(1, "-s")
                full_command.insert(2, self.device_serial)
            
            result = subprocess.run(full_command, capture_output=True, timeout=timeout,
                                  creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            return result.stdout, result.stderr, result.returncode
        except subprocess.TimeoutExpired:
            return b"", b"", -1
        except Exception as e:
            return b"", str(e).encode(), -1
    
    def execute_adb_text(self, command, timeout=5):
        try:
            full_command = [self.adb_path] + command
            if self.device_serial and command[0] not in ["devices", "version", "start-server"]:
                full_command.insert(1, "-s")
                full_command.insert(2, self.device_serial)
            
            result = subprocess.run(full_command, capture_output=True, text=True, timeout=timeout,
                                  creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
                                  encoding='utf-8', errors='ignore')
            return result.stdout.strip(), result.stderr.strip(), result.returncode
        except subprocess.TimeoutExpired:
            return "", "Timeout", -1
        except Exception as e:
            return "", str(e), -1
    
    def setup_ui(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(5, weight=1)
        
        right_frame = ttk.Frame(main_frame, padding=(10, 0, 0, 0))
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)
        
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # ===== LEFT FRAME =====
        header_frame = ttk.Frame(left_frame)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        title_label = ttk.Label(header_frame, text="📱 Phone Controller", font=("Segoe UI", 18, "bold"))
        title_label.grid(row=0, column=0, sticky=tk.W)
        
        status_frame = ttk.LabelFrame(left_frame, text="Status", padding="8")
        status_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        status_frame.columnconfigure(0, weight=1)
        
        self.status_indicator = tk.Canvas(status_frame, width=16, height=16, highlightthickness=0)
        self.status_indicator.grid(row=0, column=0, padx=(0, 8))
        self.status_circle = self.status_indicator.create_oval(2, 2, 14, 14, fill="red")
        
        self.status_label = ttk.Label(status_frame, text="Disconnected", font=("Segoe UI", 10))
        self.status_label.grid(row=0, column=1, sticky=tk.W)
        
        self.device_info_label = ttk.Label(status_frame, text="", font=("Segoe UI", 9), foreground="gray")
        self.device_info_label.grid(row=1, column=0, columnspan=2, sticky=tk.W, padx=(24, 0))
        
        refresh_btn = ttk.Button(status_frame, text="🔄", command=self.check_device_connection, width=4)
        refresh_btn.grid(row=0, column=2, padx=(10, 0))
        
        control_frame = ttk.LabelFrame(left_frame, text="Controls", padding="8")
        control_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        for i in range(4):
            control_frame.columnconfigure(i, weight=1)
        
        buttons = [
            ("🏠", self.go_home),
            ("◀", self.go_back),
            ("📋", self.show_recent),
            ("🔒", self.lock_screen),
            ("🔓", self.unlock_screen),
            ("📸", self.take_screenshot),
            ("⬆", self.volume_up),
            ("⬇", self.volume_down)
        ]
        
        for idx, (text, command) in enumerate(buttons):
            row = idx // 4
            col = idx % 4
            btn = ttk.Button(control_frame, text=text, command=command, width=8)
            btn.grid(row=row, column=col, padx=2, pady=2)
        
        app_frame = ttk.LabelFrame(left_frame, text="Apps", padding="8")
        app_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        for i in range(4):
            app_frame.columnconfigure(i, weight=1)
        
        apps = [
            ("📸 Insta", "com.instagram.android"),
            ("▶ YouTube", "com.google.android.youtube"),
            ("💬 WA", "com.whatsapp"),
            ("🌐 Chrome", "com.android.chrome")
        ]
        
        for idx, (text, package) in enumerate(apps):
            btn = ttk.Button(app_frame, text=text, command=lambda p=package: self.launch_app(p), width=10)
            btn.grid(row=0, column=idx, padx=2, pady=2)
        
        custom_frame = ttk.LabelFrame(left_frame, text="Custom", padding="8")
        custom_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(custom_frame, text="Pkg:").grid(row=0, column=0, padx=(0, 5))
        self.custom_package_entry = ttk.Entry(custom_frame, width=20)
        self.custom_package_entry.grid(row=0, column=1, padx=5, sticky=(tk.W, tk.E))
        self.custom_package_entry.insert(0, "com.example.app")
        
        launch_btn = ttk.Button(custom_frame, text="Launch", command=self.launch_custom_app)
        launch_btn.grid(row=0, column=2, padx=5)
        
        ttk.Label(custom_frame, text="Text:").grid(row=1, column=0, padx=(0, 5), pady=(5, 0))
        self.text_entry = ttk.Entry(custom_frame, width=20)
        self.text_entry.grid(row=1, column=1, padx=5, pady=(5, 0), sticky=(tk.W, tk.E))
        
        type_btn = ttk.Button(custom_frame, text="Type", command=self.type_text)
        type_btn.grid(row=1, column=2, padx=5, pady=(5, 0))
        
        custom_frame.columnconfigure(1, weight=1)
        
        log_frame = ttk.LabelFrame(left_frame, text="Log", padding="8")
        log_frame.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=6, font=("Consolas", 8), bg="#1e1e1e", fg="#d4d4d4")
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # ===== RIGHT FRAME =====
        phone_frame = ttk.LabelFrame(right_frame, text="Phone Screen", padding="8")
        phone_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        phone_frame.columnconfigure(0, weight=1)
        phone_frame.rowconfigure(0, weight=1)
        
        self.phone_canvas = tk.Canvas(phone_frame, bg="black", highlightthickness=1, highlightbackground="gray")
        self.phone_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.phone_canvas.bind("<Button-1>", self.canvas_click)
        self.phone_canvas.bind("<B1-Motion>", self.canvas_drag)
        self.phone_canvas.bind("<ButtonRelease-1>", self.canvas_release)
        self.phone_canvas.bind("<MouseWheel>", self.canvas_scroll)
        
        control_btn_frame = ttk.Frame(right_frame)
        control_btn_frame.grid(row=1, column=0, pady=(10, 0))
        
        self.stream_btn = ttk.Button(control_btn_frame, text="▶ Start Stream", command=self.toggle_stream)
        self.stream_btn.grid(row=0, column=0, padx=5)
        
        self.fps_label = ttk.Label(control_btn_frame, text="FPS: 0", font=("Segoe UI", 9))
        self.fps_label.grid(row=0, column=1, padx=5)
        
        # SWIPE BUTTONS - با مسافت بیشتر برای بالا
        ttk.Button(control_btn_frame, text="⬅", command=lambda: self.swipe(200, self.screen_height//2, self.screen_width-200, self.screen_height//2, 600)).grid(row=0, column=2, padx=2)
        ttk.Button(control_btn_frame, text="➡", command=lambda: self.swipe(self.screen_width-200, self.screen_height//2, 200, self.screen_height//2, 600)).grid(row=0, column=3, padx=2)
        # بالا: از پایین صفحه تا بالای صفحه (مسافت بیشتر)
        ttk.Button(control_btn_frame, text="⬆", command=lambda: self.swipe(self.screen_width//2, self.screen_height-200, self.screen_width//2, 200, 800)).grid(row=0, column=4, padx=2)
        # پایین: از بالای صفحه تا پایین صفحه
        ttk.Button(control_btn_frame, text="⬇", command=lambda: self.swipe(self.screen_width//2, 200, self.screen_width//2, self.screen_height-200, 800)).grid(row=0, column=5, padx=2)
        
        right_frame.rowconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=0)
    
    def get_screen_size(self):
        stdout, _, _ = self.execute_adb_text(["shell", "wm", "size"])
        if stdout:
            try:
                parts = stdout.split(":")[1].strip().split("x")
                if len(parts) == 2:
                    return int(parts[0]), int(parts[1])
            except:
                pass
        return 1080, 2400
    
    def capture_screen_simple(self):
        try:
            full_command = [self.adb_path]
            if self.device_serial:
                full_command.extend(["-s", self.device_serial])
            full_command.extend(["exec-out", "screencap", "-p"])
            
            result = subprocess.run(full_command, capture_output=True, timeout=3,
                                  creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            
            if result.returncode == 0 and result.stdout:
                img = Image.open(io.BytesIO(result.stdout))
                return img
        except Exception as e:
            pass
        return None
    
    def update_display(self, img):
        if img is None:
            return
        
        try:
            self.screen_width, self.screen_height = img.size
            
            canvas_w = self.phone_canvas.winfo_width()
            canvas_h = self.phone_canvas.winfo_height()
            
            if canvas_w < 10:
                canvas_w = 500
                canvas_h = 900
            
            ratio = min(canvas_w/img.width, canvas_h/img.height)
            new_w = int(img.width * ratio)
            new_h = int(img.height * ratio)
            
            img_resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            self.display_width, self.display_height = new_w, new_h
            
            self.phone_image = ImageTk.PhotoImage(img_resized)
            self.phone_canvas.config(width=new_w, height=new_h)
            self.phone_canvas.delete("all")
            self.phone_canvas.create_image(0, 0, anchor=tk.NW, image=self.phone_image)
            self.last_image = img
        except Exception as e:
            pass
    
    def stream_loop(self):
        self.log("📡 Streaming started...")
        
        frame_count = 0
        start_time = time.time()
        last_capture_time = 0
        target_interval = 0.2
        
        while self.streaming and self.device_connected:
            try:
                current_time = time.time()
                if current_time - last_capture_time < target_interval:
                    time.sleep(0.01)
                    continue
                
                img = self.capture_screen_simple()
                
                if img:
                    self.root.after(0, self.update_display, img)
                    frame_count += 1
                    last_capture_time = current_time
                    
                    if frame_count % 3 == 0:
                        elapsed = time.time() - start_time
                        fps = frame_count / elapsed if elapsed > 0 else 0
                        self.root.after(0, lambda: self.fps_label.config(text=f"FPS: {fps:.1f}"))
                else:
                    time.sleep(0.1)
                    
            except Exception as e:
                time.sleep(0.5)
        
        self.log("📡 Stream stopped")
    
    def toggle_stream(self):
        if not self.device_connected:
            messagebox.showerror("Error", "No device!")
            return
        
        if not self.streaming:
            self.streaming = True
            self.stream_btn.config(text="⏹ Stop Stream")
            self.log("📡 Starting stream...")
            self.stream_thread = threading.Thread(target=self.stream_loop, daemon=True)
            self.stream_thread.start()
        else:
            self.streaming = False
            self.stream_btn.config(text="▶ Start Stream")
            self.fps_label.config(text="FPS: 0")
    
    def canvas_click(self, event):
        if not self.device_connected or self.display_width == 0:
            return
        
        x = int((event.x / self.display_width) * self.screen_width)
        y = int((event.y / self.display_height) * self.screen_height)
        x = max(0, min(x, self.screen_width))
        y = max(0, min(y, self.screen_height))
        
        self.execute_adb_text(["shell", "input", "tap", str(x), str(y)])
        self.log(f"👆 Tap ({x}, {y})")
    
    def canvas_drag(self, event):
        if not self.device_connected or self.display_width == 0:
            return
        
        x = int((event.x / self.display_width) * self.screen_width)
        y = int((event.y / self.display_height) * self.screen_height)
        x = max(0, min(x, self.screen_width))
        y = max(0, min(y, self.screen_height))
        
        if self.drag_start:
            self.execute_adb_text(["shell", "input", "swipe", 
                            str(self.drag_start[0]), str(self.drag_start[1]), 
                            str(x), str(y), "200"])
        self.drag_start = (x, y)
    
    def canvas_release(self, event):
        self.drag_start = None
    
    def canvas_scroll(self, event):
        if not self.device_connected:
            return
        
        delta = 200 if event.delta > 0 else -200
        self.swipe(self.screen_width//2, self.screen_height//2, 
                  self.screen_width//2, self.screen_height//2 + delta, 300)
    
    def swipe(self, x1, y1, x2, y2, duration=500):
        if not self.device_connected:
            return
        
        x1 = max(0, min(x1, self.screen_width))
        y1 = max(0, min(y1, self.screen_height))
        x2 = max(0, min(x2, self.screen_width))
        y2 = max(0, min(y2, self.screen_height))
        
        self.execute_adb_text(["shell", "input", "swipe", str(x1), str(y1), str(x2), str(y2), str(duration)])
    
    def check_device_connection(self):
        self.log("Checking device...")
        
        stdout, stderr, code = self.execute_adb_text(["devices"])
        
        if code != 0:
            self.update_status(False)
            self.log(f"ADB error: {stderr}")
            return False
        
        lines = stdout.strip().split('\n')[1:]
        devices = []
        
        for line in lines:
            if line.strip():
                parts = line.strip().split()
                if len(parts) >= 2 and parts[1] == "device":
                    devices.append(parts[0])
        
        if devices:
            self.device_serial = devices[0]
            self.device_connected = True
            self.update_status(True)
            self.log(f"✅ Connected: {self.device_serial}")
            self.get_device_info()
            
            self.screen_width, self.screen_height = self.get_screen_size()
            self.log(f"📐 Screen: {self.screen_width}x{self.screen_height}")
            
            if self.streaming:
                self.streaming = False
                self.stream_btn.config(text="▶ Start Stream")
                time.sleep(0.3)
            
            img = self.capture_screen_simple()
            if img:
                self.update_display(img)
            
            return True
        else:
            self.device_connected = False
            self.device_serial = None
            self.update_status(False)
            self.log("❌ No device")
            
            if self.streaming:
                self.streaming = False
                self.stream_btn.config(text="▶ Start Stream")
            
            return False
    
    def get_device_info(self):
        stdout, _, _ = self.execute_adb_text(["shell", "getprop", "ro.product.model"])
        model = stdout.strip() or "Unknown"
        
        stdout, _, _ = self.execute_adb_text(["shell", "getprop", "ro.build.version.release"])
        android_version = stdout.strip() or "Unknown"
        
        stdout, _, _ = self.execute_adb_text(["shell", "getprop", "ro.product.manufacturer"])
        manufacturer = stdout.strip() or "Unknown"
        
        self.device_info_label.config(text=f"{manufacturer} {model} | Android {android_version}")
        self.log(f"📱 {manufacturer} {model}, Android {android_version}")
    
    def update_status(self, connected):
        color = "#00ff00" if connected else "#ff0000"
        self.status_indicator.itemconfig(self.status_circle, fill=color)
        self.status_label.config(text="Connected" if connected else "Disconnected")
    
    def log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
    
    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
    
    def go_home(self):
        if not self.device_connected:
            return
        self.execute_adb_text(["shell", "input", "keyevent", "KEYCODE_HOME"])
    
    def go_back(self):
        if not self.device_connected:
            return
        self.execute_adb_text(["shell", "input", "keyevent", "KEYCODE_BACK"])
    
    def show_recent(self):
        if not self.device_connected:
            return
        self.execute_adb_text(["shell", "input", "keyevent", "KEYCODE_APP_SWITCH"])
    
    def lock_screen(self):
        if not self.device_connected:
            return
        self.execute_adb_text(["shell", "input", "keyevent", "KEYCODE_POWER"])
    
    def unlock_screen(self):
        if not self.device_connected:
            return
        self.execute_adb_text(["shell", "input", "keyevent", "KEYCODE_POWER"])
    
    def volume_up(self):
        if not self.device_connected:
            return
        self.execute_adb_text(["shell", "input", "keyevent", "KEYCODE_VOLUME_UP"])
    
    def volume_down(self):
        if not self.device_connected:
            return
        self.execute_adb_text(["shell", "input", "keyevent", "KEYCODE_VOLUME_DOWN"])
    
    def take_screenshot(self):
        if not self.device_connected:
            messagebox.showerror("Error", "No device!")
            return
        
        self.log("📸 Screenshot...")
        timestamp = int(time.time())
        filename = f"screenshot_{timestamp}.png"
        
        stdout, stderr, code = self.execute_adb_text(["shell", "screencap", f"/sdcard/{filename}"])
        
        if code != 0:
            self.log(f"❌ Failed: {stderr}")
            return
        
        stdout, stderr, code = self.execute_adb_text(["pull", f"/sdcard/{filename}", filename])
        
        if code == 0:
            self.log(f"✅ Saved: {filename}")
            self.execute_adb_text(["shell", "rm", f"/sdcard/{filename}"])
        else:
            self.log(f"❌ Failed: {stderr}")
    
    def launch_app(self, package_name):
        if not self.device_connected:
            messagebox.showerror("Error", "No device!")
            return
        
        self.log(f"🚀 Launching {package_name}...")
        stdout, stderr, code = self.execute_adb_text(["shell", "monkey", "-p", package_name, "1"])
        
        if code == 0:
            self.log(f"✅ Launched")
        else:
            self.log(f"❌ Failed: {stderr}")
    
    def launch_custom_app(self):
        package = self.custom_package_entry.get().strip()
        if not package:
            messagebox.showerror("Error", "Enter package name!")
            return
        self.launch_app(package)
    
    def type_text(self):
        if not self.device_connected:
            messagebox.showerror("Error", "No device!")
            return
        
        text = self.text_entry.get().strip()
        if not text:
            messagebox.showerror("Error", "Enter text!")
            return
        
        self.log(f"⌨ Typing: {text}")
        escaped_text = text.replace(" ", "%s").replace("'", "\\'")
        stdout, stderr, code = self.execute_adb_text(["shell", "input", "text", escaped_text])
        
        if code == 0:
            self.log(f"✅ Typed")
        else:
            self.log(f"❌ Failed: {stderr}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ADBController(root)
    root.mainloop()