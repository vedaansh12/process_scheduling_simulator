import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ---------- Process Class ----------
class Process:
    def __init__(self, pid, burst_time, arrival_time, priority):
        self.pid = pid
        self.burst_time = burst_time
        self.arrival_time = arrival_time
        self.priority = priority
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.start_time = -1
        self.response_time = 0
        self.remaining_time = burst_time

# ---------- Scheduling Algorithms ----------
def fcfs(processes):
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    for p in processes:
        if current_time < p.arrival_time:
            current_time = p.arrival_time
        p.start_time = current_time
        p.completion_time = current_time + p.burst_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
        p.response_time = p.start_time - p.arrival_time
        current_time = p.completion_time
    return processes

def sjf_preemptive(processes):
    time = 0
    completed = 0
    n = len(processes)
    ready_queue = []
    processes.sort(key=lambda x: x.arrival_time)
    process_seq = []

    while completed != n:
        for p in processes:
            if p.arrival_time <= time and p.remaining_time > 0 and p not in ready_queue:
                ready_queue.append(p)
        if ready_queue:
            current = min(ready_queue, key=lambda x: x.remaining_time)
            if current.start_time == -1:
                current.start_time = time
            current.remaining_time -= 1
            process_seq.append(current.pid)
            time += 1
            if current.remaining_time == 0:
                current.completion_time = time
                current.turnaround_time = current.completion_time - current.arrival_time
                current.waiting_time = current.turnaround_time - current.burst_time
                current.response_time = current.start_time - current.arrival_time
                completed += 1
                ready_queue.remove(current)
        else:
            process_seq.append("Idle")
            time += 1
    return processes, process_seq

def priority_preemptive(processes):
    time = 0
    completed = 0
    n = len(processes)
    ready_queue = []
    processes.sort(key=lambda x: x.arrival_time)
    process_seq = []

    while completed != n:
        for p in processes:
            if p.arrival_time <= time and p.remaining_time > 0 and p not in ready_queue:
                ready_queue.append(p)
        if ready_queue:
            current = min(ready_queue, key=lambda x: x.priority)
            if current.start_time == -1:
                current.start_time = time
            current.remaining_time -= 1
            process_seq.append(current.pid)
            time += 1
            if current.remaining_time == 0:
                current.completion_time = time
                current.turnaround_time = current.completion_time - current.arrival_time
                current.waiting_time = current.turnaround_time - current.burst_time
                current.response_time = current.start_time - current.arrival_time
                completed += 1
                ready_queue.remove(current)
        else:
            process_seq.append("Idle")
            time += 1
    return processes, process_seq

def round_robin(processes, quantum):
    time = 0
    queue = []
    process_seq = []
    processes.sort(key=lambda x: x.arrival_time)
    n = len(processes)
    completed = 0
    visited = [False] * n

    while completed != n:
        for i, p in enumerate(processes):
            if p.arrival_time <= time and not visited[i]:
                queue.append(p)
                visited[i] = True

        if not queue:
            process_seq.append("Idle")
            time += 1
            continue

        current = queue.pop(0)
        if current.start_time == -1:
            current.start_time = time
        exec_time = min(quantum, current.remaining_time)
        for _ in range(exec_time):
            process_seq.append(current.pid)
        current.remaining_time -= exec_time
        time += exec_time

        for i, p in enumerate(processes):
            if p.arrival_time <= time and not visited[i]:
                queue.append(p)
                visited[i] = True

        if current.remaining_time > 0:
            queue.append(current)
        else:
            current.completion_time = time
            current.turnaround_time = current.completion_time - current.arrival_time
            current.waiting_time = current.turnaround_time - current.burst_time
            current.response_time = current.start_time - current.arrival_time
            completed += 1

    return processes, process_seq

# ---------- Scheduler Application GUI ----------
class SchedulerApp:
    def __init__(self, root):  # ✅ FIXED constructor
        self.root = root
        self.root.title("Process Scheduling Simulator")
        self.metrics = {}
        self.processes_list = []
        self.tabs = {}
        self.setup_ui()

    def setup_ui(self):
        heading = tk.Label(self.root, text="💻 Process Scheduling Simulator",
                           font=("Helvetica", 20, "bold"), fg="#00ffd5", bg="#1e1e1e")
        heading.grid(row=0, column=0, pady=(10, 0), sticky="n")

        self.root.configure(bg="#1e1e1e")
        self.build_form()

        self.tab_control = ttk.Notebook(self.root)
        for algo in ["FCFS", "SJF", "Priority", "Round Robin"]:
            tab = ttk.Frame(self.tab_control)
            self.tab_control.add(tab, text=algo)
            self.tabs[algo] = tab
            self.build_tab(tab, algo)
        self.tab_control.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")

        tk.Button(self.root, text="📊 Compare Metrics", command=self.compare_metrics,
                  bg="#007acc", fg="white").grid(row=3, column=0, pady=10)
        tk.Button(self.root, text="🏆 Recommend Best Algorithm", command=self.recommend_best_algorithm,
                  bg="#28a745", fg="white").grid(row=4, column=0, pady=(0, 10))

        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

    def build_form(self):
        form_frame = tk.Frame(self.root, bg="#1e1e1e")
        form_frame.grid(row=1, column=0, pady=10)

        labels = ["PID", "Arrival", "Burst", "Priority", "Quantum (RR)"]
        self.entries = []
        for i, label in enumerate(labels):
            tk.Label(form_frame, text=label, bg="#1e1e1e", fg="white").grid(row=0, column=i)
            entry = tk.Entry(form_frame, bg="#2b2b2b", fg="white", insertbackground="white", width=10)
            entry.grid(row=1, column=i)
            self.entries.append(entry)

        tk.Button(form_frame, text="➕ Add Process", command=self.add_process,
                  bg="#17a2b8", fg="white").grid(row=1, column=5, padx=6)
        tk.Button(form_frame, text="🧹 Clear All", command=self.clear_all,
                  bg="#dc3545", fg="white").grid(row=1, column=6, padx=6)

    def build_tab(self, tab, algo):
        tree = ttk.Treeview(tab, columns=("PID", "Arrival", "Burst", "Priority"), show="headings")
        for col in tree["columns"]:
            tree.heading(col, text=col)
        tree.grid(row=0, column=0, columnspan=3, sticky="nsew", padx=5, pady=5)

        tab.text = tk.Text(tab, height=8, width=60, bg="#2b2b2b", fg="white")
        tab.text.grid(row=1, column=0, columnspan=3)

        tab.cpu_label = tk.Label(tab, text="", bg="#1e1e1e", fg="#00ffd5")
        tab.cpu_label.grid(row=2, column=0, columnspan=3)

        tab.tree = tree
        tab.canvas_widgets = []

        tk.Button(tab, text=f"▶ Run {algo}", command=lambda: self.run_algorithm(algo),
                  bg="#ffc107", fg="black").grid(row=3, column=0, columnspan=3, pady=5)

    def add_process(self):
        try:
            p = Process(
                self.entries[0].get(),
                int(self.entries[2].get()),
                int(self.entries[1].get()),
                int(self.entries[3].get())
            )
            self.processes_list.append(p)
            for tab in self.tabs.values():
                tab.tree.insert("", "end", values=(p.pid, p.arrival_time, p.burst_time, p.priority))
        except:
            messagebox.showerror("Error", "Invalid input")

    def clear_all(self):
        self.processes_list.clear()
        for tab in self.tabs.values():
            tab.tree.delete(*tab.tree.get_children())
            tab.text.delete(1.0, tk.END)
            tab.cpu_label.config(text="")
            for widget in tab.canvas_widgets:
                widget.get_tk_widget().destroy()
            tab.canvas_widgets.clear()
        self.metrics.clear()

    def run_algorithm(self, algo):
        tab = self.tabs[algo]
        tab.text.delete(1.0, tk.END)
        for widget in tab.canvas_widgets:
            widget.get_tk_widget().destroy()
        tab.canvas_widgets.clear()

        if not self.processes_list:
            messagebox.showwarning("No Processes", "Add at least one process")
            return

        if algo == "FCFS":
            res = fcfs([Process(p.pid, p.burst_time, p.arrival_time, p.priority) for p in self.processes_list])
            seq = [p.pid for p in res for _ in range(p.burst_time)]
        elif algo == "SJF":
            res, seq = sjf_preemptive([Process(p.pid, p.burst_time, p.arrival_time, p.priority) for p in self.processes_list])
        elif algo == "Priority":
            res, seq = priority_preemptive([Process(p.pid, p.burst_time, p.arrival_time, p.priority) for p in self.processes_list])
        elif algo == "Round Robin":
            try:
                q = int(self.entries[4].get())
            except:
                messagebox.showerror("Error", "Enter valid quantum")
                return
            res, seq = round_robin([Process(p.pid, p.burst_time, p.arrival_time, p.priority) for p in self.processes_list], q)

        output = "PID\tCT\tTAT\tWT\tRT\n"
        total_tat = total_wt = total_rt = 0
        for p in res:
            output += f"{p.pid}\t{p.completion_time}\t{p.turnaround_time}\t{p.waiting_time}\t{p.response_time}\n"
            total_tat += p.turnaround_time
            total_wt += p.waiting_time
            total_rt += p.response_time
        tab.text.insert(tk.END, output)

        total_time = len(seq)
        idle_time = seq.count("Idle")
        cpu_util = ((total_time - idle_time) / total_time) * 100 if total_time > 0 else 0
        tab.cpu_label.config(text=f"CPU Utilization: {cpu_util:.2f}%")

        self.metrics[algo] = {
            'cpu': cpu_util,
            'tat': total_tat / len(res),
            'wt': total_wt / len(res),
            'rt': total_rt / len(res)
        }

    def compare_metrics(self):
        if not self.metrics:
            messagebox.showinfo("No Data", "Run at least one algorithm first.")
            return
        win = tk.Toplevel(self.root)
        win.title("Compare Metrics")
        win.geometry("600x400")

        fig, axs = plt.subplots(2, 2, figsize=(8, 6))
        fig.tight_layout(pad=4)

        algos = list(self.metrics.keys())
        cpu_vals = [self.metrics[a]['cpu'] for a in algos]
        tat_vals = [self.metrics[a]['tat'] for a in algos]
        wt_vals = [self.metrics[a]['wt'] for a in algos]
        rt_vals = [self.metrics[a]['rt'] for a in algos]

        axs[0, 0].bar(algos, cpu_vals, color='skyblue')
        axs[0, 0].set_title("CPU Utilization (%)")
        axs[0, 1].bar(algos, tat_vals, color='orange')
        axs[0, 1].set_title("Avg Turnaround Time")
        axs[1, 0].bar(algos, wt_vals, color='green')
        axs[1, 0].set_title("Avg Waiting Time")
        axs[1, 1].bar(algos, rt_vals, color='red')
        axs[1, 1].set_title("Avg Response Time")

        for ax in axs.flat:
            ax.set_ylabel("Value")
            ax.set_xticks(range(len(algos)))
            ax.set_xticklabels(algos)
            ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.7)

        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def recommend_best_algorithm(self):
        if not self.metrics:
            messagebox.showinfo("No Data", "Run at least one algorithm first.")
            return

        best_algo = min(self.metrics, key=lambda k: (self.metrics[k]['tat'] + self.metrics[k]['wt'] + self.metrics[k]['rt']) / (self.metrics[k]['cpu'] + 1e-6))
        best = self.metrics[best_algo]
        messagebox.showinfo("🏆 Best Algorithm Recommendation",
                            f"Best Algorithm: {best_algo}\n\n"
                            f"Avg TAT: {best['tat']:.2f}\n"
                            f"Avg WT: {best['wt']:.2f}\n"
                            f"Avg RT: {best['rt']:.2f}\n"
                            f"CPU Utilization: {best['cpu']:.2f}%")

# ---------- Run App ----------
if __name__ == "__main__":
    root = tk.Tk()
    app = SchedulerApp(root)
    root.mainloop()
