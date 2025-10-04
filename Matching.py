import os
import tkinter as tk
from tkinter import filedialog, messagebox
from pydub import AudioSegment

def select_audio_folder():
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        audio_folder_var.set(folder_selected)

def select_text_file():
    file_selected = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
    if file_selected:
        text_file_var.set(file_selected)

def process_files(audio_folder, text_file):
    output_folder = "matched_output"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    try:
        with open(text_file, "r", encoding="utf-8") as f:
            sentences = [line.strip() for line in f if line.strip()]
    except Exception as e:
        messagebox.showerror("เกิดข้อผิดพลาด", f"ไม่สามารถอ่านไฟล์ข้อความได้\n{e}")
        return

    audio_files = sorted([file for file in os.listdir(audio_folder) if file.endswith(".wav")])

    if not audio_files:
        messagebox.showerror("ไม่พบไฟล์เสียง", "ในโฟลเดอร์ไม่มีไฟล์ .wav เลย")
        return

    if len(audio_files) != len(sentences):
        proceed = messagebox.askyesno(
            "จำนวนไม่ตรงกัน",
            f"จำนวนไฟล์เสียง ({len(audio_files)}) และข้อความ ({len(sentences)}) ไม่เท่ากัน!\n\nทำต่อเฉพาะจำนวนที่น้อยกว่าหรือไม่?"
        )
        if not proceed:
            return

    min_len = min(len(audio_files), len(sentences))

    for i in range(min_len):
        audio_path = os.path.join(audio_folder, audio_files[i])
        sentence = sentences[i]

        safe_sentence = "".join(c for c in sentence if c.isalnum() or c in (' ', '_')).rstrip()
        safe_sentence = safe_sentence.replace(' ', '_')[:50]

        output_path = os.path.join(output_folder, f"{i+1:03d}_{safe_sentence}.wav")

        try:
            sound = AudioSegment.from_file(audio_path)
            sound.export(output_path, format="wav")
            progress_label.config(text=f"✅ กำลังทำ: {i+1}/{min_len} ไฟล์")
            root.update_idletasks()
        except Exception as e:
            messagebox.showerror("เกิดข้อผิดพลาด", f"ไม่สามารถประมวลผลไฟล์ {audio_files[i]} ได้\n{e}")
            return

    messagebox.showinfo("เสร็จเรียบร้อย", f"จับคู่เสร็จแล้ว!\nไฟล์ใหม่อยู่ในโฟลเดอร์: {output_folder}")
    progress_label.config(text="🎉 เสร็จสมบูรณ์!")

def start_matching():
    audio_folder = audio_folder_var.get()
    text_file = text_file_var.get()

    if not audio_folder or not text_file:
        messagebox.showwarning("ข้อมูลไม่ครบ", "กรุณาเลือกโฟลเดอร์ไฟล์เสียง และไฟล์ข้อความให้ครบ")
        return

    process_files(audio_folder, text_file)

# สร้างหน้าต่าง
root = tk.Tk()
root.title("จับคู่ไฟล์เสียงกับข้อความ")
root.geometry("500x350")

audio_folder_var = tk.StringVar()
text_file_var = tk.StringVar()

tk.Label(root, text="โฟลเดอร์ไฟล์เสียง (.wav)", font=("Arial", 12)).pack(pady=5)
tk.Entry(root, textvariable=audio_folder_var, width=60).pack(pady=5)
tk.Button(root, text="เลือกโฟลเดอร์เสียง", command=select_audio_folder).pack(pady=5)

tk.Label(root, text="ไฟล์ข้อความ (.txt)", font=("Arial", 12)).pack(pady=5)
tk.Entry(root, textvariable=text_file_var, width=60).pack(pady=5)
tk.Button(root, text="เลือกไฟล์ข้อความ", command=select_text_file).pack(pady=5)

tk.Button(root, text="เริ่มจับคู่", command=start_matching, bg="green", fg="white", font=("Arial", 12)).pack(pady=20)

progress_label = tk.Label(root, text="", font=("Arial", 12))
progress_label.pack()

root.mainloop()
