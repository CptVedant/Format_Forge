import tkinter as tk


def field_picker(entry, groups):
    menu = tk.Menu(entry, tearoff=False)
    separate = tk.BooleanVar(master=entry, value=False)
    menu.add_checkbutton(label="Add _ between fields", variable=separate)
    menu.add_separator()

    def insert(name):
        index = entry.index("insert")
        pattern = entry.get()
        token = "{" + name + "}"
        if separate.get():
            if pattern[:index].endswith("}"):
                token = "_" + token
            if pattern[index:].startswith("{"):
                token += "_"
        entry.insert(index, token)
        entry.icursor(index + len(token))

    for group, fields in groups.items():
        submenu = tk.Menu(menu, tearoff=False)
        menu.add_cascade(label=group, menu=submenu)
        for field in fields:
            submenu.add_command(label=field, command=lambda name=field: insert(name))
    return menu
