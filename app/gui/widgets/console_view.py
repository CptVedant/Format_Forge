from tkinter.scrolledtext import ScrolledText


class ConsoleView(ScrolledText):
    def __init__(self, parent):
        super().__init__(parent, height=8, bg="#161616", fg="#eeeeee", state="disabled")

    def append(self, line):
        self.configure(state="normal")
        self.insert("end", line.rstrip()+"\n")
        self.see("end")
        self.configure(state="disabled")
