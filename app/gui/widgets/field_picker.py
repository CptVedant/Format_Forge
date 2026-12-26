import tkinter as tk


def field_picker(entry, groups):
    menu = tk.Menu(entry, tearoff=False)
    for group, fields in groups.items():
        submenu = tk.Menu(menu, tearoff=False)
        menu.add_cascade(label=group, menu=submenu)
        for field in fields:
            submenu.add_command(label=field, command=lambda name=field: entry.insert("insert", "{"+name+"}"))
    return menu
