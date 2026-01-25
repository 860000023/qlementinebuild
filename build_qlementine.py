import os
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, ttk, messagebox

class BuildApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Qlementine Build Tool (VS 2026)")
        self.root.geometry("800x650")

        # --- Variables ---
        self.qt_debug_path = tk.StringVar(value=r"G:\LYSDK\qt6.92\debug")
        self.qt_release_path = tk.StringVar(value=r"G:\LYSDK\qt6.92\release")
        
        # Hardcoded paths
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.src_dir = os.path.join(self.base_dir, "qlementine-dev")
        self.build_dir = os.path.join(self.base_dir, "build")
        self.install_dir = os.path.join(self.base_dir, "install_qlementine")
        
        # Hardcoded VS Path (VS 2026)
        self.vcvarsall_path = r"C:\Program Files\Microsoft Visual Studio\18\Insiders\VC\Auxiliary\Build\vcvarsall.bat"
        self.generator = "Visual Studio 18 2026"
        
        self.build_debug = True
        self.build_release = True

        self._create_widgets()

    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Paths Section ---
        paths_frame = ttk.LabelFrame(main_frame, text="Configurations", padding="10")
        paths_frame.pack(fill=tk.X, pady=5)

        self._add_path_row(paths_frame, "Qt Debug Path:", self.qt_debug_path, 0)
        self._add_path_row(paths_frame, "Qt Release Path:", self.qt_release_path, 1)
        
        # Display other paths as read-only labels for information
        ttk.Label(paths_frame, text="Source Dir:").grid(row=1, column=0, sticky=tk.W)
        ttk.Label(paths_frame, text=self.src_dir, foreground="gray").grid(row=1, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(paths_frame, text="Install Dir:").grid(row=2, column=0, sticky=tk.W)
        ttk.Label(paths_frame, text=self.install_dir, foreground="gray").grid(row=2, column=1, sticky=tk.W, padx=5)

        # --- Console Section ---
        console_frame = ttk.LabelFrame(main_frame, text="Build Log", padding="10")
        console_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_text = tk.Text(console_frame, height=15, state=tk.DISABLED, wrap=tk.WORD, font=("Consolas", 9))
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(console_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.configure(yscrollcommand=scrollbar.set)

        # --- Footer ---
        footer_frame = ttk.Frame(main_frame)
        footer_frame.pack(fill=tk.X, pady=10)

        self.build_btn = ttk.Button(footer_frame, text="Start Build & Install", command=self.start_build_thread)
        self.build_btn.pack(side=tk.RIGHT)

    def _add_path_row(self, parent, label_text, var, row):
        ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky=tk.W)
        ttk.Entry(parent, textvariable=var, width=65).grid(row=row, column=1, padx=5, pady=2)
        ttk.Button(parent, text="Browse...", command=lambda: self._browse_dir(var) if "vcvarsall" not in label_text.lower() else self._browse_file(var)).grid(row=row, column=2)

    def _browse_dir(self, var):
        directory = filedialog.askdirectory()
        if directory:
            var.set(os.path.abspath(directory))

    def _browse_file(self, var):
        file_path = filedialog.askopenfilename(filetypes=[("Batch Files", "*.bat"), ("All Files", "*.*")])
        if file_path:
            var.set(os.path.abspath(file_path))

    def log(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def start_build_thread(self):
        self.build_btn.config(state=tk.DISABLED)
        thread = threading.Thread(target=self.run_build)
        thread.start()

    def run_build(self):
        try:
            # 1. Validation
            src_path = self.src_dir
            ins_path = self.install_dir
            vs_path = self.vcvarsall_path

            if not os.path.exists(vs_path):
                self.log(f"[ERROR] vcvarsall.bat not found at: {vs_path}")
                return

            # 2. Build Loop (Configure -> Build -> Install for each config)
            configs = []
            if self.build_debug: configs.append("Debug")
            if self.build_release: configs.append("Release")

            for config in configs:
                self.log(f"--- Processing {config} ---")
                
                # Determine Qt Path and Build Directory based on config
                current_qt_path = ""
                current_bld_dir = ""
                
                if config == "Debug":
                   current_qt_path = self.qt_debug_path.get()
                   current_bld_dir = os.path.join(self.build_dir, "debug")
                else:
                   current_qt_path = self.qt_release_path.get()
                   current_bld_dir = os.path.join(self.build_dir, "release")
                
                # Create config-specific build directory
                os.makedirs(current_bld_dir, exist_ok=True)

                # --- Configure CMake ---
                self.log(f"--- Configuring CMake for {config} ---")
                self.log(f"Using Qt: {current_qt_path}")
                
                # Use /MT or /MTd for static runtime
                # Note: This logic might need adjustment if users want mixed runtimes, 
                # but generally Debug uses Debug runtime and Release uses Release runtime.
                # The generator expression works for multi-config generators, 
                # but here we are configuring specifically for one config effectively if we split the dirs.
                # However, with VS generator, it's still a multi-config generator.
                # But since we are pointing to SPECIFIC Qt builds (likely one-config per Qt SDK),
                # we should be careful. 
                
                # Actually, standard VS generator IS multi-config. 
                # But if we want to change CMAKE_PREFIX_PATH between configs, we MUST re-configure.
                # So we simply treat each pass as a fresh configuration in a fresh directory.
                
                msvc_runtime = "MultiThreadedDebug" if config == "Debug" else "MultiThreaded"

                cmake_args = [
                    f'cmake -B "{current_bld_dir}"',
                    f'-S "{src_path}"',
                    f'-G "{self.generator}"',
                    f'-DCMAKE_PREFIX_PATH="{current_qt_path}"',
                    f'-DCMAKE_INSTALL_PREFIX="{os.path.join(ins_path, config.lower())}"',
                    f'-DCMAKE_MSVC_RUNTIME_LIBRARY="{msvc_runtime}"',
                    f'-DCMAKE_POLICY_DEFAULT_CMP0091=NEW',
                    f'-DCMAKE_EXE_LINKER_FLAGS_RELEASE="/DEBUG /OPT:REF /OPT:ICF"',
                    f'-DCMAKE_SHARED_LINKER_FLAGS_RELEASE="/DEBUG /OPT:REF /OPT:ICF"',
                ]
                
                full_config_cmd = f'"{vs_path}" amd64 && ' + " ".join(cmake_args)
                self._run_cmd(full_config_cmd, current_bld_dir)

                # --- Build ---
                self.log(f"--- Building {config} ---")
                build_cmd = f'"{vs_path}" amd64 && cmake --build "{current_bld_dir}" --config {config} --parallel'
                self._run_cmd(build_cmd, current_bld_dir)

                # --- Install ---
                self.log(f"--- Installing {config} ---")
                install_cmd = f'"{vs_path}" amd64 && cmake --install "{current_bld_dir}" --config {config}'
                self._run_cmd(install_cmd, current_bld_dir)

            self.log("\n✅ All tasks completed successfully!")
            self.log(f"Clean output available at: {ins_path}")
            messagebox.showinfo("Success", f"Build and Install completed!\nOutput: {ins_path}")

        except Exception as e:
            self.log(f"\n[CRITICAL ERROR] {str(e)}")
            messagebox.showerror("Error", f"An error occurred during build:\n{str(e)}")
        finally:
            self.build_btn.config(state=tk.NORMAL)

    def _run_cmd(self, command, cwd):
        self.log(f"Executing: {command}\n")
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            shell=True,
            cwd=cwd,
            text=True,
            bufsize=1,
            encoding='utf-8', # Try UTF-8 first
            errors='replace'   # Replace invalid characters instead of crashing
        )

        try:
            for line in process.stdout:
                self.log(line.strip())
        except Exception as e:
            self.log(f"[Warning] Log decoding error: {e}")
        
        process.wait()
        if process.returncode != 0:
            raise Exception(f"Command failed with exit code {process.returncode}")

if __name__ == "__main__":
    root = tk.Tk()
    app = BuildApp(root)
    root.mainloop()
