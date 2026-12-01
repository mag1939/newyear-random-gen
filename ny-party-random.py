import random
import tkinter as tk
from tkinter import messagebox, scrolledtext


class ParticipantRow:

  def __init__(self, parent, index: int, on_remove):
    self.frame = tk.Frame(parent)
    self.frame.pack(fill="x", pady=3)

    self.index_label = tk.Label(self.frame, width=3, anchor="e")
    self.index_label.pack(side="left", padx=(0, 6))

    tk.Label(self.frame, text="ชื่อ:").pack(side="left")
    self.name_entry = tk.Entry(self.frame, width=20, font=("TkDefaultFont", 18))
    self.name_entry.pack(side="left", padx=(4, 10))

    tk.Label(self.frame, text="กลุ่ม:").pack(side="left")
    self.group_entry = tk.Entry(
        self.frame, width=16, font=("TkDefaultFont", 18)
    )
    self.group_entry.pack(side="left", padx=(4, 8))

    self.remove_btn = tk.Button(
        self.frame,
        text="ลบ",
        width=4,
        command=lambda: on_remove(self),
    )
    self.remove_btn.pack(side="left")

    self.set_index(index)

  def set_index(self, index: int):
    self.index_label.config(text=f"{index}.")

  def get_data(self):
    name = self.name_entry.get().strip()
    group = self.group_entry.get().strip() or "ทั่วไป"
    return name, group

  def clear(self):
    self.name_entry.delete(0, tk.END)
    self.group_entry.delete(0, tk.END)


rows: list[ParticipantRow] = []


def refresh_indices():
  for idx, row in enumerate(rows, start=1):
    row.set_index(idx)


def add_row(default_name: str = "", default_group: str = ""):
  row = ParticipantRow(
      rows_container, index=len(rows) + 1, on_remove=remove_row
  )
  if default_name:
    row.name_entry.insert(0, default_name)
  if default_group:
    row.group_entry.insert(0, default_group)
  rows.append(row)
  rows_container.update_idletasks()
  canvas.configure(scrollregion=canvas.bbox("all"))


def remove_row(target_row: ParticipantRow):
  if len(rows) <= 2:
    messagebox.showwarning("ต้องมีอย่างน้อย 2 แถว", "ควรมีรายชื่ออย่างน้อย 2 คน")
    return
  target_row.frame.destroy()
  rows.remove(target_row)
  refresh_indices()
  rows_container.update_idletasks()
  canvas.configure(scrollregion=canvas.bbox("all"))


def find_valid_pairs(entries, max_attempts: int = 2000):
  givers = entries[:]
  receivers = entries[:]

  for _ in range(max_attempts):
    random.shuffle(receivers)
    valid = True
    for (g_name, g_group), (r_name, r_group) in zip(givers, receivers):
      if g_name == r_name or g_group == r_group:
        valid = False
        break

    if valid:
      return [
          (g[0], g[1], r[0], r[1]) for g, r in zip(givers, receivers)
      ]

  return None


def generate_pairs():
  active_entries = []
  for row in rows:
    name, group = row.get_data()
    if name:
      active_entries.append((name, group))

  if len(active_entries) < 2:
    messagebox.showwarning("รายชื่อไม่พอ", "กรุณากรอกชื่ออย่างน้อย 2 คน")
    return

  names = [name for name, _ in active_entries]
  if len(set(names)) != len(names):
    messagebox.showwarning(
        "มีชื่อซ้ำ", "พบรายชื่อที่ซ้ำกัน กรุณาตรวจสอบให้ชื่อไม่ซ้ำกัน"
    )
    return

  pairs = find_valid_pairs(active_entries)
  if pairs is None:
    messagebox.showerror(
        "จับคู่ไม่สำเร็จ",
        "ไม่สามารถจัดคู่ที่ 'ไม่โดนตัวเอง' และ 'ไม่ซ้ำกลุ่ม' ได้\n"
        "อาจมีสมาชิกในกลุ่มใดกลุ่มหนึ่งมากเกินไป",
    )
    return

  lines = [
      f"{g_name} [{g_group}]  -->  ได้ของขวัญของ  {r_name} [{r_group}]"
      for g_name, g_group, r_name, r_group in pairs
  ]

  text_output.config(state=tk.NORMAL)
  text_output.delete("1.0", tk.END)
  text_output.insert(tk.END, "\n".join(lines))
  text_output.config(state=tk.DISABLED)


def clear_all():
  for row in rows:
    row.clear()
  text_output.config(state=tk.NORMAL)
  text_output.delete("1.0", tk.END)
  text_output.config(state=tk.DISABLED)


def _on_mousewheel(event):
  if getattr(event, "num", None) == 4:
    canvas.yview_scroll(-1, "units")
  elif getattr(event, "num", None) == 5:
    canvas.yview_scroll(1, "units")
  elif event.delta:
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


root = tk.Tk()
root.title("โปรแกรมสุ่มจับคู่ (กรอกชื่อและกลุ่มแยกช่อง)")
root.geometry("580x640")

tk.Label(
    root,
    text="กรอกชื่อและกลุ่มถัดกันในแต่ละแถว (เว้นว่างช่องกลุ่มได้ ระบบตั้งเป็น 'ทั่วไป'):",
    font=("TkDefaultFont", 18, "bold"),
).pack(anchor="w", padx=16, pady=(14, 6))

list_outer = tk.Frame(root, bd=1, relief="sunken")
list_outer.pack(fill="both", expand=True, padx=16)

canvas = tk.Canvas(list_outer, highlightthickness=0)
scrollbar = tk.Scrollbar(list_outer, orient="vertical", command=canvas.yview)
rows_container = tk.Frame(canvas)

rows_container.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
)

canvas.create_window((0, 0), window=rows_container, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True, padx=4, pady=4)
scrollbar.pack(side="right", fill="y")
canvas.bind_all("<MouseWheel>", _on_mousewheel)
canvas.bind_all("<Button-4>", _on_mousewheel)
canvas.bind_all("<Button-5>", _on_mousewheel)

btn_frame = tk.Frame(root)
btn_frame.pack(fill="x", padx=16, pady=10)

tk.Button(
    btn_frame, text="+ เพิ่มแถว", command=lambda: add_row(), width=10
).pack(side="left")
tk.Button(
    btn_frame, text="สุ่มจับคู่", command=generate_pairs, width=14
).pack(side="left", padx=(8, 0))
tk.Button(
    btn_frame, text="ล้างข้อมูล", command=clear_all, width=12
).pack(side="left", padx=(8, 0))

tk.Label(
    root, text="ผลการจับคู่:", font=("TkDefaultFont", 18, "bold")
).pack(anchor="w", padx=16, pady=(2, 4))

text_output = scrolledtext.ScrolledText(
    root, height=10, font=("TkDefaultFont", 24), state=tk.DISABLED
)
text_output.pack(fill="both", expand=True, padx=16, pady=(0, 16))

for _ in range(4):
  add_row()

root.mainloop()