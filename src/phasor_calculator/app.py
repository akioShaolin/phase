"""Brazilian Portuguese desktop interface."""
import ctypes
import itertools
import sys
import tkinter as tk
from pathlib import Path
from tkinter import font, messagebox, simpledialog, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from . import __version__
from .calculations import (
    CONDUCTORS, CONNECTIONS, Equipment, angle_deg, calculate, from_power_factor,
    number, power_factor_magnitude,
)
from .plotting import COLORS, draw

NAME = "Phasor Calculator"
AUTHOR = "Pedro Akio Sakuma"
COPYRIGHT = f"© 2025–2026 {AUTHOR}"
ASSETS = Path(__file__).resolve().parent / "assets"


class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.pending = None
        self.window = None
        widget.bind("<Enter>", self.schedule, add="+")
        for event in ("<Leave>", "<ButtonPress>", "<Destroy>"):
            widget.bind(event, self.hide, add="+")

    def schedule(self, _event):
        self.hide()
        self.pending = self.widget.after(550, self.show)

    def show(self):
        self.pending = None
        widget = self.widget
        tip = self.window = tk.Toplevel(widget)
        tip.withdraw()
        tip.overrideredirect(True)
        tk.Label(tip, text=self.text, bg="#182e49", fg="white",
                 justify="left", wraplength=280, padx=10, pady=7).pack()
        tip.update_idletasks()
        x = max(0, min(widget.winfo_rootx(),
                       widget.winfo_screenwidth() - tip.winfo_reqwidth()))
        y = widget.winfo_rooty() + widget.winfo_height() + 6
        if y + tip.winfo_reqheight() > widget.winfo_screenheight():
            y = max(0, widget.winfo_rooty() - tip.winfo_reqheight() - 6)
        tip.geometry(f"+{x}+{y}")
        tip.deiconify()

    def hide(self, _event=None):
        if self.pending is not None:
            self.widget.after_cancel(self.pending)
            self.pending = None
        if self.window is not None:
            self.window.destroy()
            self.window = None


def reading(value, unit):
    if abs(value) >= 1000 and unit in ("W", "var", "VA"):
        return f"{value / 1000:.5g} k{unit}"
    return f"{value:.5g} {unit}"


class EquipmentDialog(simpledialog.Dialog):
    def __init__(self, parent, title, device=None, validator=None):
        self.device = device
        self.validator = validator
        super().__init__(parent, title)

    def body(self, frame):
        device = self.device
        self.values = {
            "Nome": tk.StringVar(frame, device.name if device else ""),
            "Ligação": tk.StringVar(frame, device.connection if device else "A-N"),
            "Entrada": tk.StringVar(frame, "P–Q"),
            "P": tk.StringVar(frame, str(device.power.real) if device else ""),
            "Q": tk.StringVar(frame, str(device.power.imag) if device else "0"),
            "|FP|": tk.StringVar(frame, "1"),
            "Reativo": tk.StringVar(frame, "Absorve (+Q)"),
            "Unidade P": tk.StringVar(frame, "W"),
            "Unidade Q": tk.StringVar(frame, "var"),
        }
        self.widgets = {}

        def field(label, row, options=(), column=1, help_text=""):
            widget = (ttk.Combobox(frame, textvariable=self.values[label], values=options,
                                  state="readonly", width=15) if options else
                      ttk.Entry(frame, textvariable=self.values[label], width=19))
            caption = ttk.Label(frame, text=label)
            caption.grid(row=row, column=column - 1, sticky="w", padx=6, pady=5)
            widget.grid(row=row, column=column, sticky="ew", padx=6, pady=5)
            self.widgets[label] = (caption, widget)
            if help_text:
                ToolTip(widget, help_text)
            return widget

        name = field("Nome", 0)
        field("Ligação", 1, CONNECTIONS,
              help_text="A-B-C representa um equipamento equilibrado. Informe P e Q totais.")
        mode = field("Entrada", 2, ("P–Q", "P–FP"))
        field("P", 3, help_text="Positivo para consumo. Negativo para geração.")
        field("Unidade P", 3, ("W", "kW"), column=3)
        field("Q", 4, help_text="Positivo para absorção. Negativo para fornecimento.")
        field("Unidade Q", 4, ("var", "kvar"), column=3)
        field("|FP|", 5, help_text="Módulo |P| / |S|. Para potência puramente reativa use P–Q.")
        field("Reativo", 6, ("Absorve (+Q)", "Fornece (−Q)"))
        self.error = ttk.Label(frame, foreground="#ac3442", wraplength=360)
        self.error.grid(row=7, column=0, columnspan=4, sticky="w", padx=6)
        self.mode = "P–Q"
        mode.bind("<<ComboboxSelected>>", self.change_mode)
        self.show_mode()
        return name

    def buttonbox(self):
        box = ttk.Frame(self, padding=(8, 0, 8, 8))
        ttk.Button(box, text="Confirmar", command=self.ok).pack(side="left", padx=4)
        ttk.Button(box, text="Cancelar", command=self.cancel).pack(side="left", padx=4)
        self.bind("<Return>", self.ok)
        self.bind("<Escape>", self.cancel)
        box.pack(anchor="e")

    def show_mode(self):
        direct = self.mode == "P–Q"
        for label in ("Q", "Unidade Q", "|FP|", "Reativo"):
            for widget in self.widgets[label]:
                if direct == (label in ("Q", "Unidade Q")):
                    widget.grid()
                else:
                    widget.grid_remove()

    def power(self):
        value = lambda key: self.values[key].get()
        p = number(value("P"), "P") * (1000 if value("Unidade P") == "kW" else 1)
        if self.mode == "P–FP":
            return from_power_factor(p, number(value("|FP|"), "|FP|"),
                                     value("Reativo") == "Absorve (+Q)")
        q = number(value("Q"), "Q") * (1000 if value("Unidade Q") == "kvar" else 1)
        return complex(p, q)

    def change_mode(self, _event):
        target = self.values["Entrada"].get()
        if target == self.mode:
            return
        message = ""
        try:
            power = self.power()
        except ValueError:
            power = None
        if power is not None and target == "P–FP" and power.imag and not power_factor_magnitude(power):
            self.values["Entrada"].set(self.mode)
            self.error.config(text="Este ponto de operação requer a entrada P–Q.")
            return
        if power is not None:
            self.values["|FP|"].set(str(power_factor_magnitude(power) or 1.0))
            self.values["Reativo"].set("Absorve (+Q)" if power.imag >= 0 else "Fornece (−Q)")
            scale = 1000 if self.values["Unidade Q"].get() == "kvar" else 1
            self.values["Q"].set(str(power.imag / scale))
        elif self.values["P"].get().strip():
            message = "Revise os valores após trocar o modo de entrada."
        self.mode = target
        self.error.config(text=message)
        self.show_mode()

    def validate(self):
        try:
            device = Equipment(self.values["Nome"].get().strip(),
                               self.values["Ligação"].get(), self.power())
            self.validator(device)
        except ValueError as error:
            self.error.config(text=str(error))
            return False
        self.result = device
        return True


class PhasorCalcApp:
    def __init__(self, root):
        self.root = root
        self.devices = {}
        self.ids = itertools.count(1)
        self.result = None
        self.auto_limits = None
        self.axes = None
        self.pending = None
        root.title(f"{NAME} {__version__}")
        scale = root.winfo_fpixels("1i") / 96
        width = int(1050 * min(scale, 1.5))
        height = int(680 * min(scale, 1.5))
        root.geometry(f"{min(width + 80, root.winfo_screenwidth())}x"
                      f"{min(height + 45, root.winfo_screenheight() - 65)}")
        root.minsize(min(width, root.winfo_screenwidth()),
                     min(height, root.winfo_screenheight() - 90))
        try:
            if sys.platform == "win32":
                root.iconbitmap(default=str(ASSETS / "icon.ico"))
            else:
                root.iconphoto(True, tk.PhotoImage(file=ASSETS / "icon.png"))
        except tk.TclError:
            pass
        self.style()
        self.layout()
        self.refresh()

    def style(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", background="#eef3f9", foreground="#182e49")
        style.configure("TButton", padding=(9, 5))
        style.configure("Primary.TButton", background="#17568d", foreground="white")
        style.map("Primary.TButton", background=[("active", "#123f69")])
        style.configure("Title.TLabel", font=("Segoe UI", 19, "bold"))
        style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=font.nametofont("TkDefaultFont").metrics("linespace") + 10,
                        fieldbackground="white", background="white")
        style.configure("Treeview.Heading", background="#dbe7f4")
        style.map("Treeview", background=[("selected", "#17568d")],
                  foreground=[("selected", "white")])

    def layout(self):
        outer = ttk.Frame(self.root, padding=(16, 10))
        outer.pack(fill="both", expand=True)
        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 10))
        ttk.Label(header, text=NAME, style="Title.TLabel").pack(side="left")
        ttk.Button(header, text="Sobre", command=self.about).pack(side="right")
        footer = ttk.Frame(outer)
        footer.pack(side="bottom", fill="x", pady=(8, 0))
        ttk.Label(footer, text="Componente fundamental • Valores RMS • Sequência ABC").pack(side="left")
        ttk.Label(footer, text=COPYRIGHT).pack(side="right")

        panes = ttk.Panedwindow(outer, orient="horizontal")
        panes.pack(fill="both", expand=True)
        left = ttk.Frame(panes, padding=(0, 0, 8, 0))
        right = ttk.Frame(panes, padding=(8, 0, 0, 0))
        panes.add(left, weight=2)
        panes.add(right, weight=3)
        self.network(left)
        self.equipment_table(left)
        self.dashboard(right)

    def network(self, parent):
        group = ttk.Labelframe(parent, text="Rede elétrica", padding=9)
        group.pack(fill="x", pady=(0, 9))
        self.voltage = tk.StringVar(group, "220")
        preset = ttk.Combobox(group, state="readonly", width=14,
                              values=("127 / 220 V", "220 / 380 V", "230 / 400 V"))
        preset.grid(row=0, column=0, columnspan=2, sticky="ew", padx=(0, 8), pady=(0, 6))
        preset.set("Predefinições")
        preset.bind("<<ComboboxSelected>>",
                    lambda _: self.voltage.set(("220", "380", "400")[preset.current()]))
        ToolTip(preset, "Valores nominais fase–neutro / fase–fase. O cálculo usa Vlinha / √3.")
        ttk.Label(group, text="Tensão entre fases (V)").grid(row=1, column=0, sticky="w")
        entry = ttk.Entry(group, width=12, textvariable=self.voltage)
        entry.grid(row=1, column=1, sticky="ew", padx=(8, 0))
        group.columnconfigure(1, weight=1)
        ToolTip(entry, "Tensão RMS VAB = VBC = VCA em magnitude. P e Q permanecem constantes.")
        self.network_status = ttk.Label(group, wraplength=280)
        self.network_status.grid(row=2, column=0, columnspan=2, sticky="w", pady=(7, 0))
        self.voltage.trace_add("write", self.voltage_changed)

    def equipment_table(self, parent):
        group = ttk.Labelframe(parent, text="Equipamentos", padding=9)
        group.pack(fill="both", expand=True)
        actions = ttk.Frame(group)
        actions.pack(fill="x", pady=(0, 8))
        for label, command in (("Adicionar", self.add), ("Editar", self.edit),
                               ("Duplicar", self.duplicate), ("Remover", self.remove)):
            style = "Primary.TButton" if label == "Adicionar" else "TButton"
            ttk.Button(actions, text=label, style=style, command=command).pack(side="left", padx=(0, 3))
        self.detail = ttk.Label(group, wraplength=330, text="Selecione um equipamento para ver suas correntes.")
        self.detail.pack(side="bottom", fill="x", pady=(7, 0))
        table = ttk.Frame(group)
        table.pack(fill="both", expand=True)
        columns = ("Nome", "Ligação", "P", "Q", "I RMS")
        self.tree = ttk.Treeview(table, columns=columns, show="headings", selectmode="browse",
                                 height=6)
        for name, width in zip(columns, (157, 62, 74, 74, 73)):
            self.tree.heading(name, text=name)
            self.tree.column(name, width=width, minwidth=45, anchor="w" if name == "Nome" else "e")
        for orient, row, column, sticky, view, scroll in (
            ("vertical", 0, 1, "ns", self.tree.yview, "yscrollcommand"),
            ("horizontal", 1, 0, "ew", self.tree.xview, "xscrollcommand"),
        ):
            bar = ttk.Scrollbar(table, orient=orient, command=view)
            bar.grid(row=row, column=column, sticky=sticky)
            self.tree.configure(**{scroll: bar.set})
        self.tree.grid(row=0, column=0, sticky="nsew")
        table.rowconfigure(0, weight=1)
        table.columnconfigure(0, weight=1)
        self.tree.bind("<Double-1>", self.double_click)
        self.tree.bind("<Return>", lambda _: self.edit())
        self.tree.bind("<Delete>", lambda _: self.remove())
        self.tree.bind("<<TreeviewSelect>>", lambda _: self.update_detail())

    def dashboard(self, parent):
        currents = ttk.Labelframe(parent, text="Correntes resultantes no barramento", padding=8)
        currents.pack(fill="x", pady=(0, 8))
        self.current_labels = {}
        for index, phase in enumerate(CONDUCTORS):
            currents.columnconfigure(index, weight=1, uniform="current")
            ttk.Label(currents, text=f"I{phase}", foreground=COLORS[phase],
                      font=("Segoe UI", 11, "bold")).grid(row=0, column=index)
            label = ttk.Label(currents, justify="center")
            label.grid(row=1, column=index, pady=(4, 0))
            self.current_labels[phase] = label

        power = ttk.Labelframe(parent, text="Balanço líquido de potência", padding=8)
        power.pack(fill="x", pady=(0, 8))
        self.power_labels = []
        for index, name in enumerate(("P", "Q", "|S líquido|", "P / |S líquido|")):
            power.columnconfigure(index, weight=1, uniform="power")
            ttk.Label(power, text=name).grid(row=0, column=index)
            label = ttk.Label(power)
            label.grid(row=1, column=index, pady=(4, 0))
            self.power_labels.append(label)
        ToolTip(self.power_labels[-1], "Razão assinada da potência líquida. Correntes podem existir "
                "mesmo quando as potências líquidas se cancelam.")

        graph = ttk.Labelframe(parent, text="Diagrama fasorial", padding=6)
        graph.pack(fill="both", expand=True)
        controls = ttk.Frame(graph)
        controls.pack(fill="x")
        self.projection = tk.StringVar(graph, "Polar")
        select = ttk.Combobox(controls, width=10, textvariable=self.projection,
                              values=("Polar", "Cartesiano"), state="readonly")
        select.pack(side="left", padx=3)
        select.bind("<<ComboboxSelected>>", lambda _: self.redraw(reset=True))
        self.references = tk.BooleanVar(graph, True)
        self.neutral = tk.BooleanVar(graph, True)
        for label, variable in (("Tensões ref.", self.references), ("Neutro", self.neutral)):
            check = ttk.Checkbutton(controls, text=label, variable=variable, command=self.redraw)
            check.pack(side="left", padx=3)
            if variable is self.references:
                ToolTip(check, "Referências angulares de tensão em escala normalizada.")
        ttk.Button(controls, text="Autoescala", command=lambda: self.redraw(reset=True)).pack(side="right")
        self.figure = Figure(figsize=(4, 3), dpi=96, layout="constrained", facecolor="#eef3f9")
        self.canvas = FigureCanvasTkAgg(self.figure, master=graph)
        toolbar = self.toolbar = NavigationToolbar2Tk(self.canvas, graph, pack_toolbar=False)
        toolbar.pack(side="bottom", fill="x")
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def about(self):
        messagebox.showinfo("Sobre", f"{NAME} {__version__}\n\n{COPYRIGHT}\nLicença MIT",
                            parent=self.root)

    def voltage_changed(self, *_args):
        if self.pending is not None:
            self.root.after_cancel(self.pending)
        self.pending = self.root.after_idle(self.refresh)

    def selected(self):
        return next(iter(self.tree.selection()), None)

    def add(self):
        self.change("Adicionar equipamento")

    def edit(self):
        key = self.selected()
        if key:
            self.change("Editar equipamento", key, self.devices[key])

    def duplicate(self):
        key = self.selected()
        if key:
            source = self.devices[key]
            self.change("Duplicar equipamento", device=Equipment(
                f"{source.name} (cópia)", source.connection, source.power))

    def double_click(self, event):
        key = self.tree.identify_row(event.y)
        if key and self.tree.identify_region(event.x, event.y) == "cell":
            self.change("Editar equipamento", key, self.devices[key])

    def change(self, title, key=None, device=None):
        key = key or str(next(self.ids))

        def validator(candidate):
            calculate(number(self.voltage.get(), "Tensão de linha"),
                      {**self.devices, key: candidate})

        dialog = EquipmentDialog(self.root, title, device, validator)
        if dialog.result is not None:
            self.devices[key] = dialog.result
            self.refresh()
            self.tree.selection_set(key)
            self.tree.focus(key)
            self.tree.see(key)

    def remove(self):
        key = self.selected()
        if key and messagebox.askyesno("Remover equipamento",
                                       f"Remover {self.devices[key].name}?", parent=self.root):
            del self.devices[key]
            self.tree.delete(key)
            self.refresh()

    def refresh(self):
        if self.pending is not None:
            self.root.after_cancel(self.pending)
        self.pending = None
        try:
            self.result = calculate(number(self.voltage.get(), "Tensão de linha"), self.devices)
        except ValueError as error:
            self.result = None
            self.network_status.config(text=str(error), foreground="#ac3442")
        else:
            v = self.result.voltages
            self.network_status.config(
                text=f"Fase–neutro {abs(v['A']):.6g} V  •  Fase–fase {abs(v['AB']):.6g} V",
                foreground="#182e49")
        for key, device in self.devices.items():
            amps = "—"
            if self.result:
                amps = reading(max(map(abs, self.result.equipment_currents[key].values())), "A")
            values = (device.name, device.connection, reading(device.power.real, "W"),
                      reading(device.power.imag, "var"), amps)
            if self.tree.exists(key):
                self.tree.item(key, values=values)
            else:
                self.tree.insert("", "end", iid=key, values=values)

        for phase, label in self.current_labels.items():
            label.config(text=self.current_text(self.result.currents[phase]) if self.result else "—")
        metrics = ("—",) * 4
        if self.result:
            power = self.result.power
            ratio = self.result.signed_net_power_factor
            metrics = (reading(power.real, "W"), reading(power.imag, "var"),
                       reading(abs(power), "VA"), f"{ratio:.4f}" if ratio is not None else "Indefinido")
        for label, value in zip(self.power_labels, metrics):
            label.config(text=value)
        self.update_detail()
        self.redraw()

    @staticmethod
    def current_text(z, separator="\n"):
        angle = angle_deg(z)
        return f"{abs(z):.5g} A{separator}∠ {angle:.2f}°" if angle is not None else "0 A"

    def update_detail(self):
        key = self.selected()
        if not key:
            text = "Selecione um equipamento para ver suas correntes."
        elif not self.result:
            text = "Correntes indisponíveis."
        else:
            device = self.devices[key]
            pf = power_factor_magnitude(device.power)
            parts = [f"I{p} {self.current_text(i, ' ')}"
                     for p, i in self.result.equipment_currents[key].items()]
            text = "  •  ".join([f"|FP| {pf:.4f}" if pf is not None else "|FP| indefinido", *parts])
        self.detail.config(text=text)

    def redraw(self, reset=False):
        polar = self.projection.get() == "Polar"
        projection = "polar" if polar else "rectilinear"
        if self.axes is None or self.axes.name != projection:
            self.figure.clear()
            self.axes = self.figure.add_subplot(projection=projection)
            reset = True
        if self.result is None:
            reset = True
        prior = (self.axes.get_xlim(), self.axes.get_ylim())
        draw(self.axes, self.result, polar, self.references.get(), self.neutral.get())
        self.auto_limits, old_auto = (self.axes.get_xlim(), self.axes.get_ylim()), self.auto_limits
        if not reset and old_auto and prior != old_auto:
            self.axes.set_xlim(prior[0])
            self.axes.set_ylim(prior[1])
        else:
            self.toolbar.update()
            self.toolbar.push_current()
        self.canvas.draw_idle()


def main():
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    PhasorCalcApp(root)
    root.mainloop()
