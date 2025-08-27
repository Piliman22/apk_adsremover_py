import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

import tkinter as tk
from tkinter import filedialog, messagebox
import threading
from core.lib import remove_ads_from_apk

# 設定（必要に応じて変更）
OUTPUT_DIR = Path('directory')
MODIFIED_APK = Path('modified.apk')
SIGNED_APK = Path('modified_signed.apk')
KEYSTORE = Path('misfitsdev.jks')
KEYSTORE_ALIAS = 'misfitsdev'
KEYSTORE_PASS = 'misfitsdev'
KEY_PASS = 'misfits'

class DragDropFrame(tk.Frame):
    def __init__(self, master, on_file):
        super().__init__(master, width=400, height=200, bd=2, relief="groove")
        self.on_file = on_file
        self.label = tk.Label(self, text="ここにAPKをドラッグ＆ドロップ\nまたはクリックして選択", font=("Meiryo", 14))
        self.label.pack(expand=True, fill="both")
        self.label.bind("<Button-1>", self.open_file_dialog)
        # WindowsのDnD対応
        self.drop_target_register = getattr(self, 'drop_target_register', None)
        if self.drop_target_register:
            self.drop_target_register('DND_Files')
            self.dnd_bind('<<Drop>>', self.drop)

    def open_file_dialog(self, event=None):
        file_path = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
        if file_path:
            self.on_file(file_path)

    def drop(self, event):
        files = self.tk.splitlist(event.data)
        for file_path in files:
            if file_path.lower().endswith('.apk'):
                self.on_file(file_path)
                break

def process_apk(apk_path, status_label, button):
    try:
        status_label.config(text="処理中...")
        remove_ads_from_apk(
            apk_file=Path(apk_path),
            output_dir=OUTPUT_DIR,
            modified_apk=MODIFIED_APK,
            signed_apk=SIGNED_APK,
            keystore=KEYSTORE,
            keystore_alias=KEYSTORE_ALIAS,
            keystore_pass=KEYSTORE_PASS,
            key_pass=KEY_PASS
        )
        status_label.config(text=f"完了: {SIGNED_APK}")
        messagebox.showinfo("完了", f"広告除去済みAPKを作成しました:\n{SIGNED_APK.resolve()}")
    except Exception as e:
        status_label.config(text="エラーが発生しました")
        messagebox.showerror("エラー", str(e))
    finally:
        button.config(state="normal")

def on_apk_selected(apk_path, status_label, button):
    button.config(state="disabled")
    threading.Thread(target=process_apk, args=(apk_path, status_label, button), daemon=True).start()

def main():
    root = tk.Tk()
    root.title("APK広告除去ツール")
    root.geometry("450x320")

    status_label = tk.Label(root, text="APKファイルを選択してください", font=("Meiryo", 11))
    status_label.pack(pady=10)

    # ドラッグ＆ドロップ対応フレーム
    frame = DragDropFrame(root, lambda path: on_apk_selected(path, status_label, start_button))
    frame.pack(pady=10, padx=20, fill="both", expand=True)

    # ファイル選択ボタン
    start_button = tk.Button(root, text="APKを選択", font=("Meiryo", 12),
                             command=lambda: frame.open_file_dialog())
    start_button.pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    main()