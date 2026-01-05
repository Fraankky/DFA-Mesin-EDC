import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as patches

class DFA_EDC:
    def __init__(self, root):
        self.root = root
        self.root.title("DFA Mesin EDC Pembayaran - UMKM Yogyakarta")
        self.root.geometry("900x700")

        # DFA Definition: Q, Σ, δ, q0, F
        self.states = ['q0', 'q1', 'q2', 'q3', 'q4', 'q5']
        self.alphabet = ['C', 'P', 'E', 'A', 'R']
        self.start_state = 'q0'
        self.accept_states = ['q5']
        self.current_state = self.start_state
        self.transition_table = {
            'q0': {'C': 'q1', 'P': 'q0', 'E': 'q0', 'A': 'q0', 'R': 'q0'},
            'q1': {'C': 'q1', 'P': 'q2', 'E': 'q3', 'A': 'q0', 'R': 'q0'},
            'q2': {'C': 'q0', 'P': 'q2', 'E': 'q3', 'A': 'q5', 'R': 'q0'},
            'q3': {'C': 'q0', 'P': 'q2', 'E': 'q4', 'A': 'q0', 'R': 'q4'},
            'q4': {'C': 'q4', 'P': 'q4', 'E': 'q4', 'A': 'q4', 'R': 'q4'},
            'q5': {'C': 'q0', 'P': 'q0', 'E': 'q0', 'A': 'q5', 'R': 'q0'}
        }
        self.input_history = []

        self.setup_gui()

    def setup_gui(self):
        # Frame atas: Kontrol
        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=10)

        ttk.Button(control_frame, text="Swipe Card (C)", command=lambda: self.input_action('C')).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="PIN Benar (P)", command=lambda: self.input_action('P')).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="PIN Salah (E)", command=lambda: self.input_action('E')).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Approve (A)", command=lambda: self.input_action('A')).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Cancel (R)", command=lambda: self.input_action('R')).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Reset", command=self.reset).pack(side=tk.LEFT, padx=5)

        # Status
        self.status_label = ttk.Label(control_frame, text="State Saat Ini: q0 (Idle)", font=('Arial', 12, 'bold'))
        self.status_label.pack(side=tk.LEFT, padx=20)

        self.history_label = ttk.Label(control_frame, text="History: []")
        self.history_label.pack(side=tk.LEFT, padx=10)

        # Frame diagram
        diagram_frame = ttk.LabelFrame(self.root, text="Diagram State DFA EDC", padding=10)
        diagram_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.fig, self.ax = plt.subplots(figsize=(10, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, diagram_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.draw_diagram()

        # Tabel Transisi
        table_frame = ttk.LabelFrame(self.root, text="Tabel Transisi δ(q, input)", padding=10)
        table_frame.pack(fill=tk.X, padx=10, pady=5)

        columns = ['State'] + self.alphabet
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=7)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=80)
        self.tree.pack(fill=tk.X)
        self.populate_table()

    def input_action(self, inp):
        if self.current_state in self.transition_table:
            new_state = self.transition_table[self.current_state].get(inp, 'q4')
            self.current_state = new_state
            self.input_history.append(inp)
        status = "ACCEPT" if self.current_state in self.accept_states else "REJECT"
        color = "green" if status == "ACCEPT" else "red"
        self.status_label.config(text=f"State: {self.current_state} ({status}) | Input: {inp}", foreground=color)
        self.history_label.config(text=f"History: {''.join(self.input_history)}")
        self.draw_diagram()

    def reset(self):
        self.current_state = self.start_state
        self.input_history = []
        self.status_label.config(text="State Saat Ini: q0 (Idle)")
        self.history_label.config(text="History: []")
        self.draw_diagram()

    def draw_diagram(self):
        self.ax.clear()
        # Gambar states
        state_labels = {
            'q0': 'Idle', 'q1': 'Card Read', 'q2': 'PIN OK',
            'q3': 'PIN Error', 'q4': 'Reject (Absorbing)', 'q5': 'Approved'
        }
        colors = ['lightblue' if s == self.current_state else 'lightgreen' if s in self.accept_states else 'lightcoral' for s in self.states]

        for i, state in enumerate(self.states):
            x, y = (i % 3) * 2.5 + 1, 4 - (i // 3) * 2
            circle = patches.Circle((x, y), 0.4, facecolor=colors[i], edgecolor='black')
            self.ax.add_patch(circle)
            self.ax.text(x, y, state, ha='center', va='center', fontweight='bold')
            self.ax.text(x, y - 0.7, state_labels[state], ha='center', fontsize=8)

        # Arrows (simplified)
        arrows = [('q0', 'C', 'q1'), ('q1', 'P', 'q2'), ('q1', 'E', 'q3'), ('q2', 'A', 'q5'), ('q2', 'R', 'q0')]
        for src, label, dst in arrows:
            src_idx = self.states.index(src)
            dst_idx = self.states.index(dst)
            x1, y1 = (src_idx % 3)*2.5 +1, 4 - (src_idx//3)*2
            x2, y2 = (dst_idx % 3)*2.5 +1, 4 - (dst_idx//3)*2
            self.ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                           arrowprops=dict(arrowstyle='->', lw=1.5, color='blue'))
            self.ax.text((x1+x2)/2, (y1+y2)/2 + 0.1, label, fontsize=10, ha='center')

        self.ax.set_xlim(0, 8)
        self.ax.set_ylim(0, 5)
        self.ax.set_title("DFA Alur Transaksi EDC (Optimalisasi UMKM Yogyakarta)", fontsize=14)
        self.ax.axis('off')
        self.canvas.draw()

    def populate_table(self):
        for state in self.states:
            self.tree.insert('', 'end', values=[state] + [self.transition_table[state][sym] for sym in self.alphabet])

if __name__ == "__main__":
    root = tk.Tk()
    app = DFA_EDC(root)
    root.mainloop()
