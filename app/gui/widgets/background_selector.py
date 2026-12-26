from app.gui.widgets.quality_control import choice


def background_selector(parent, variable):
    choice(parent, "Background", variable, ["White", "Black"])
