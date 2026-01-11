# Top 3 Priority Improvements for MediaForge

## Quick Reference for Implementation

### 🥇 #1: Drag & Drop Support (2-3 hours)

**Why**: Most intuitive for non-tech users

**Installation**:
```bash
pip install tkinterdnd2
```

**Code Changes**:

1. Replace imports at top of `mediaforge.py`:
```python
# Change this:
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

# To this:
from tkinterdnd2 import TkinterDnD, DND_FILES
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
```

2. Change root window initialization in `__init__`:
```python
# Change this:
self.root = root

# To this:
self.root = TkinterDnD.Tk() if not isinstance(root, TkinterDnD.Tk) else root
```

3. Add helper method before `_setup_single_mode_ui`:
```python
def _enable_drag_drop(self, entry_widget, var):
    """Enable drag-drop for a folder entry widget"""
    def on_drop(event):
        path = event.data.strip('{}').strip()
        if os.path.isdir(path):
            var.set(path)
            self._log(f"✅ 已選擇: {os.path.basename(path)}")
        else:
            messagebox.showwarning("警告", "請拖曳資料夾，不是檔案")

    entry_widget.drop_target_register(DND_FILES)
    entry_widget.dnd_bind('<<Drop>>', on_drop)
```

4. Update `_setup_single_mode_ui` to enable drag-drop on entry widgets:
```python
def _setup_single_mode_ui(self, parent):
    # Images folder
    ttk.Label(parent, text="圖片資料夾:").grid(row=0, column=0, sticky=tk.W, pady=5)
    self.images_folder_var = tk.StringVar()
    images_entry = ttk.Entry(parent, textvariable=self.images_folder_var, width=50)
    images_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 5))
    ttk.Button(parent, text="瀏覽", command=self._select_images_folder).grid(row=0, column=2, padx=(5, 0))
    self._enable_drag_drop(images_entry, self.images_folder_var)  # NEW

    # Audio folder
    ttk.Label(parent, text="音檔資料夾:").grid(row=1, column=0, sticky=tk.W, pady=5)
    self.audio_folder_var = tk.StringVar()
    audio_entry = ttk.Entry(parent, textvariable=self.audio_folder_var, width=50)
    audio_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 5))
    ttk.Button(parent, text="瀏覽", command=self._select_audio_folder).grid(row=1, column=2, padx=(5, 0))
    self._enable_drag_drop(audio_entry, self.audio_folder_var)  # NEW

    # Output folder
    ttk.Label(parent, text="輸出資料夾:").grid(row=2, column=0, sticky=tk.W, pady=5)
    self.output_folder_var = tk.StringVar()
    output_entry = ttk.Entry(parent, textvariable=self.output_folder_var, width=50)
    output_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(5, 5))
    ttk.Button(parent, text="瀏覽", command=self._select_output_folder).grid(row=2, column=2, padx=(5, 0))
    self._enable_drag_drop(output_entry, self.output_folder_var)  # NEW

    # ... rest of method
```

5. Do the same for batch mode entry widgets in `_setup_batch_mode_ui`

---

### 🥈 #2: Progress with Visual Feedback (3-4 hours)

**Why**: Users see what's happening, reduces anxiety

**Code Changes**:

1. Add instance variables in `__init__`:
```python
self.job_start_time = None
self.current_preview_image = None
```

2. Add UI elements after job tree in `_setup_ui`:
```python
# After self.jobs_tree setup, add:
# Progress preview frame
preview_container = ttk.LabelFrame(main_frame, text="目前處理進度", padding="10")
preview_container.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))

# Thumbnail display
self.preview_image_label = ttk.Label(preview_container)
self.preview_image_label.pack(side=tk.LEFT, padx=(0, 20))

# Progress info
info_frame = ttk.Frame(preview_container)
info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

self.current_file_label = ttk.Label(info_frame, text="待機中...", font=("Arial", 10))
self.current_file_label.pack(anchor=tk.W, pady=(0, 5))

self.eta_label = ttk.Label(info_frame, text="預計剩餘時間: --", font=("Arial", 11, "bold"))
self.eta_label.pack(anchor=tk.W, pady=(0, 5))

self.speed_label = ttk.Label(info_frame, text="處理速度: --", foreground="gray")
self.speed_label.pack(anchor=tk.W)
```

3. Add helper methods before `_encode_segment`:
```python
def _update_progress_preview(self, image_path, file_num, total_files):
    """Update progress preview with current image and ETA"""
    try:
        # Update thumbnail
        from PIL import Image, ImageTk
        img = Image.open(image_path)
        img.thumbnail((120, 120))
        photo = ImageTk.PhotoImage(img)

        self.root.after(0, lambda: self.preview_image_label.config(image=photo))
        self.root.after(0, lambda: setattr(self.preview_image_label, 'image', photo))

        # Update text
        filename = os.path.basename(image_path)
        self.root.after(0, lambda: self.current_file_label.config(
            text=f"正在處理: {filename} ({file_num}/{total_files})"
        ))

        # Calculate ETA
        if self.job_start_time and file_num > 0:
            elapsed = time.time() - self.job_start_time
            avg_time = elapsed / file_num
            remaining = (total_files - file_num) * avg_time

            eta_str = self._format_time(remaining)
            speed = f"{avg_time:.1f}秒/檔"

            self.root.after(0, lambda: self.eta_label.config(
                text=f"預計剩餘時間: {eta_str}"
            ))
            self.root.after(0, lambda: self.speed_label.config(
                text=f"處理速度: {speed}"
            ))
    except Exception as e:
        self._log(f"無法更新預覽: {e}")

def _format_time(self, seconds):
    """Format seconds into readable time"""
    if seconds < 60:
        return f"{int(seconds)}秒"
    elif seconds < 3600:
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins}分 {secs}秒"
    else:
        hours = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        return f"{hours}時 {mins}分"

def _clear_progress_preview(self):
    """Clear progress preview"""
    self.root.after(0, lambda: self.current_file_label.config(text="待機中..."))
    self.root.after(0, lambda: self.eta_label.config(text="預計剩餘時間: --"))
    self.root.after(0, lambda: self.speed_label.config(text="處理速度: --"))
    self.root.after(0, lambda: self.preview_image_label.config(image=''))
```

4. Update `_process_job` to track start time:
```python
def _process_job(self, job: VideoJob):
    try:
        self.job_start_time = time.time()  # NEW
        # ... rest of method
```

5. Call preview update in `_encode_segments_parallel`:
```python
# In the loop where you prepare encode_tasks:
for i in range(max_files):
    # ... existing code ...

    # Add preview update
    self._update_progress_preview(img_path, i + 1, max_files)

    encode_tasks.append((i, img_path, audio_path, duration, seg_out))
```

6. Clear preview when job completes:
```python
# At end of _process_job, after setting status to "完成":
self._clear_progress_preview()
```

---

### 🥉 #3: Memory Management (4-5 hours)

**Why**: Handles 1000+ files without crashes

**Code Changes**:

1. Add constant at top of class:
```python
class MediaForgeApp:
    CHUNK_SIZE = 100  # Process 100 files at a time
```

2. Replace `_create_batch_video` with chunked version:
```python
def _create_batch_video(self, job: VideoJob, image_files: List[str], audio_files: List[str]):
    """Create batch video with memory-efficient chunking"""
    max_files = max(len(image_files), len(audio_files))
    output_path = job.output_path

    batch_tmp_dir = os.path.join(self.temp_dir, f"batch_job_{job.job_id}")
    os.makedirs(batch_tmp_dir, exist_ok=True)

    all_seg_paths = []

    # Process in chunks to manage memory
    chunk_size = self.CHUNK_SIZE
    total_chunks = (max_files + chunk_size - 1) // chunk_size

    for chunk_idx in range(total_chunks):
        start_idx = chunk_idx * chunk_size
        end_idx = min(start_idx + chunk_size, max_files)

        self.root.after(0, lambda ci=chunk_idx, tc=total_chunks:
            self._log(f"📦 處理批次 {ci+1}/{tc} (檔案 {start_idx+1}-{end_idx})"))

        if self.stop_requested:
            break

        # Get chunk of files
        chunk_images = image_files[start_idx:end_idx]
        chunk_audios = audio_files[start_idx:end_idx]
        chunk_max = len(chunk_images) if len(chunk_images) > len(chunk_audios) else len(chunk_audios)

        # Process chunk
        if job.max_workers > 1:
            chunk_segs = self._encode_segments_parallel(
                job, chunk_images, chunk_audios, batch_tmp_dir, chunk_max
            )
        else:
            chunk_segs = self._encode_segments_sequential(
                job, chunk_images, chunk_audios, batch_tmp_dir, chunk_max
            )

        all_seg_paths.extend(chunk_segs)

        # Update progress (per chunk)
        base_progress = int((end_idx / max_files) * 80)
        job.progress = base_progress
        self.root.after(0, self._update_jobs_display)

        # Log memory usage (optional)
        import psutil
        mem_percent = psutil.virtual_memory().percent
        self.root.after(0, lambda mp=mem_percent:
            self._log(f"💾 記憶體使用: {mp:.1f}%"))

    if not all_seg_paths:
        self._log(f"批次工作 {job.batch_name} 沒有有效的段落可合併")
        return

    # ... rest of concat logic unchanged
```

3. Update `_encode_segments_parallel` to handle offset indices:
```python
def _encode_segments_parallel(
    self, job: VideoJob, image_files: List[str], audio_files: List[str],
    tmp_dir: str, max_files: int, offset: int = 0  # NEW parameter
) -> List[str]:
    """M4-optimized parallel segment encoding"""
    # ... existing code ...

    # In the loop, adjust segment output naming:
    seg_out = os.path.join(tmp_dir, f"seg_{offset + i:05d}.mp4")  # Use offset
```

4. Add psutil to requirements.txt:
```bash
echo "psutil>=5.9.0" >> requirements.txt
```

---

## 🚀 Testing Checklist

### After Drag & Drop:
- [ ] Drag folder onto each entry field
- [ ] Verify path is set correctly
- [ ] Test with folder containing spaces in name
- [ ] Test dragging a file (should show warning)

### After Progress/ETA:
- [ ] Start a job, verify thumbnail updates
- [ ] Verify ETA shows and updates
- [ ] Verify speed calculation is reasonable
- [ ] Test with small and large batches

### After Memory Management:
- [ ] Process 500 files, monitor memory usage
- [ ] Verify chunking log messages appear
- [ ] Confirm no memory spikes
- [ ] Test stop during chunk processing

---

## 📊 Expected Results

| Feature | Before | After |
|---------|--------|-------|
| Setup Time | 30 sec (6 clicks) | 10 sec (3 drags) |
| User Confidence | ❓ "Is it working?" | ✅ "I see progress!" |
| Max Batch Size | ~300 files | Unlimited |
| Memory Usage | Linear growth | Constant (~2GB) |

---

## 💡 Pro Tips

1. **Implement incrementally**: Do #1 first, test, then #2, then #3
2. **Get user feedback**: After each feature, ask 2-3 users
3. **Monitor logs**: Add memory/timing logs to identify bottlenecks
4. **Version control**: Commit after each feature works

---

**Ready to implement? Start with #1 (Drag & Drop) - it's the quickest win! 🚀**
