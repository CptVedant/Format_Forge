from tkinter import ttk


def choice(parent, label, variable, values):
    ttk.Label(parent, text=label).pack(side="left", padx=6)
    box = ttk.Combobox(parent, textvariable=variable, values=values, state="readonly",
                       font="ForgeBody", width=max(5, max(len(str(item)) for item in values)+2))
    box.pack(side="left")
    return box


def quality_control(parent, variables, fmt):
    if fmt == "PNG":
        choice(parent, "Effort", variables["compression_effort"], list(range(10)))
    elif fmt != "Original":
        choice(parent, "Quality", variables["quality"], list(range(1, 101)))
