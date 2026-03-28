import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from scipy import signal
import threading

# Importar módulos del proyecto
from truePeakDetector import true_peak_detector, sample_peak, load_audio


COLORS = {
    'bg': '#1e1e1e',
    'bg_light': '#2d2d2d',
    'bg_lighter': '#3d3d3d',
    'accent': '#007AFF',
    'accent_hover': '#0a84ff',
    'green': '#30d158',
    'orange': '#ff9f0a',
    'red': '#ff453a',
    'text': '#ffffff',
    'text_secondary': '#98989d',
    'border': '#48484a'
}

FONTS = {
    'title': ('Segoe UI', 18, 'bold'),
    'section': ('Segoe UI', 13, 'bold'),
    'normal': ('Segoe UI', 11),
    'small': ('Segoe UI', 10)
}

class TruePeakGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("TRUE PEAK DETECTOR - ITU-R BS.1770-5")
        self.root.geometry("1500x900")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS['bg'])
        
        self.audio_data = None
        self.fs = 48000
        self.results = None
        self.analysis_running = False
        self.current_filename = None
        self.current_bitrate = None
        
        self.setup_styles()
        self.create_widgets()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('.', background=COLORS['bg'])
        style.configure('.', foreground=COLORS['text'])
        style.configure('.', font=FONTS['normal'])
        
        style.configure('TFrame', background=COLORS['bg'])
        style.configure('TLabel', background=COLORS['bg'], foreground=COLORS['text'])
        
        style.configure('Card.TFrame', background=COLORS['bg_light'])
        
        style.configure('Section.TLabel', font=FONTS['section'], foreground=COLORS['text'])
        
        style.configure('Accent.TButton', 
                       background=COLORS['accent'],
                       foreground='white',
                       font=('Segoe UI', 12, 'bold'),
                       borderwidth=0)
        style.map('Accent.TButton',
                 background=[('active', COLORS['accent_hover'])])
        
        style.configure('Secondary.TButton',
                       background=COLORS['bg_lighter'],
                       foreground=COLORS['text'],
                       font=FONTS['normal'],
                       borderwidth=0)
        style.map('Secondary.TButton',
                 background=[('active', COLORS['border'])])
    
    def create_widgets(self):
        title_frame = tk.Frame(self.root, bg=COLORS['bg_light'], padx=30, pady=10)
        title_frame.pack(fill=tk.X, pady=(10, 0))
        
        title_box = tk.Label(title_frame, text="TRUE PEAK DETECTOR", 
                            font=('Segoe UI', 22, 'bold'), bg=COLORS['accent'], fg='white',
                            padx=20, pady=8)
        title_box.pack()
        
        author = tk.Label(title_frame, text="by: Nicolas Vacca | ITU-R BS.1770-5", 
                        font=FONTS['small'], bg=COLORS['bg_light'], fg=COLORS['text_secondary'])
        author.pack(anchor='e', padx=20, pady=(5, 0))
        
        main_frame = tk.Frame(self.root, bg=COLORS['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        left_frame = tk.Frame(main_frame, bg=COLORS['bg'], width=400)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left_frame.pack_propagate(False)
        
        self.create_file_section(left_frame)
        self.create_test_section(left_frame)
        self.create_analysis_section(left_frame)
        self.create_results_section(left_frame)
        
        right_frame = tk.Frame(main_frame, bg=COLORS['bg'])
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.create_plot_section(right_frame)
    
    def create_section_frame(self, parent, title, color):
        frame = tk.Frame(parent, bg=COLORS['bg_light'], highlightthickness=1,
                         highlightbackground=COLORS['border'], highlightcolor=COLORS['border'])
        frame.pack(fill=tk.X, pady=(0, 12))
        
        title_label = tk.Label(frame, text=title, font=FONTS['section'],
                             bg=COLORS['bg_light'], fg=color)
        title_label.pack(anchor='w', padx=15, pady=(12, 8))
        
        content_frame = tk.Frame(frame, bg=COLORS['bg_light'])
        content_frame.pack(fill=tk.X, padx=15, pady=(0, 12))
        
        return content_frame
    
    def create_file_section(self, parent):
        frame = self.create_section_frame(parent, "Audio File", COLORS['accent'])
        
        btn = tk.Button(frame, text="Select Audio File", font=FONTS['normal'],
                       bg=COLORS['accent'], fg='white', activebackground=COLORS['accent_hover'],
                       activeforeground='white', borderwidth=0, padx=20, pady=8,
                       cursor='hand2', command=self.load_file)
        btn.pack(fill=tk.X, pady=(0, 10))
        
        self.file_path_var = tk.StringVar()
        entry = tk.Entry(frame, textvariable=self.file_path_var, font=FONTS['small'],
                        bg=COLORS['bg_lighter'], fg=COLORS['text'], readonlybackground=COLORS['bg_lighter'],
                        relief='flat', state='readonly', justify='center')
        entry.pack(fill=tk.X, pady=(0, 10))
        
        info_frame = tk.Frame(frame, bg=COLORS['bg_light'])
        info_frame.pack(fill=tk.X)
        
        self.sample_rate_var = tk.StringVar(value="48000")
        self.channels_var = tk.StringVar()
        self.duration_var = tk.StringVar()
        self.bitrate_var = tk.StringVar()
        
        for text, var, width in [("Rate", self.sample_rate_var, 8), ("Ch", self.channels_var, 4), ("Dur", self.duration_var, 8), ("Bit", self.bitrate_var, 8)]:
            tk.Label(info_frame, text=text, font=FONTS['small'], 
                    bg=COLORS['bg_light'], fg=COLORS['text_secondary']).pack(side=tk.LEFT)
            
            entry = tk.Entry(info_frame, textvariable=var, 
                           font=FONTS['small'], width=width,
                           bg=COLORS['bg'], fg=COLORS['text'], 
                           readonlybackground=COLORS['bg'], relief='flat', state='readonly')
            entry.pack(side=tk.LEFT, padx=(2, 12))
    
    def create_test_section(self, parent):
        frame = self.create_section_frame(parent, "Test Signal", COLORS['green'])
        
        row1 = tk.Frame(frame, bg=COLORS['bg_light'])
        row1.pack(fill=tk.X, pady=(0, 8))
        
        tk.Label(row1, text="Type:", font=FONTS['small'], bg=COLORS['bg_light'], 
                fg=COLORS['text_secondary']).pack(side=tk.LEFT)
        
        self.test_signal_var = tk.StringVar(value="Sine Wave")
        combo = ttk.Combobox(row1, textvariable=self.test_signal_var,
                            values=["Sine Wave", "Square Wave", "High Frequency", "Impulse", "White Noise"],
                            state='readonly', width=16, font=FONTS['small'])
        combo.pack(side=tk.LEFT, padx=(8, 0), fill=tk.X, expand=True)
        
        row2 = tk.Frame(frame, bg=COLORS['bg_light'])
        row2.pack(fill=tk.X, pady=(0, 8))
        
        tk.Label(row2, text="Freq:", font=FONTS['small'], bg=COLORS['bg_light'], 
                fg=COLORS['text_secondary']).pack(side=tk.LEFT)
        
        self.frequency_var = tk.StringVar(value="1000")
        entry = tk.Entry(row2, textvariable=self.frequency_var, font=FONTS['small'],
                        bg=COLORS['bg'], fg=COLORS['text'], relief='flat', width=12)
        entry.pack(side=tk.LEFT, padx=(8, 0))
        
        tk.Label(row2, text="Hz", font=FONTS['small'], bg=COLORS['bg_light'], 
                fg=COLORS['text_secondary']).pack(side=tk.LEFT, padx=(4, 0))
        
        btn = tk.Button(frame, text="Generate", font=FONTS['normal'],
                       bg=COLORS['green'], fg='white', activebackground='#2db850',
                       activeforeground='white', borderwidth=0, padx=20, pady=6,
                       cursor='hand2', command=self.generate_test_signal)
        btn.pack()
    
    def create_analysis_section(self, parent):
        frame = self.create_section_frame(parent, "Analysis", COLORS['orange'])
        
        row = tk.Frame(frame, bg=COLORS['bg_light'])
        row.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(row, text="Oversample:", font=FONTS['small'], bg=COLORS['bg_light'], 
                fg=COLORS['text_secondary']).pack(side=tk.LEFT)
        
        self.oversample_var = tk.StringVar(value="4x")
        combo = ttk.Combobox(row, textvariable=self.oversample_var,
                            values=["2x", "4x", "8x", "16x"], state='readonly', width=8, font=FONTS['small'])
        combo.pack(side=tk.LEFT, padx=(8, 0))
        
        self.progress = ttk.Progressbar(frame, mode='indeterminate', length=250)
        self.progress.pack(pady=(0, 10))
        
        btn_frame = tk.Frame(frame, bg=COLORS['bg_light'])
        btn_frame.pack()
        
        self.analyze_btn = tk.Button(btn_frame, text="ANALYZE", font=FONTS['normal'],
                                    bg=COLORS['orange'], fg='white', activebackground='#e68a00',
                                    activeforeground='white', borderwidth=0, padx=25, pady=8,
                                    cursor='hand2', command=self.start_analysis)
        self.analyze_btn.pack(side=tk.LEFT, padx=5)
        
        btn2 = tk.Button(btn_frame, text="Export", font=FONTS['normal'],
                        bg=COLORS['bg_lighter'], fg=COLORS['text'], activebackground=COLORS['border'],
                        activeforeground=COLORS['text'], borderwidth=0, padx=15, pady=8,
                        cursor='hand2', command=self.export_results)
        btn2.pack(side=tk.LEFT, padx=5)
        
        btn3 = tk.Button(btn_frame, text="Clear", font=FONTS['normal'],
                        bg=COLORS['bg_lighter'], fg=COLORS['text'], activebackground=COLORS['border'],
                        activeforeground=COLORS['text'], borderwidth=0, padx=15, pady=8,
                        cursor='hand2', command=self.clear)
        btn3.pack(side=tk.LEFT, padx=5)
        
        btn4 = tk.Button(btn_frame, text="Exit", font=FONTS['normal'],
                        bg=COLORS['red'], fg='white', activebackground='#cc3333',
                        activeforeground='white', borderwidth=0, padx=15, pady=8,
                        cursor='hand2', command=self.root.quit)
        btn4.pack(side=tk.LEFT, padx=5)
    
    def create_results_section(self, parent):
        frame = self.create_section_frame(parent, "Results", COLORS['red'])
        
        self.sample_peak_var = tk.StringVar()
        self.sample_peak_db_var = tk.StringVar()
        self.true_peak_var = tk.StringVar()
        self.true_peak_db_var = tk.StringVar()
        self.true_peak_time_var = tk.StringVar()
        
        results = [
            ("Sample Peak", self.sample_peak_var, self.sample_peak_db_var),
            ("True Peak", self.true_peak_var, self.true_peak_db_var),
            ("Peak Time", self.true_peak_time_var, None)
        ]
        
        for label, var, db_var in results:
            row = tk.Frame(frame, bg=COLORS['bg_light'])
            row.pack(fill=tk.X, pady=3)
            
            tk.Label(row, text=label + ":", font=FONTS['small'], bg=COLORS['bg_light'], 
                    fg=COLORS['text_secondary'], width=12, anchor='w').pack(side=tk.LEFT)
            
            entry = tk.Entry(row, textvariable=var, font=FONTS['small'],
                            bg=COLORS['bg'], fg=COLORS['text'], 
                            readonlybackground=COLORS['bg'], relief='flat',
                            width=15)
            entry.pack(side=tk.LEFT, padx=(0, 5))
            
            if db_var:
                entry_db = tk.Entry(row, textvariable=db_var, font=FONTS['small'],
                                   bg=COLORS['bg'], fg=COLORS['text_secondary'], 
                                   readonlybackground=COLORS['bg'], relief='flat',
                                   width=10)
                entry_db.pack(side=tk.LEFT)
    
    def create_plot_section(self, parent):
        frame = tk.Frame(parent, bg=COLORS['bg_light'], highlightthickness=1,
                        highlightbackground=COLORS['border'], highlightcolor=COLORS['border'])
        frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = tk.Label(frame, text="Waveform", font=FONTS['section'],
                              bg=COLORS['bg_light'], fg=COLORS['text'])
        title_label.pack(anchor='nw', padx=15, pady=(12, 0))
        
        self.figure = plt.figure(figsize=(8, 4), facecolor=COLORS['bg_light'])
        self.ax1 = self.figure.add_subplot(111)
        self.figure.patch.set_facecolor(COLORS['bg_light'])
        
        self.canvas = FigureCanvasTkAgg(self.figure, frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.ax1.set_facecolor(COLORS['bg_light'])
        self.ax1.set_title('Waveform', color=COLORS['text'], fontsize=12)
        self.ax1.set_xlabel('Time (m:s)', color=COLORS['text_secondary'])
        self.ax1.set_ylabel('Amplitude', color=COLORS['text_secondary'])
        self.ax1.tick_params(colors=COLORS['text_secondary'])
        for spine in self.ax1.spines.values():
            spine.set_color(COLORS['border'])
        self.ax1.grid(True, alpha=0.2, color=COLORS['border'])
        self.ax1.spines['top'].set_visible(False)
        self.ax1.spines['right'].set_visible(False)
    
    def load_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Audio Files", "*.wav *.mp3 *.flac")])
        if not filepath:
            return
        
        try:
            result = load_audio(filepath)
            if isinstance(result, tuple) and len(result) == 3:
                self.audio_data, self.fs, bit_depth = result
            else:
                self.audio_data, self.fs = result
                bit_depth = 16
            
            filename = filepath.split('/')[-1] if '/' in filepath else filepath.split('\\')[-1]
            self.current_filename = filename
            self.file_path_var.set(filename)
            self.sample_rate_var.set(str(self.fs))
            channels = self.audio_data.shape[-1] if self.audio_data.ndim > 1 else 1
            self.channels_var.set(str(channels))
            duration = len(self.audio_data) / self.fs
            self.duration_var.set(f"{duration:.2f}s")
            bitrate = self.fs * channels * bit_depth
            self.current_bitrate = f"{bitrate//1000}kbps"
            self.bitrate_var.set(self.current_bitrate)
            messagebox.showinfo("Success", "File loaded successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Error loading file: {e}")
    
    def generate_test_signal(self):
        test_type = self.test_signal_var.get()
        try:
            fs = int(self.sample_rate_var.get()) if self.sample_rate_var.get() else 48000
        except:
            fs = 48000
        
        duration = 0.1
        t = np.linspace(0, duration, int(fs * duration), endpoint=False)
        
        if test_type == "Sine Wave":
            freq = float(self.frequency_var.get())
            x = np.sin(2 * np.pi * freq * t)
            name = f"Sine {freq} Hz"
        elif test_type == "Square Wave":
            freq = float(self.frequency_var.get())
            x = np.sign(np.sin(2 * np.pi * freq * t))
            name = f"Square {freq} Hz"
        elif test_type == "High Frequency":
            x = np.sin(2 * np.pi * 17000 * t)
            name = "High Freq (17 kHz)"
        elif test_type == "Impulse":
            x = np.zeros_like(t)
            x[10] = 1.0
            name = "Impulse"
        elif test_type == "White Noise":
            x = np.random.rand(len(t)) * 2 - 1
            name = "White Noise"
        else:
            x = np.sin(2 * np.pi * 1000 * t)
            name = "Sine 1 kHz"
        
        self.audio_data = x
        self.fs = fs
        self.file_path_var.set(f"Generated: {name}")
        self.channels_var.set("1")
        self.duration_var.set(f"{duration:.2f}s")
        
        self.plot_waveform(x, fs, name)
        
        messagebox.showinfo("Success", f"Test signal generated: {name}")
    
    def start_analysis(self):
        if self.audio_data is None:
            messagebox.showerror("Error", "Please load an audio file or generate a test signal first.")
            return
        
        if self.analysis_running:
            return
        
        self.analysis_running = True
        self.analyze_btn.config(state='disabled', bg=COLORS['bg_lighter'])
        self.progress.start(10)
        
        thread = threading.Thread(target=self.analyze)
        thread.start()
    
    def analyze(self):
        try:
            oversample_str = self.oversample_var.get()
            oversample_factor = int(oversample_str.replace('x', ''))
            
            sp = sample_peak(self.audio_data)
            tp, tp_idx, tp_time = true_peak_detector(self.audio_data, self.fs, oversample_factor)
            
            sp_db = 20 * np.log10(sp) if sp > 0 else -np.inf
            tp_db = 20 * np.log10(tp) if tp > 0 else -np.inf
            diff_db = tp_db - sp_db
            
            self.root.after(0, self.update_results, sp, sp_db, tp, tp_db, tp_time, tp_idx)
            self.root.after(0, self.plot_waveform, self.audio_data, self.fs, "Audio Waveform", tp_time)
            
        except Exception as e:
            self.root.after(0, messagebox.showerror, "Error", f"Error analyzing: {e}")
        
        finally:
            self.root.after(0, self.finish_analysis)
    
    def update_results(self, sp, sp_db, tp, tp_db, tp_time, tp_idx):
        self.sample_peak_var.set(f"{sp:.4f}")
        self.sample_peak_db_var.set(f"{sp_db:.2f} dB")
        self.true_peak_var.set(f"{tp:.4f}")
        self.true_peak_db_var.set(f"{tp_db:.2f} dB")
        self.true_peak_time_var.set(f"{tp_time:.6f} s")
        
        self.results = {
            'sample_peak': sp,
            'true_peak': tp,
            'sample_peak_db': sp_db,
            'true_peak_db': tp_db,
            'true_peak_time': tp_time,
            'true_peak_idx': tp_idx
        }
    
    def finish_analysis(self):
        self.analysis_running = False
        self.analyze_btn.config(state='normal', bg=COLORS['orange'])
        self.progress.stop()
    
    def plot_waveform(self, x, fs, title, peak_time=None):
        self.ax1.clear()
        
        max_points = 50000
        duration = len(x) / fs
        
        if len(x) > max_points:
            x_plot = signal.resample(x, max_points)
            t = np.linspace(0, duration, max_points)
        else:
            t = np.linspace(0, duration, len(x))
            x_plot = x
        
        self.ax1.plot(t, x_plot, color='#007AFF', linewidth=0.5)
        
        if peak_time is not None and 0 <= peak_time <= duration:
            self.ax1.axvline(x=peak_time, color='#ff453a', linewidth=1.5, linestyle='--', label='True Peak')
            self.ax1.legend(loc='upper right', fontsize=8, facecolor=COLORS['bg_light'], labelcolor=COLORS['text'])
        
        self.ax1.set_title(title, color=COLORS['text'], fontsize=12)
        self.ax1.set_xlabel('Time (m:s)', color=COLORS['text_secondary'])
        self.ax1.set_ylabel('Amplitude', color=COLORS['text_secondary'])
        self.ax1.set_facecolor(COLORS['bg_light'])
        self.ax1.tick_params(colors=COLORS['text_secondary'])
        for spine in self.ax1.spines.values():
            spine.set_color(COLORS['border'])
        self.ax1.grid(True, alpha=0.2, color=COLORS['border'])
        self.ax1.spines['top'].set_visible(False)
        self.ax1.spines['right'].set_visible(False)
        
        ticks = self.ax1.get_xticks()
        ticks = ticks[(ticks >= 0) & (ticks <= duration)]
        labels = [f"{int(t//60)}:{int(t%60):02d}" for t in ticks]
        self.ax1.set_xticks(ticks)
        self.ax1.set_xticklabels(labels)
        
        self.canvas.draw()
    
    def export_results(self):
        if self.results is None:
            messagebox.showerror("Error", "No results to export. Run analysis first.")
            return
        
        default_name = "analysis.txt"
        if self.current_filename:
            base_name = self.current_filename.rsplit('.', 1)[0]
            default_name = f"{base_name}_analysis.txt"
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")],
            initialfile=default_name
        )
        if not filepath:
            return
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("=" * 50 + "\n")
                f.write("       TRUE PEAK DETECTOR - ITU-R BS.1770-5\n")
                f.write("=" * 50 + "\n\n")
                
                f.write("FILE INFORMATION\n")
                f.write("-" * 30 + "\n")
                f.write(f"Filename:     {self.current_filename or 'N/A'}\n")
                f.write(f"Sample Rate:  {self.sample_rate_var.get()} Hz\n")
                f.write(f"Channels:     {self.channels_var.get()}\n")
                f.write(f"Duration:     {self.duration_var.get()}\n")
                f.write(f"Bitrate:      {self.current_bitrate or 'N/A'}\n\n")
                
                f.write("TRUE PEAK METRICS (ITU-R BS.1770-5)\n")
                f.write("-" * 35 + "\n")
                f.write(f"Maximum True Peak (dBTP):  {self.results['true_peak_db']:.2f} dBTP\n")
                f.write(f"Maximum True Peak:         {self.results['true_peak']:.6f}\n")
                f.write(f"Peak Location:            {self.results['true_peak_time']:.3f} s ({int(self.results['true_peak_time']*1000)} ms)\n\n")
                
                f.write("SAMPLE PEAK METRICS\n")
                f.write("-" * 35 + "\n")
                f.write(f"Sample Peak:              {self.results['sample_peak']:.6f}\n")
                f.write(f"Sample Peak:             {self.results['sample_peak_db']:.2f} dB\n")
                
                f.write("\n" + "=" * 50 + "\n")
                f.write("Generated by TRUE PEAK DETECTOR\n")
                f.write("ITU-R BS.1770-5\n")
            messagebox.showinfo("Success", "Results exported successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting: {e}")
    
    def clear(self):
        self.audio_data = None
        self.results = None
        
        self.file_path_var.set("")
        self.sample_rate_var.set("48000")
        self.channels_var.set("")
        self.duration_var.set("")
        self.sample_peak_var.set("")
        self.sample_peak_db_var.set("")
        self.true_peak_var.set("")
        self.true_peak_db_var.set("")
        self.true_peak_time_var.set("")
        
        self.ax1.clear()
        self.ax1.set_facecolor(COLORS['bg_light'])
        self.ax1.set_title('Waveform', color=COLORS['text'], fontsize=12)
        self.ax1.set_xlabel('Time (m:s)', color=COLORS['text_secondary'])
        self.ax1.set_ylabel('Amplitude', color=COLORS['text_secondary'])
        self.ax1.tick_params(colors=COLORS['text_secondary'])
        for spine in self.ax1.spines.values():
            spine.set_color(COLORS['border'])
        self.ax1.grid(True, alpha=0.2, color=COLORS['border'])
        
        self.canvas.draw()


def main():
    root = tk.Tk()
    
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    
    app = TruePeakGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
