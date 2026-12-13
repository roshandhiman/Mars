import subprocess
import threading
import tkinter as tk

proc = subprocess.Popen(
    ["java", "-cp", ".:lib/mysql-connector-j-26.10.0.jar", "Mars"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    text=True, bufsize=1
)

window = tk.Tk()
window.title("MARS")
window.geometry("500x700")
window.configure(bg="black")

chat = tk.Text(window, bg="black", fg="white", font=("Arial", 14), height=15, wrap="word")
chat.pack(padx=20, pady=(20, 5), fill="both", expand=True)

input_box = tk.Entry(window, bg="black", fg="white", insertbackground="white", font=("Arial", 14))
input_box.pack(padx=20, pady=10, fill="x")

def send_message(event=None):
    user = input_box.get().strip()
    if not user:
        return
    chat.insert(tk.END, "YOU -> " + user + "\n")
    chat.see(tk.END)
    input_box.delete(0, tk.END)
    proc.stdin.write(user + "\n")
    proc.stdin.flush()

def read_output():
    for line in proc.stdout:
        clean = line.rstrip("\n").removeprefix("You: ").strip()
        if clean:
            text = clean.replace("Mars: ", "MARS -> ", 1)
            window.after(0, lambda t=text: (chat.insert(tk.END, t + "\n\n"), chat.see(tk.END)))

send_button = tk.Button(window, text="SEND", command=send_message)
send_button.pack(pady=(0, 15))
input_box.bind("<Return>", send_message)

threading.Thread(target=read_output, daemon=True).start()
window.protocol("WM_DELETE_WINDOW", lambda: (proc.terminate(), window.destroy()))
input_box.focus()
window.mainloop()
