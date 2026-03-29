#!/usr/bin/env python3
"""
macOS Port Monitor Widget - Matrix Style
A floating desktop widget that shows all listening ports and lets you kill processes.
"""

import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
import os
import signal
import re
import random

# Matrix color palette
BG = "#000000"
BG_DARK = "#0a0a0a"
BG_HEADER = "#001100"
GREEN = "#00ff41"
GREEN_DIM = "#00aa2a"
GREEN_BRIGHT = "#39ff14"
GREEN_DARK = "#003b00"
RED = "#ff0040"
FONT_MONO = ("Courier", 12)
FONT_MONO_SM = ("Courier", 11)
FONT_MONO_TITLE = ("Courier", 15, "bold")
FONT_MONO_BTN = ("Courier", 11, "bold")


class MatrixRain:
    """Draws matrix rain effect on a canvas."""

    def __init__(self, canvas, width, height):
        self.canvas = canvas
        self.width = width
        self.height = height
        self.columns = width // 14
        self.drops = [random.randint(-20, 0) for _ in range(self.columns)]
        self.chars = "01アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン"

    def step(self):
        self.canvas.delete("rain")
        for i, drop in enumerate(self.drops):
            x = i * 14
            y = drop * 14
            if 0 <= y < self.height:
                char = random.choice(self.chars)
                self.canvas.create_text(
                    x, y, text=char, fill=GREEN_DIM, font=("Courier", 10),
                    anchor="nw", tags="rain"
                )
            # Dim trail
            for j in range(1, 4):
                ty = y - j * 14
                if 0 <= ty < self.height:
                    char = random.choice(self.chars)
                    alpha_green = max(0, 0x41 - j * 0x15)
                    color = f"#00{alpha_green:02x}00"
                    self.canvas.create_text(
                        x, ty, text=char, fill=color, font=("Courier", 10),
                        anchor="nw", tags="rain"
                    )

            self.drops[i] += 1
            if self.drops[i] * 14 > self.height + 60:
                self.drops[i] = random.randint(-10, 0)


class PortWidget:
    REFRESH_MS = 3000

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("[ PORT MONITOR ]")
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.93)
        self.root.configure(bg=BG)
        self.root.geometry("580x550+50+50")
        self.root.minsize(500, 350)

        self._drag_data = {"x": 0, "y": 0}
        self._build_ui()
        self._refresh_ports()
        self._animate_rain()

    def _build_ui(self):
        # Matrix rain background canvas (behind title)
        self.rain_canvas = tk.Canvas(
            self.root, bg=BG, height=40, highlightthickness=0
        )
        self.rain_canvas.pack(fill=tk.X)
        self.rain = MatrixRain(self.rain_canvas, 580, 40)

        # Title bar overlay
        title_frame = tk.Frame(self.root, bg=BG_HEADER, cursor="fleur")
        title_frame.place(in_=self.rain_canvas, relwidth=1, relheight=1)
        title_frame.bind("<Button-1>", self._on_drag_start)
        title_frame.bind("<B1-Motion>", self._on_drag_motion)

        tk.Label(
            title_frame, text=">>> PORT MONITOR <<<",
            font=FONT_MONO_TITLE, fg=GREEN_BRIGHT, bg=BG_HEADER, anchor="w"
        ).pack(side=tk.LEFT, padx=12, pady=8)

        btn_frame = tk.Frame(title_frame, bg=BG_HEADER)
        btn_frame.pack(side=tk.RIGHT, padx=8)

        tk.Button(
            btn_frame, text="[SCAN]", font=FONT_MONO_BTN,
            fg=GREEN, bg=BG, bd=1, relief="solid",
            activebackground=GREEN_DARK, activeforeground=GREEN_BRIGHT,
            command=self._refresh_ports
        ).pack(side=tk.LEFT, padx=4)

        tk.Button(
            btn_frame, text="[EXIT]", font=FONT_MONO_BTN,
            fg=RED, bg=BG, bd=1, relief="solid",
            activebackground="#330000", activeforeground=RED,
            command=self.root.quit
        ).pack(side=tk.LEFT, padx=4)

        # Separator
        tk.Frame(self.root, bg=GREEN_DARK, height=1).pack(fill=tk.X)

        # Filter bar
        filter_frame = tk.Frame(self.root, bg=BG)
        filter_frame.pack(fill=tk.X, padx=10, pady=(8, 4))

        tk.Label(
            filter_frame, text="grep>", font=FONT_MONO_SM,
            fg=GREEN_DIM, bg=BG
        ).pack(side=tk.LEFT)

        self.filter_var = tk.StringVar()
        self.filter_var.trace_add("write", lambda *_: self._refresh_ports())
        tk.Entry(
            filter_frame, textvariable=self.filter_var,
            font=FONT_MONO, fg=GREEN, bg=BG_DARK,
            insertbackground=GREEN_BRIGHT, bd=0, highlightthickness=1,
            highlightcolor=GREEN, highlightbackground=GREEN_DARK
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0), ipady=3)

        # Kill-by-port bar
        kill_frame = tk.Frame(self.root, bg=BG)
        kill_frame.pack(fill=tk.X, padx=10, pady=(4, 8))

        tk.Label(
            kill_frame, text="kill>", font=FONT_MONO_SM,
            fg=GREEN_DIM, bg=BG
        ).pack(side=tk.LEFT)

        self.kill_port_var = tk.StringVar()
        kill_entry = tk.Entry(
            kill_frame, textvariable=self.kill_port_var, width=12,
            font=FONT_MONO, fg=GREEN, bg=BG_DARK,
            insertbackground=GREEN_BRIGHT, bd=0, highlightthickness=1,
            highlightcolor=GREEN, highlightbackground=GREEN_DARK
        )
        kill_entry.pack(side=tk.LEFT, padx=(6, 6), ipady=3)
        kill_entry.bind("<Return>", lambda e: self._kill_by_port())

        tk.Button(
            kill_frame, text="[KILL]", font=FONT_MONO_BTN,
            fg=BG, bg=RED, bd=0, padx=10,
            activebackground="#cc0033", activeforeground=BG,
            command=self._kill_by_port
        ).pack(side=tk.LEFT)

        tk.Label(
            kill_frame, text="(comma-separated)", font=("Courier", 9),
            fg=GREEN_DARK, bg=BG
        ).pack(side=tk.LEFT, padx=(8, 0))

        # Separator
        tk.Frame(self.root, bg=GREEN_DARK, height=1).pack(fill=tk.X, padx=10)

        # Port list
        list_frame = tk.Frame(self.root, bg=BG)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(6, 10))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Matrix.Treeview",
                         background=BG_DARK, foreground=GREEN,
                         fieldbackground=BG_DARK, font=FONT_MONO_SM,
                         rowheight=24, borderwidth=0)
        style.configure("Matrix.Treeview.Heading",
                         background=BG_HEADER, foreground=GREEN_BRIGHT,
                         font=FONT_MONO_BTN, borderwidth=1, relief="solid")
        style.map("Matrix.Treeview",
                   background=[("selected", GREEN_DARK)],
                   foreground=[("selected", GREEN_BRIGHT)])
        style.map("Matrix.Treeview.Heading",
                   background=[("active", GREEN_DARK)])

        columns = ("port", "pid", "process", "user", "addr")
        self.tree = ttk.Treeview(
            list_frame, columns=columns, show="headings",
            style="Matrix.Treeview", selectmode="extended"
        )
        self.tree.heading("port", text="PORT")
        self.tree.heading("pid", text="PID")
        self.tree.heading("process", text="PROCESS")
        self.tree.heading("user", text="USER")
        self.tree.heading("addr", text="ADDRESS")
        self.tree.column("port", width=65, anchor="e")
        self.tree.column("pid", width=65, anchor="e")
        self.tree.column("process", width=160)
        self.tree.column("user", width=90)
        self.tree.column("addr", width=120)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Right-click context menu
        self.context_menu = tk.Menu(
            self.root, tearoff=0, bg=BG_DARK, fg=GREEN,
            activebackground=GREEN_DARK, activeforeground=GREEN_BRIGHT,
            font=FONT_MONO_SM
        )
        self.context_menu.add_command(label=">> Kill (SIGTERM)", command=self._kill_selected)
        self.context_menu.add_command(label=">> Force Kill (SIGKILL)", command=lambda: self._kill_selected(force=True))
        self.context_menu.add_separator()
        self.context_menu.add_command(label=">> Copy Port", command=self._copy_port)
        self.context_menu.add_command(label=">> Copy PID", command=self._copy_pid)

        self.tree.bind("<Button-2>", self._show_context_menu)
        self.tree.bind("<Control-Button-1>", self._show_context_menu)

        # Status bar
        self.status_var = tk.StringVar(value="[SCANNING...]")
        tk.Label(
            self.root, textvariable=self.status_var, font=("Courier", 10),
            fg=GREEN_DIM, bg=BG, anchor="w"
        ).pack(fill=tk.X, padx=12, pady=(0, 6))

    def _animate_rain(self):
        self.rain.step()
        self.root.after(150, self._animate_rain)

    def _get_listening_ports(self):
        """Get all listening ports using lsof."""
        try:
            result = subprocess.run(
                ["lsof", "-iTCP", "-sTCP:LISTEN", "-nP"],
                capture_output=True, text=True, timeout=5
            )
            lines = result.stdout.strip().split("\n")
            if len(lines) < 2:
                return []

            ports = []
            seen = set()
            for line in lines[1:]:
                parts = line.split()
                if len(parts) < 9:
                    continue
                process = parts[0]
                pid = parts[1]
                user = parts[2]
                # NAME is second-to-last column (last is "(LISTEN)")
                name = parts[-2]
                match = re.search(r':(\d+)$', name)
                if not match:
                    continue
                port = match.group(1)
                # Get address part
                addr = name.rsplit(":", 1)[0]
                key = (port, pid)
                if key in seen:
                    continue
                seen.add(key)
                ports.append({
                    "port": int(port), "pid": pid,
                    "process": process, "user": user, "addr": addr
                })

            ports.sort(key=lambda x: x["port"])
            return ports
        except Exception:
            return []

    def _refresh_ports(self):
        """Refresh the port list."""
        if hasattr(self, "_refresh_id"):
            self.root.after_cancel(self._refresh_id)

        ports = self._get_listening_ports()
        filter_text = self.filter_var.get().lower()

        self.tree.delete(*self.tree.get_children())
        count = 0
        for p in ports:
            searchable = f"{p['port']} {p['pid']} {p['process']} {p['user']} {p['addr']}".lower()
            if filter_text and filter_text not in searchable:
                continue
            self.tree.insert("", tk.END, values=(
                p["port"], p["pid"], p["process"], p["user"], p["addr"]
            ))
            count += 1

        self.status_var.set(f"[{count} ACTIVE PORT{'S' if count != 1 else ''}] // auto-refresh: 3s")
        self._refresh_id = self.root.after(self.REFRESH_MS, self._refresh_ports)

    def _kill_selected(self, force=False):
        """Kill the selected process(es) in the treeview."""
        selected = self.tree.selection()
        if not selected:
            return
        sig = signal.SIGKILL if force else signal.SIGTERM
        killed = []
        for item in selected:
            vals = self.tree.item(item, "values")
            pid = int(vals[1])
            port = vals[0]
            try:
                os.kill(pid, sig)
                killed.append(f":{port} PID={pid}")
            except PermissionError:
                cmd = "kill" if not force else "kill -9"
                subprocess.run(
                    ["osascript", "-e",
                     f'do shell script "{cmd} {pid}" with administrator privileges'],
                    capture_output=True
                )
                killed.append(f":{port} PID={pid} [sudo]")
            except ProcessLookupError:
                pass

        if killed:
            self._refresh_ports()

    def _kill_by_port(self):
        """Kill process on the port entered in the kill-port field."""
        port_str = self.kill_port_var.get().strip()
        if not port_str:
            return
        port_nums = [p.strip() for p in port_str.split(",") if p.strip().isdigit()]
        if not port_nums:
            messagebox.showwarning("INVALID", "Enter valid port number(s), comma-separated.")
            return

        killed = []
        for port in port_nums:
            try:
                result = subprocess.run(
                    ["lsof", "-ti", f":{port}"],
                    capture_output=True, text=True, timeout=3
                )
                pids = result.stdout.strip().split()
                for pid in pids:
                    if pid:
                        try:
                            os.kill(int(pid), signal.SIGTERM)
                            killed.append(f":{port} PID={pid}")
                        except PermissionError:
                            subprocess.run(
                                ["osascript", "-e",
                                 f'do shell script "kill {pid}" with administrator privileges'],
                                capture_output=True
                            )
                            killed.append(f":{port} PID={pid} [sudo]")
                        except ProcessLookupError:
                            pass
            except Exception:
                pass

        if killed:
            self.kill_port_var.set("")
            self._refresh_ports()
            messagebox.showinfo("TERMINATED", "Killed:\n" + "\n".join(killed))
        else:
            messagebox.showinfo("NOT FOUND", f"No process on port(s): {port_str}")

    def _copy_port(self):
        selected = self.tree.selection()
        if selected:
            vals = self.tree.item(selected[0], "values")
            self.root.clipboard_clear()
            self.root.clipboard_append(vals[0])

    def _copy_pid(self):
        selected = self.tree.selection()
        if selected:
            vals = self.tree.item(selected[0], "values")
            self.root.clipboard_clear()
            self.root.clipboard_append(vals[1])

    def _show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.tk_popup(event.x_root, event.y_root)

    def _on_drag_start(self, event):
        self._drag_data["x"] = event.x
        self._drag_data["y"] = event.y

    def _on_drag_motion(self, event):
        dx = event.x - self._drag_data["x"]
        dy = event.y - self._drag_data["y"]
        x = self.root.winfo_x() + dx
        y = self.root.winfo_y() + dy
        self.root.geometry(f"+{x}+{y}")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = PortWidget()
    app.run()
