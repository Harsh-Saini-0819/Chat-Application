import socket
import threading
import tkinter as tk

from tkinter import simpledialog
from tkinter import messagebox
from tkinter import scrolledtext

SERVER_PORT = 5001


class AIMChatClient:
    def __init__(self, root):
        self.root = root
        self.root.title("AOL Instant Messenger")
        self.root.geometry("700x500")
        self.root.configure(bg="#d4d0c8")

        self.screen_name = None
        self.client_socket = None

        self.build_ui()

        self.connect_to_server()

    def build_ui(self):
        # ---------------------------
        # Faux Formatting Toolbar
        # ---------------------------
        toolbar = tk.Frame(
            self.root,
            bg="#d4d0c8",
            bd=2,
            relief="raised"
        )
        toolbar.pack(fill="x", padx=4, pady=4)

        buttons = ["A", "A", "B", "I", "U", "link"]

        for label in buttons:
            btn = tk.Button(
                toolbar,
                text=label,
                width=5,
                bg="#d4d0c8",
                relief="raised",
                bd=2,
                font=("MS Sans Serif", 8)
            )
            btn.pack(side="left", padx=2, pady=2)

        # ---------------------------
        # Chat Display
        # ---------------------------
        self.chat_area = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            bg="white",
            fg="black",
            font=("Courier", 10),
            bd=2,
            relief="sunken",
            state="disabled"
        )

        self.chat_area.pack(
            fill="both",
            expand=True,
            padx=6,
            pady=(0, 6)
        )

        self.chat_area.tag_config(
            "local_name",
            foreground="red",
            font=("Courier", 10, "bold")
        )

        self.chat_area.tag_config(
            "remote_name",
            foreground="blue",
            font=("Courier", 10, "bold")
        )

        self.chat_area.tag_config(
            "system",
            foreground="green",
            font=("Courier", 10, "bold")
        )

        # ---------------------------
        # Bottom Input Frame
        # ---------------------------
        bottom_frame = tk.Frame(
            self.root,
            bg="#d4d0c8"
        )
        bottom_frame.pack(fill="x", padx=6, pady=(0, 6))

        self.input_box = tk.Text(
            bottom_frame,
            height=3,
            font=("MS Sans Serif", 10),
            bg="white",
            bd=2,
            relief="sunken"
        )

        self.input_box.pack(
            fill="x",
            expand=True
        )

        self.input_box.bind(
            "<Return>",
            self.send_message_event
        )

    def connect_to_server(self):
        server_ip = simpledialog.askstring(
            "Connect",
            "Server IP Address:",
            parent=self.root
        )

        if not server_ip:
            self.root.destroy()
            return

        screen_name = simpledialog.askstring(
            "Screen Name",
            "Enter Screen Name:",
            parent=self.root
        )

        if not screen_name:
            self.root.destroy()
            return

        self.screen_name = screen_name

        try:
            self.client_socket = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            self.client_socket.connect(
                (server_ip, SERVER_PORT)
            )

            self.client_socket.sendall(
                self.screen_name.encode("utf-8")
            )

        except Exception as e:
            messagebox.showerror(
                "Connection Error",
                f"Unable to connect:\n{e}"
            )
            self.root.destroy()
            return

        listener = threading.Thread(
            target=self.listen_for_messages,
            daemon=True
        )
        listener.start()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.on_close
        )

    def append_system_message(self, text):
        self.chat_area.configure(state="normal")

        self.chat_area.insert(
            tk.END,
            text + "\n",
            "system"
        )

        self.chat_area.configure(state="disabled")
        self.chat_area.see(tk.END)

    def append_chat_message(self, sender, message):
        self.chat_area.configure(state="normal")

        tag = (
            "local_name"
            if sender == self.screen_name
            else "remote_name"
        )

        self.chat_area.insert(
            tk.END,
            f"{sender}: ",
            tag
        )

        self.chat_area.insert(
            tk.END,
            f"{message}\n"
        )

        self.chat_area.configure(state="disabled")
        self.chat_area.see(tk.END)

    def listen_for_messages(self):
        while True:
            try:
                data = self.client_socket.recv(4096)

                if not data:
                    raise ConnectionError

                message = data.decode("utf-8")

                if message.startswith("SYSTEM|"):
                    system_text = message.split(
                        "|",
                        1
                    )[1]

                    self.root.after(
                        0,
                        self.append_system_message,
                        system_text
                    )

                elif message.startswith("CHAT|"):
                    parts = message.split(
                        "|",
                        2
                    )

                    if len(parts) == 3:
                        sender = parts[1]
                        text = parts[2]

                        self.root.after(
                            0,
                            self.append_chat_message,
                            sender,
                            text
                        )

            except Exception:
                self.root.after(
                    0,
                    self.append_system_message,
                    "*** Connection lost ***"
                )
                break

    def send_message_event(self, event):
        self.send_message()
        return "break"

    def send_message(self):
        message = self.input_box.get(
            "1.0",
            tk.END
        ).strip()

        if not message:
            return

        try:
            self.client_socket.sendall(
                message.encode("utf-8")
            )

            self.input_box.delete(
                "1.0",
                tk.END
            )

        except Exception:
            self.append_system_message(
                "*** Unable to send message ***"
            )

    def on_close(self):
        try:
            if self.client_socket:
                self.client_socket.close()
        except Exception:
            pass

        self.root.destroy()


def main():
    root = tk.Tk()

    # Classic Win95 palette
    root.option_add("*Background", "#d4d0c8")
    root.option_add("*Button.Background", "#d4d0c8")

    AIMChatClient(root)

    root.mainloop()


if __name__ == "__main__":
    main()