import tkinter as tk
from tkinter import filedialog
import tkinter.simpledialog
import json
import os
import webbrowser

DATA_FILE = "favorites.json"
FONT = ("MS Gothic", 11)

last_geometry = None

# =====================
# データ
# =====================
def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

            if isinstance(data, dict):
                return [{
                    "group": "デフォルト",
                    "open": True,
                    "items": [
                        {"name": k, "path": v, "pinned": False}
                        for k, v in data.items()
                    ]
                }]

            for g in data:
                if "open" not in g:
                    g["open"] = True

                for item in g["items"]:
                    if "pinned" not in item:
                        item["pinned"] = False

            return data
    except:
        return []

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def open_folder(path):
    if not path:
        return

    if path.startswith("http://") or path.startswith("https://"):
        webbrowser.open(path)
        return

    if os.path.exists(path):
        os.startfile(path)

# =====================
def toggle_group(group):
    group["open"] = not group.get("open", True)
    save_data(data)
    refresh_ui()

def show_group_menu(event, group):
    menu = tk.Menu(root, tearoff=0)

    def edit():
        name = tkinter.simpledialog.askstring(
            "編集", "グループ名", initialvalue=group["group"], parent=root)
        if name:
            group["group"] = name
            save_data(data)
            refresh_ui()

    def delete():
        data.remove(group)
        save_data(data)
        refresh_ui()

    menu.add_command(label="編集", command=edit)
    menu.add_command(label="削除", command=delete)
    menu.post(event.x_root, event.y_root)

# =====================
def open_edit_dialog(items, index=None):
    is_edit = index is not None
    item = items[index] if is_edit else {"name": "", "path": "", "pinned": False}

    popup = tk.Toplevel(root)
    popup.geometry("420x260")
    popup.attributes("-topmost", True)

    f = tk.Frame(popup)
    f.pack(fill="both", expand=True, padx=10, pady=10)

    tk.Label(f, text="名前:").pack(anchor="w")
    name_entry = tk.Entry(f)
    name_entry.pack(fill="x")
    name_entry.insert(0, item["name"])

    tk.Label(f, text="パス:").pack(anchor="w", pady=(10,0))
    path_entry = tk.Entry(f)
    path_entry.pack(fill="x")
    path_entry.insert(0, item["path"])

    def select():
        folder = filedialog.askdirectory()
        if folder:
            path_entry.delete(0, tk.END)
            path_entry.insert(0, folder)

    tk.Button(f, text="参照", command=select).pack(anchor="e")

    err = tk.Label(f, fg="red")
    err.pack()

    def ok():
        n = name_entry.get().strip()
        p = path_entry.get().strip()

        if not n or not p:
            err.config(text="両方入力してください")
            return

        if is_edit:
            items[index]["name"] = n
            items[index]["path"] = p
        else:
            items.append({"name": n, "path": p, "pinned": False})

        save_data(data)
        refresh_ui()
        popup.destroy()

    btn = tk.Frame(f)
    btn.pack(fill="x", pady=10)

    tk.Button(btn, text="OK", command=ok).pack(side="left", expand=True)
    tk.Button(btn, text="キャンセル", command=popup.destroy).pack(side="right", expand=True)

# =====================
def confirm_delete(items, index):
    popup = tk.Toplevel(root)
    popup.geometry("300x150")
    popup.attributes("-topmost", True)

    tk.Label(popup, text=f"{items[index]['name']}\n削除しますか？").pack(pady=10)

    def delete():
        del items[index]
        save_data(data)
        refresh_ui()
        popup.destroy()

    tk.Button(popup, text="削除", fg="red", command=delete).pack(side="left", padx=40)
    tk.Button(popup, text="キャンセル", command=popup.destroy).pack(side="right", padx=40)

# =====================
def toggle_pin(i): i["pinned"] = not i["pinned"]

def move_up(l,i):
    if i > 0:
        l[i],l[i-1]=l[i-1],l[i]

def move_down(l,i):
    if i < len(l)-1:
        l[i],l[i+1]=l[i+1],l[i]

def show_menu(event, items, item):
    m = tk.Menu(root, tearoff=0)
    m.add_command(label="編集", command=lambda: open_edit_dialog(items, items.index(item)))
    m.add_command(label="削除", command=lambda: confirm_delete(items, items.index(item)))
    m.post(event.x_root, event.y_root)

# =====================
def refresh_ui():
    for w in frame.winfo_children():
        w.destroy()

    mini = tk.Label(frame, text="⏷", fg="gray", cursor="hand2",
                    font=(FONT[0], FONT[1]+3))
    mini.pack(anchor="ne")
    mini.bind("<Enter>", lambda e: mini.config(fg="blue"))
    mini.bind("<Leave>", lambda e: mini.config(fg="gray"))
    mini.bind("<Button-1>", lambda e: minimize())

    for g in data:
        row = tk.Frame(frame)
        row.pack(fill="x", pady=(8,2))

        icon = "▼" if g.get("open", True) else "▶"

        # 左
        g_lbl = tk.Label(row,
                         text=f"{icon} {g['group']}",
                         font=(FONT[0], FONT[1], "bold"),
                         cursor="hand2")
        g_lbl.pack(side="left")
        g_lbl.bind("<Button-1>", lambda e, group=g: toggle_group(group))

        # 右エリア
        right_frame = tk.Frame(row)
        right_frame.pack(side="right")

        add = tk.Label(right_frame,
                       text="＋追加",
                       fg="blue",
                       cursor="hand2",
                       font=(FONT[0], FONT[1], "bold"))
        add.pack(side="right", padx=(5,0))
        add.bind("<Button-1>", lambda e, g=g: open_edit_dialog(g["items"]))

        gear = tk.Label(right_frame,
                        text="⚙",
                        cursor="hand2",
                        fg="gray",
                        font=(FONT[0], FONT[1]-2))  # ★小型化
        gear.pack(side="right", pady=1)
        gear.bind("<Button-1>", lambda e, group=g: show_group_menu(e, group))

        # 折りたたみ
        if not g.get("open", True):
            continue

        for i, it in enumerate(g["items"]):
            r = tk.Frame(frame)
            r.pack(fill="x", padx=25)

            p=tk.Label(r,text="★" if it["pinned"] else "☆",fg="gold")
            p.pack(side="left")
            p.bind("<Button-1>",lambda e,x=it:(toggle_pin(x),save_data(data),refresh_ui()))

            n=tk.Label(r,text=it["name"],fg="blue",cursor="hand2")
            n.pack(side="left")
            n.bind("<Button-1>",lambda e,p=it["path"]:open_folder(p))

            g2=tk.Label(r,text="⚙",cursor="hand2",font=(FONT[0],FONT[1]-2))
            g2.pack(side="right")
            g2.bind("<Button-1>",lambda e,x=it,items=g["items"]:show_menu(e,items,x))

            d = tk.Label(r, text="▼",
                        fg="gray" if it["pinned"] else "black",font=(FONT[0],FONT[1]-2))
            d.pack(side="right")

            if not it["pinned"]:
                d.bind("<Button-1>", lambda e, i=i, items=g["items"]:
                    (move_down(items, i), save_data(data), refresh_ui()))

            u = tk.Label(r, text="▲",
                        fg="gray" if it["pinned"] else "black",font=(FONT[0],FONT[1]-2))
            u.pack(side="right")

            if not it["pinned"]:
                u.bind("<Button-1>", lambda e, i=i, items=g["items"]:
                    (move_up(items, i), save_data(data), refresh_ui()))

    addg=tk.Label(frame,text="＋ 新規グループ作成",fg="blue",cursor="hand2")
    addg.pack(pady=10)
    addg.bind("<Button-1>",lambda e:add_group())

    resize_window()

# =====================
def add_group():
    name = tkinter.simpledialog.askstring("グループ追加","グループ名",parent=root)
    if name:
        data.append({"group":name,"items":[],"open":True})
        save_data(data)
        refresh_ui()

# =====================
# ★ ここが今回の本命
# =====================
def resize_window():
    root.update_idletasks()

    w = min(frame.winfo_reqwidth() + 40, 1000)
    h = min(frame.winfo_reqheight() + 40, 1200)

    x = root.winfo_x()
    y = root.winfo_y()

    root.geometry(f"{w}x{h}+{x}+{y}")
    root.minsize(w, h)

# =====================
def minimize():
    global last_geometry

    last_geometry = root.geometry()
    root.minsize(0, 0)

    for w in frame.winfo_children():
        w.destroy()

    w,h = 130,60
    y = (root.winfo_screenheight()-h)//2

    root.geometry(f"{w}x{h}+0+{y}")

    tk.Button(frame,text="展開",command=restore).pack(expand=True)

def restore():
    if last_geometry:
        root.geometry(last_geometry)
    refresh_ui()

# =====================
root=tk.Tk()
root.title("ナビゲータ")

root.resizable(False, True)
root.attributes("-toolwindow", True)
root.attributes("-topmost",True)

data=load_data()

frame=tk.Frame(root)
frame.pack(fill="both", expand=True)

refresh_ui()
root.mainloop()
