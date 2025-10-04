import os
from pydub import AudioSegment
from pydub.silence import split_on_silence
import tkinter as tk
from tkinterdnd2 import TkinterDnD, DND_FILES

# ฟังก์ชันตัดและรวมไฟล์
def process_audio(file_path):
    print(f"🔄 กำลังตัดไฟล์: {file_path}")

    try:
        sound = AudioSegment.from_file(file_path)

        # การตัดเสียงตามช่วงที่มีเสียงเงียบ
        chunks = split_on_silence(
            sound,
            min_silence_len=500,           # ความยาวช่วงเงียบอย่างน้อย 500 มิลลิวินาที
            silence_thresh=sound.dBFS - 16, # ระดับเสียงที่ถือว่าเงียบ
            keep_silence=200                # เวลาคงเสียงเงียบติดไปบ้าง
        )

        # รวมชิ้นเล็ก ๆ เข้าด้วยกันถ้ามันสั้นเกิน
        min_chunk_length = 2000  # 2 วินาที
        combined_chunks = []
        current_chunk = AudioSegment.empty()

        for chunk in chunks:
            if len(current_chunk) < min_chunk_length:
                current_chunk += chunk
            else:
                combined_chunks.append(current_chunk)
                current_chunk = chunk

        # อย่าลืมชิ้นสุดท้าย
        if len(current_chunk) > 0:
            combined_chunks.append(current_chunk)

        # สร้างโฟลเดอร์ใหม่จากชื่อไฟล์
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        output_folder = f"{base_name}_output"
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)

        # บันทึกไฟล์
        for i, chunk in enumerate(combined_chunks):
            chunk_file = os.path.join(output_folder, f"{base_name}_part{i+1:03d}.wav")
            chunk.export(chunk_file, format="wav")
            print(f"✅ บันทึกไฟล์: {chunk_file}")

        print(f"\n🎉 ตัดเสร็จเรียบร้อย! ไฟล์ทั้งหมดอยู่ในโฟลเดอร์ {output_folder}")

    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {str(e)}")

# ฟังก์ชันเมื่อมีการลากไฟล์มา
def on_drop(event):
    file_path = event.data.strip('{}')  # ลบ {} ที่ล้อม path ออก (กรณี path มีช่องว่าง)
    process_audio(file_path)

# ตั้งค่า GUI
root = TkinterDnD.Tk()
root.title("ลากไฟล์เสียงมาใส่ที่นี่")
root.geometry("400x200")

label = tk.Label(root, text="🎵 ลากไฟล์เสียงมาใส่ที่นี่\nเพื่อการตัดไฟล์อัตโนมัติ", font=("Arial", 14))
label.pack(pady=60)

root.drop_target_register(DND_FILES)
root.dnd_bind('<<Drop>>', on_drop)

root.mainloop()
