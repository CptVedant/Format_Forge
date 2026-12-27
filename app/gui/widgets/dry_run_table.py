from app.gui.widgets.file_list import FileList


class DryRunTable(FileList):
    def __init__(self, parent):
        super().__init__(parent, ("Source", "Output", "Action", "Unknown fields"))

    def show_rows(self, rows):
        self.clear()
        for index, row in enumerate(rows):
            self.insert("", "end", iid=str(index), values=(
                row.subfolder / row.source.name, row.subfolder / row.output.name, row.result, ", ".join(row.missing_fields)))
