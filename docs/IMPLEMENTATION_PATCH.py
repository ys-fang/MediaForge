# MediaForge - Implementation Patch for Top 3 Improvements
# Add these methods to the MediaForgeApp class in mediaforge.py

# ==================== DRAG & DROP SUPPORT ====================

def _enable_drag_drop(self, entry_widget, var):
    """Enable drag-drop for a folder entry widget"""
    if not DRAG_DROP_AVAILABLE:
        return

    def on_drop(event):
        path = event.data.strip('{}').strip()
        if os.path.isdir(path):
            var.set(path)
            self._log(f"✅ 已選擇: {os.path.basename(path)}")
        else:
            messagebox.showwarning("警告", "請拖曳資料夾，不是檔案")

    try:
        entry_widget.drop_target_register(DND_FILES)
        entry_widget.dnd_bind('<<Drop>>', on_drop)
    except Exception:
        pass  # Silently fail if drag-drop not available


# ==================== PROGRESS PREVIEW WITH ETA ====================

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
        pass  # Silently fail on preview errors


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
    try:
        self.root.after(0, lambda: self.current_file_label.config(text="待機中..."))
        self.root.after(0, lambda: self.eta_label.config(text="預計剩餘時間: --"))
        self.root.after(0, lambda: self.speed_label.config(text="處理速度: --"))
        self.root.after(0, lambda: self.preview_image_label.config(image=''))
    except Exception:
        pass


# ==================== MEMORY MANAGEMENT ====================

def _create_batch_video_chunked(self, job: VideoJob, image_files: List[str], audio_files: List[str]):
    """Create batch video with memory-efficient chunking"""
    max_files = max(len(image_files), len(audio_files))
    output_path = job.output_path

    batch_tmp_dir = os.path.join(self.temp_dir, f"batch_job_{job.job_id}")
    os.makedirs(batch_tmp_dir, exist_ok=True)

    all_seg_paths = []

    # Process in chunks
    chunk_size = self.CHUNK_SIZE
    total_chunks = (max_files + chunk_size - 1) // chunk_size

    for chunk_idx in range(total_chunks):
        start_idx = chunk_idx * chunk_size
        end_idx = min(start_idx + chunk_size, max_files)

        self.root.after(0, lambda ci=chunk_idx, tc=total_chunks, si=start_idx, ei=end_idx:
            self._log(f"📦 處理批次 {ci+1}/{tc} (檔案 {si+1}-{ei})"))

        if self.stop_requested:
            break

        # Get chunk of files
        chunk_images = image_files[start_idx:end_idx]
        chunk_audios = audio_files[start_idx:end_idx]
        chunk_max = max(len(chunk_images), len(chunk_audios))

        # Process chunk
        if job.max_workers > 1:
            chunk_segs = self._encode_segments_parallel(
                job, chunk_images, chunk_audios, batch_tmp_dir, chunk_max, start_idx
            )
        else:
            chunk_segs = self._encode_segments_sequential(
                job, chunk_images, chunk_audios, batch_tmp_dir, chunk_max, start_idx
            )

        all_seg_paths.extend(chunk_segs)

        # Update progress
        job.progress = int((end_idx / max_files) * 80)
        self.root.after(0, self._update_jobs_display)

        # Log memory usage
        try:
            mem_percent = psutil.virtual_memory().percent
            self.root.after(0, lambda mp=mem_percent:
                self._log(f"💾 記憶體使用: {mp:.1f}%"))
        except Exception:
            pass

    if not all_seg_paths:
        self._log(f"批次工作 {job.batch_name} 沒有有效的段落可合併")
        return

    # concat list 檔案
    list_txt = os.path.join(batch_tmp_dir, "mylist.txt")
    with open(list_txt, 'w', encoding='utf-8') as f:
        for p in all_seg_paths:
            f.write(f"file '{p}'\n")

    # 合併
    concat_cmd = [
        self.system_info['ffmpeg_path'], '-hide_banner', '-y',
        '-f', 'concat', '-safe', '0', '-i', list_txt,
        '-c', 'copy',
        '-movflags', '+faststart',
        output_path
    ]
    self._log(f"🔗 合併 {len(all_seg_paths)} 個段落為最終影片: {job.batch_name}.mp4")
    ok = self._run_subprocess(concat_cmd, log_prefix="batch-concat")
    if ok:
        self._log(f"✅ 批次影片已儲存: {os.path.basename(output_path)}")
    else:
        self._log("❌ 批次合併失敗，將刪除不完整輸出")
        if os.path.exists(output_path):
            try:
                os.remove(output_path)
            except Exception:
                pass

    # 清理段落檔案
    try:
        shutil.rmtree(batch_tmp_dir)
    except Exception:
        pass


# Update _encode_segments_parallel to accept offset parameter
# Add this parameter to the method signature:
# def _encode_segments_parallel(self, job, image_files, audio_files, tmp_dir, max_files, offset=0):
# Then update the segment output line to:
# seg_out = os.path.join(tmp_dir, f"seg_{offset + i:05d}.mp4")
