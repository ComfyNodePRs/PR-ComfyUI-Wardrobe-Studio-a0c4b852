#!/usr/bin/env python3
"""
ComfyUI-Wardrobe-Studio — Standalone Desktop Preview Generator GUI (English).

Connects to your running ComfyUI instance, auto-detects installed checkpoints/UNETs/CLIPs/VAEs/LoRAs,
and lets you generate missing 320x320 WebP card thumbnails in one click using any modern preset
(Flux 3, Qwen-Image 2.1, Qwen-Image 2.1 Turbo, MOSS-Image, Ideogram 4.6, Krea-2, SDXL, SDXL Turbo/Lightning, or Custom API Workflow JSON).

Usage:
    python tools/preview_generator_gui.py
"""

from __future__ import annotations

import json
import os
import queue
import sys
import threading
import time
import tkinter as tk
import urllib.request
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any, Dict, List, Set

from PIL import Image, ImageTk

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT.parent))

# Support running directly from repo root or tools/
sys.path.insert(0, str(REPO_ROOT))
import catalog as cat  # noqa: E402
import thumb_generator as tg  # noqa: E402

BG = "#12151c"
CARD = "#191d27"
CARD_ALT = "#202634"
BORDER = "#2c3344"
FG = "#e8ecf4"
MUTED = "#8d97ab"
ACCENT = "#ec4899"
ACCENT_HOVER = "#db2777"
GREEN = "#22c55e"
RED = "#ef4444"


class PreviewGeneratorGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("ComfyUI Wardrobe Studio — WebP Preview Generator")
        self.geometry("1020x740")
        self.minsize(880, 620)
        self.configure(bg=BG)

        self._stop_event = threading.Event()
        self._worker: threading.Thread | None = None
        self._ui_queue: queue.Queue = queue.Queue()
        self._selected_files: Set[str] = set()
        self._file_stats: List[Dict[str, Any]] = []
        self._preview_photo: ImageTk.PhotoImage | None = None
        self._installed_models: Dict[str, List[str]] = {"checkpoints": [], "unets": [], "clips": [], "vaes": [], "loras": []}

        self._setup_styles()
        self._build_ui()
        self.refresh_catalog(auto_select_missing=True)
        self.connect_comfy_async()
        self.after(120, self._drain_queue)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_styles(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(".", background=BG, foreground=FG, fieldbackground=CARD, font=("Segoe UI", 9))
        style.configure("Treeview", background=CARD, foreground=FG, fieldbackground=CARD, borderwidth=0, rowheight=26)
        style.configure("Treeview.Heading", background=CARD_ALT, foreground=MUTED, borderwidth=0, font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#351d32")], foreground=[("selected", "#ffffff")])
        style.configure("TCombobox", fieldbackground=CARD_ALT, background=CARD_ALT, foreground=FG, arrowcolor=FG)
        style.configure("Pink.Horizontal.TProgressbar", troughcolor=CARD_ALT, background=ACCENT, borderwidth=0, thickness=10)

    def _mk_btn(self, parent, text, cmd, bg=CARD_ALT, fg=FG, font=("Segoe UI", 9), padx=10, pady=4, state="normal"):
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg=fg,
            activebackground=ACCENT_HOVER if bg == ACCENT else "#30384b",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=font,
            padx=padx,
            pady=pady,
            state=state,
        )

    def _build_ui(self) -> None:
        hdr = tk.Frame(self, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        hdr.pack(fill="x", padx=12, pady=(12, 8))

        left_h = tk.Frame(hdr, bg=CARD)
        left_h.pack(side="left", padx=14, pady=10)
        tk.Label(left_h, text="ComfyUI Wardrobe Studio — WebP Preview Generator", bg=CARD, fg=FG, font=("Segoe UI", 13, "bold")).pack(anchor="w")
        self.lbl_summary = tk.Label(left_h, text="Scanning wardrobe catalog...", bg=CARD, fg=MUTED)
        self.lbl_summary.pack(anchor="w", pady=(2, 0))

        right_h = tk.Frame(hdr, bg=CARD)
        right_h.pack(side="right", padx=14, pady=10)
        self.lbl_conn = tk.Label(right_h, text="● Checking ComfyUI...", bg=CARD, fg=MUTED, font=("Segoe UI", 9, "bold"))
        self.lbl_conn.pack(side="left", padx=(0, 8))
        self._mk_btn(right_h, "Connect", self.connect_comfy_async).pack(side="left", padx=3)
        self._mk_btn(right_h, "Open thumbs/", self.open_thumbs_folder).pack(side="left", padx=3)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=12, pady=4)

        left_col = tk.Frame(body, bg=BG)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))

        cat_bar = tk.Frame(left_col, bg=BG)
        cat_bar.pack(fill="x", pady=(0, 6))
        tk.Label(cat_bar, text="Wardrobe Categories (.txt)", bg=BG, fg=FG, font=("Segoe UI", 10, "bold")).pack(side="left")
        self._mk_btn(cat_bar, "↻ Reload", lambda: self.refresh_catalog(False)).pack(side="right", padx=2)
        self._mk_btn(cat_bar, "None", self.select_none).pack(side="right", padx=2)
        self._mk_btn(cat_bar, "Missing Only", self.select_missing_only).pack(side="right", padx=2)
        self._mk_btn(cat_bar, "Select All", self.select_all).pack(side="right", padx=2)

        tree_wrap = tk.Frame(left_col, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        tree_wrap.pack(fill="both", expand=True)

        cols = ("chk", "cat", "total", "ready", "miss")
        self.tree = ttk.Treeview(tree_wrap, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("chk", text="✓")
        self.tree.heading("cat", text="Category")
        self.tree.heading("total", text="Total")
        self.tree.heading("ready", text="Ready")
        self.tree.heading("miss", text="Missing")
        self.tree.column("chk", width=36, anchor="center", stretch=False)
        self.tree.column("cat", width=280, anchor="w")
        self.tree.column("total", width=62, anchor="center", stretch=False)
        self.tree.column("ready", width=66, anchor="center", stretch=False)
        self.tree.column("miss", width=66, anchor="center", stretch=False)

        sb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<Button-1>", self._on_tree_click)

        # Settings card
        cfg = tk.Frame(left_col, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        cfg.pack(fill="x", pady=(8, 0))

        r1 = tk.Frame(cfg, bg=CARD)
        r1.pack(fill="x", padx=10, pady=(8, 4))
        tk.Label(r1, text="Preset:", bg=CARD, fg=MUTED).pack(side="left")
        self.preset_ids = list(tg.GENERATOR_PRESETS.keys())
        self.preset_names = [tg.GENERATOR_PRESETS[k]["name"] for k in self.preset_ids]
        self.var_preset_name = tk.StringVar(value=self.preset_names[0])
        cb_p = ttk.Combobox(r1, textvariable=self.var_preset_name, values=self.preset_names, width=38, state="readonly")
        cb_p.pack(side="left", padx=(6, 12))
        cb_p.bind("<<ComboboxSelected>>", self._on_preset_change)

        tk.Label(r1, text="ComfyUI URL:", bg=CARD, fg=MUTED).pack(side="left")
        self.var_url = tk.StringVar(value="http://127.0.0.1:8000")
        tk.Entry(r1, textvariable=self.var_url, bg=CARD_ALT, fg=FG, insertbackground=FG, relief="flat", width=22).pack(
            side="left", padx=(6, 0), ipady=3
        )

        # Dynamic model row
        self.model_row = tk.Frame(cfg, bg=CARD)
        self.model_row.pack(fill="x", padx=10, pady=4)
        self.var_ckpt = tk.StringVar()
        self.var_unet = tk.StringVar()
        self.var_clip = tk.StringVar()
        self.var_vae = tk.StringVar()
        self.var_lora = tk.StringVar()
        self.var_custom_json = tk.StringVar()

        r3 = tk.Frame(cfg, bg=CARD)
        r3.pack(fill="x", padx=10, pady=4)
        tk.Label(r3, text="Size:", bg=CARD, fg=MUTED).pack(side="left")
        self.var_size = tk.IntVar(value=768)
        tk.Spinbox(r3, from_=256, to=1536, increment=64, textvariable=self.var_size, width=6, bg=CARD_ALT, fg=FG, relief="flat").pack(side="left", padx=(4, 10))
        tk.Label(r3, text="Steps:", bg=CARD, fg=MUTED).pack(side="left")
        self.var_steps = tk.IntVar(value=20)
        tk.Spinbox(r3, from_=1, to=60, textvariable=self.var_steps, width=4, bg=CARD_ALT, fg=FG, relief="flat").pack(side="left", padx=(4, 10))
        tk.Label(r3, text="CFG:", bg=CARD, fg=MUTED).pack(side="left")
        self.var_cfg = tk.DoubleVar(value=6.5)
        tk.Spinbox(r3, from_=1.0, to=15.0, increment=0.5, textvariable=self.var_cfg, width=5, bg=CARD_ALT, fg=FG, relief="flat").pack(side="left", padx=(4, 10))
        tk.Label(r3, text="Limit (0=all):", bg=CARD, fg=MUTED).pack(side="left")
        self.var_limit = tk.IntVar(value=0)
        sp_lim = tk.Spinbox(r3, from_=0, to=5000, increment=10, textvariable=self.var_limit, command=self._update_run_label, width=6, bg=CARD_ALT, fg=FG, relief="flat")
        sp_lim.pack(side="left", padx=(4, 0))
        sp_lim.bind("<KeyRelease>", lambda _e: self._update_run_label())

        r4 = tk.Frame(cfg, bg=CARD)
        r4.pack(fill="x", padx=10, pady=(4, 8))
        self.var_force = tk.BooleanVar(value=False)
        tk.Checkbutton(
            r4,
            text="Force regenerate existing WebP files",
            variable=self.var_force,
            command=self._update_run_label,
            bg=CARD,
            fg=FG,
            selectcolor=CARD_ALT,
            activebackground=CARD,
            activeforeground=FG,
        ).pack(side="left", padx=(0, 14))
        self.var_keep_raw = tk.BooleanVar(value=False)
        tk.Checkbutton(
            r4,
            text="Keep raw PNGs",
            variable=self.var_keep_raw,
            bg=CARD,
            fg=MUTED,
            selectcolor=CARD_ALT,
            activebackground=CARD,
            activeforeground=FG,
        ).pack(side="left")

        self._render_model_fields()

        # Right column: live preview + log
        right_col = tk.Frame(body, bg=BG, width=300)
        right_col.pack(side="right", fill="y")
        right_col.pack_propagate(False)

        prev_card = tk.Frame(right_col, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        prev_card.pack(fill="x")
        tk.Label(prev_card, text="Latest Generated Preview", bg=CARD, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=10, pady=(8, 4))
        self.prev_box = tk.Label(prev_card, text="Generated WebP\ncard will appear here", bg="#0e1016", fg=MUTED, width=30, height=14)
        self.prev_box.pack(padx=10, pady=(0, 6))
        self.lbl_prev_name = tk.Label(prev_card, text="—", bg=CARD, fg=FG, wraplength=272, justify="center", font=("Segoe UI", 9, "bold"))
        self.lbl_prev_name.pack(padx=10, pady=(0, 8))

        log_card = tk.Frame(right_col, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        log_card.pack(fill="both", expand=True, pady=(8, 0))
        tk.Label(log_card, text="Log", bg=CARD, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=10, pady=(6, 2))
        self.txt_log = tk.Text(log_card, bg="#0d0f14", fg="#b9c3d6", relief="flat", font=("Consolas", 8), wrap="word", state="disabled", height=10)
        self.txt_log.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Footer
        ftr = tk.Frame(self, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        ftr.pack(fill="x", padx=12, pady=(8, 12))
        prog_col = tk.Frame(ftr, bg=CARD)
        prog_col.pack(side="left", fill="x", expand=True, padx=12, pady=10)
        self.lbl_prog = tk.Label(prog_col, text="Ready", bg=CARD, fg=FG, font=("Segoe UI", 9, "bold"))
        self.lbl_prog.pack(anchor="w")
        self.pbar = ttk.Progressbar(prog_col, style="Pink.Horizontal.TProgressbar", mode="determinate")
        self.pbar.pack(fill="x", pady=(5, 0))

        btn_col = tk.Frame(ftr, bg=CARD)
        btn_col.pack(side="right", padx=12, pady=10)
        self.btn_stop = self._mk_btn(btn_col, "⏹ Stop", self.stop_generation, bg="#5c1f2b", fg="#fecdd3", state="disabled")
        self.btn_stop.pack(side="right", padx=(6, 0))
        self.btn_start = self._mk_btn(btn_col, "▶ Generate Previews", self.start_generation, bg=ACCENT, fg="#ffffff", font=("Segoe UI", 10, "bold"), padx=16, pady=7)
        self.btn_start.pack(side="right")

    def _current_preset_id(self) -> str:
        name = self.var_preset_name.get()
        for pid, meta in tg.GENERATOR_PRESETS.items():
            if meta["name"] == name:
                return pid
        return "sdxl"

    def _render_model_fields(self) -> None:
        for w in self.model_row.winfo_children():
            w.destroy()
        pid = self._current_preset_id()
        fields = tg.GENERATOR_PRESETS[pid]["fields"]
        m = self._installed_models

        if "checkpoint" in fields:
            tk.Label(self.model_row, text="Checkpoint:", bg=CARD, fg=MUTED).pack(side="left")
            ttk.Combobox(self.model_row, textvariable=self.var_ckpt, values=m["checkpoints"], width=54).pack(side="left", padx=6, fill="x", expand=True)
        elif "custom_workflow_path" in fields:
            tk.Label(self.model_row, text="Workflow JSON:", bg=CARD, fg=MUTED).pack(side="left")
            tk.Entry(self.model_row, textvariable=self.var_custom_json, bg=CARD_ALT, fg=FG, insertbackground=FG, relief="flat").pack(side="left", padx=6, fill="x", expand=True, ipady=3)
            self._mk_btn(self.model_row, "Browse...", self._browse_json).pack(side="left")
        else:
            if "unet" in fields:
                tk.Label(self.model_row, text="UNET:", bg=CARD, fg=MUTED).pack(side="left")
                ttk.Combobox(self.model_row, textvariable=self.var_unet, values=m["unets"], width=22).pack(side="left", padx=(4, 8))
            if "clip" in fields:
                tk.Label(self.model_row, text="CLIP:", bg=CARD, fg=MUTED).pack(side="left")
                ttk.Combobox(self.model_row, textvariable=self.var_clip, values=m["clips"], width=20).pack(side="left", padx=(4, 8))
            if "vae" in fields:
                tk.Label(self.model_row, text="VAE:", bg=CARD, fg=MUTED).pack(side="left")
                ttk.Combobox(self.model_row, textvariable=self.var_vae, values=m["vaes"], width=16).pack(side="left", padx=(4, 8))
            if "lora" in fields:
                tk.Label(self.model_row, text="LoRA:", bg=CARD, fg=MUTED).pack(side="left")
                ttk.Combobox(self.model_row, textvariable=self.var_lora, values=[""] + m.get("loras", []), width=18).pack(side="left", padx=(4, 0))

    def _browse_json(self) -> None:
        p = filedialog.askopenfilename(title="Select ComfyUI API Workflow JSON", filetypes=[("JSON", "*.json"), ("All", "*.*")])
        if p:
            self.var_custom_json.set(p)

    def _on_preset_change(self, _evt=None) -> None:
        pid = self._current_preset_id()
        defs = tg.GENERATOR_PRESETS[pid]["defaults"]
        self.var_size.set(defs["width"])
        self.var_steps.set(defs["steps"])
        self.var_cfg.set(defs["cfg"])
        self._render_model_fields()

    def _log(self, msg: str) -> None:
        self.txt_log.configure(state="normal")
        self.txt_log.insert("end", msg + "\n")
        self.txt_log.see("end")
        self.txt_log.configure(state="disabled")

    def open_thumbs_folder(self) -> None:
        d = cat.get_thumbs_dir()
        if sys.platform == "win32":
            os.startfile(str(d))
        else:
            messagebox.showinfo("Thumbnails Folder", str(d))

    def connect_comfy_async(self) -> None:
        url = self.var_url.get().strip().rstrip("/")
        self.lbl_conn.configure(text="● Connecting...", fg=MUTED)

        def _work():
            try:
                with urllib.request.urlopen(f"{url}/wardrobe_studio/models", timeout=6) as r:
                    data = json.loads(r.read().decode("utf-8"))
                self._ui_queue.put(("connected", data))
            except Exception:
                try:
                    with urllib.request.urlopen(f"{url}/system_stats", timeout=5) as r:
                        r.read()
                    self._ui_queue.put(("connected_basic", None))
                except Exception:
                    self._ui_queue.put(("disconnected", None))

        threading.Thread(target=_work, daemon=True).start()

    def refresh_catalog(self, auto_select_missing: bool = False) -> None:
        payload = cat.build_catalog_payload()
        self._file_stats.clear()
        for grp, files in payload["groups"].items():
            if grp in ("material", "color"):
                continue
            for f in files:
                total = len(f["items"])
                miss = f["missing"]
                self._file_stats.append({**f, "total": total, "ready": total - miss, "miss": miss})
                if auto_select_missing and miss > 0:
                    self._selected_files.add(f["file"])
        self._render_tree()
        tdir = cat.get_thumbs_dir()
        sz_mb = sum(p.stat().st_size for p in tdir.glob("*.webp")) / (1024 * 1024)
        tot = payload["total_items"]
        miss = payload["missing_total"]
        self.lbl_summary.configure(text=f"Total items: {tot}  •  Ready WebP: {tot - miss}  •  Missing: {miss}  •  Disk: {sz_mb:.2f} MB")
        self._update_run_label()

    def _render_tree(self) -> None:
        self.tree.delete(*self.tree.get_children())
        for st in self._file_stats:
            chk = "☑" if st["file"] in self._selected_files else "☐"
            self.tree.insert("", "end", iid=st["file"], values=(chk, f"{st['label']} ({st['file']})", st["total"], st["ready"], st["miss"]))

    def _on_tree_click(self, event) -> None:
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        if iid in self._selected_files:
            self._selected_files.remove(iid)
        else:
            self._selected_files.add(iid)
        self._render_tree()
        self._update_run_label()

    def select_all(self) -> None:
        self._selected_files = {st["file"] for st in self._file_stats}
        self._render_tree()
        self._update_run_label()

    def select_missing_only(self) -> None:
        self._selected_files = {st["file"] for st in self._file_stats if st["miss"] > 0}
        self._render_tree()
        self._update_run_label()

    def select_none(self) -> None:
        self._selected_files.clear()
        self._render_tree()
        self._update_run_label()

    def _collect_todo(self):
        force = self.var_force.get()
        todo = []
        for st in self._file_stats:
            if st["file"] not in self._selected_files:
                continue
            for it in st["items"]:
                if force or not it.get("hasThumb"):
                    todo.append((st["group"], it["id"], it["label"], it["value"]))
        lim = int(self.var_limit.get() or 0)
        return todo[:lim] if lim > 0 else todo

    def _update_run_label(self) -> None:
        if self._worker and self._worker.is_alive():
            return
        self.btn_start.configure(text=f"▶ Generate Previews ({len(self._collect_todo())})")

    def start_generation(self) -> None:
        if self._worker and self._worker.is_alive():
            return
        todo = self._collect_todo()
        if not todo:
            messagebox.showinfo("Nothing to Generate", "All selected categories already have WebP previews.")
            return
        pid = self._current_preset_id()
        defs = tg.GENERATOR_PRESETS[pid]["defaults"]
        settings = {
            **tg.DEFAULT_SETTINGS,
            "preset": pid,
            "checkpoint": self.var_ckpt.get().strip(),
            "unet": self.var_unet.get().strip(),
            "clip": self.var_clip.get().strip(),
            "vae": self.var_vae.get().strip(),
            "lora": self.var_lora.get().strip(),
            "custom_workflow_path": self.var_custom_json.get().strip(),
            "width": int(self.var_size.get()),
            "height": int(self.var_size.get()),
            "steps": int(self.var_steps.get()),
            "cfg": float(self.var_cfg.get()),
            "sampler_name": defs["sampler_name"],
            "scheduler": defs["scheduler"],
            "keep_raw_png": self.var_keep_raw.get(),
        }
        url = self.var_url.get().strip().rstrip("/")

        self._stop_event.clear()
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.pbar.configure(maximum=len(todo), value=0)
        self._log(f"=== Starting batch: {len(todo)} previews ({pid}, {settings['width']}px, {settings['steps']} steps) ===")
        self._worker = threading.Thread(target=self._run_via_api, args=(url, todo, settings), daemon=True)
        self._worker.start()

    def _run_via_api(self, url: str, todo, settings: Dict[str, Any]) -> None:
        """Calls ComfyUI's /wardrobe_studio/generate_thumbs per item so output paths resolve inside ComfyUI automatically."""
        t_start = time.time()
        ok = 0
        err = 0
        total = len(todo)
        for idx, (_grp, tid, label, _en) in enumerate(todo, 1):
            if self._stop_event.is_set():
                break
            self._ui_queue.put(("status", idx - 1, total, f"Rendering [{idx}/{total}]: {label}..."))
            t0 = time.time()
            try:
                req = urllib.request.Request(
                    f"{url}/wardrobe_studio/generate_thumbs",
                    data=json.dumps({"ids": [tid], "force": True, "settings": settings}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=20) as r:
                    res = json.loads(r.read().decode("utf-8"))
                if not res.get("started"):
                    raise RuntimeError(res.get("reason", "Could not start generation"))
                while True:
                    if self._stop_event.is_set():
                        urllib.request.urlopen(urllib.request.Request(f"{url}/wardrobe_studio/stop_thumbs", method="POST"), timeout=5)
                        break
                    with urllib.request.urlopen(f"{url}/wardrobe_studio/thumb_status", timeout=10) as r:
                        st = json.loads(r.read().decode("utf-8"))
                    if not st.get("running"):
                        if st.get("errors", 0) > 0:
                            raise RuntimeError(st.get("last_error") or "Render failed")
                        break
                    time.sleep(0.5)
                if self._stop_event.is_set():
                    break
                dst = cat.get_thumbs_dir() / f"{tid}.webp"
                ok += 1
                dt = time.time() - t0
                eta_s = int(((time.time() - t_start) / idx) * (total - idx))
                self._ui_queue.put(("item_ok", idx, total, str(dst), label, dt, f"{eta_s // 60}m {eta_s % 60:02d}s"))
            except Exception as exc:
                err += 1
                self._ui_queue.put(("item_err", idx, total, label, str(exc)))
        self._ui_queue.put(("done", ok, err, self._stop_event.is_set()))

    def stop_generation(self) -> None:
        self._stop_event.set()
        self.btn_stop.configure(state="disabled")
        self.lbl_prog.configure(text="Stopping after current image...")

    def _drain_queue(self) -> None:
        try:
            while True:
                msg = self._ui_queue.get_nowait()
                kind = msg[0]
                if kind == "connected":
                    data = msg[1]
                    self._installed_models = data.get("models", self._installed_models)
                    s = data.get("settings", {})
                    if s.get("preset") in tg.GENERATOR_PRESETS:
                        self.var_preset_name.set(tg.GENERATOR_PRESETS[s["preset"]]["name"])
                    self.var_ckpt.set(s.get("checkpoint", ""))
                    self.var_unet.set(s.get("unet", ""))
                    self.var_clip.set(s.get("clip", ""))
                    self.var_vae.set(s.get("vae", ""))
                    self.var_lora.set(s.get("lora", ""))
                    self.var_custom_json.set(s.get("custom_workflow_path", ""))
                    self.var_size.set(int(s.get("width", 768)))
                    self.var_steps.set(int(s.get("steps", 20)))
                    self.var_cfg.set(float(s.get("cfg", 6.5)))
                    self._render_model_fields()
                    self.lbl_conn.configure(text="● ComfyUI Connected", fg=GREEN)
                elif kind == "connected_basic":
                    self.lbl_conn.configure(text="● ComfyUI Online (install node first)", fg="#f59e0b")
                elif kind == "disconnected":
                    self.lbl_conn.configure(text="● ComfyUI Offline", fg=RED)
                elif kind == "status":
                    _, val, total, txt = msg
                    self.pbar.configure(maximum=total, value=val)
                    self.lbl_prog.configure(text=txt)
                elif kind == "item_ok":
                    _, idx, total, dst, label, dt, eta = msg
                    self.pbar.configure(maximum=total, value=idx)
                    self.lbl_prog.configure(text=f"Done {idx}/{total} • {dt:.1f}s/img • ETA {eta}")
                    try:
                        with Image.open(dst) as im:
                            self._preview_photo = ImageTk.PhotoImage(im.convert("RGB").resize((240, 240), Image.Resampling.LANCZOS))
                        self.prev_box.configure(image=self._preview_photo, text="", width=240, height=240)
                        self.lbl_prev_name.configure(text=label)
                    except Exception:
                        pass
                    self._log(f"[{idx}/{total}] OK {dt:.1f}s — {label}")
                    if idx % 3 == 0 or idx == total:
                        self.refresh_catalog(False)
                elif kind == "item_err":
                    _, idx, total, label, err = msg
                    self.pbar.configure(maximum=total, value=idx)
                    self._log(f"[{idx}/{total}] ERR {label}: {err}")
                elif kind == "done":
                    _, ok, err, stopped = msg
                    self.refresh_catalog(False)
                    self.btn_start.configure(state="normal")
                    self.btn_stop.configure(state="disabled")
                    w = "Stopped" if stopped else "Finished"
                    self.lbl_prog.configure(text=f"{w}: +{ok} WebP previews, {err} errors")
                    self._log(f"=== {w}: +{ok} WebP, {err} errors ===")
                    self._update_run_label()
        except queue.Empty:
            pass
        self.after(120, self._drain_queue)

    def _on_close(self) -> None:
        if self._worker and self._worker.is_alive():
            if not messagebox.askyesno("Generation Running", "Stop generation and close? Already saved WebP previews are kept."):
                return
            self._stop_event.set()
        self.destroy()


if __name__ == "__main__":
    app = PreviewGeneratorGUI()
    app.mainloop()
