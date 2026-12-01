import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from football_db_cli import DEFAULT_DATABASE, TABLES, quote_identifier


LSU_PURPLE = "#461D7C"
LSU_GOLD = "#FDD023"
APP_BACKGROUND = "#F8F5EC"


INTERFACES = [
    ("Program Administrator", ["Admin"]),
    ("Coaching Staff", ["Coaches"]),
    ("Player Services", ["Players"]),
    ("Athletic Department Staff", ["Staff"]),
    ("Student Support Staff", ["Student Managers", "Student Workers"]),
]


class FootballDatabaseApp:
    def __init__(self, root, database=DEFAULT_DATABASE):
        self.root = root
        self.connection = sqlite3.connect(str(database))
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.current_table = "Admin"
        self.status = tk.StringVar(value="Ready")

        self.root.title("LSU Tigers Football Database")
        self.root.geometry("1100x680")
        self.root.minsize(820, 520)
        self.root.configure(bg=APP_BACKGROUND)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self._build_layout()
        self.show_table(self.current_table)

    def _build_layout(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TFrame", background=APP_BACKGROUND)
        style.configure(
            "Sidebar.TFrame", background=LSU_PURPLE
        )
        style.configure(
            "SidebarTitle.TLabel",
            background=LSU_PURPLE,
            foreground=LSU_GOLD,
        )
        style.configure(
            "Sidebar.TLabel", background=LSU_PURPLE, foreground="#FFFFFF"
        )
        style.configure("Logo.TLabel", background=LSU_PURPLE)
        style.configure(
            "Title.TLabel", background=APP_BACKGROUND, foreground=LSU_PURPLE
        )
        style.configure(
            "Muted.TLabel", background=APP_BACKGROUND, foreground="#655D6E"
        )
        style.configure(
            "TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 8),
            background=LSU_GOLD,
            foreground=LSU_PURPLE,
        )
        style.map(
            "TButton",
            background=[("active", "#FFE36E"), ("pressed", "#E5B900")],
            foreground=[("disabled", "#8B8293")],
        )
        style.configure(
            "Nav.TButton",
            background=LSU_PURPLE,
            foreground=LSU_GOLD,
            anchor="w",
            borderwidth=0,
        )
        style.map(
            "Nav.TButton",
            background=[("active", "#5A2A91"), ("pressed", "#35145E")],
            foreground=[("active", "#FFFFFF")],
        )
        style.configure(
            "Treeview",
            rowheight=30,
            font=("Segoe UI", 10),
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground="#292333",
        )
        style.map(
            "Treeview",
            background=[("selected", LSU_GOLD)],
            foreground=[("selected", LSU_PURPLE)],
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background=LSU_PURPLE,
            foreground=LSU_GOLD,
            padding=8,
        )

        shell = ttk.Frame(self.root, padding=18)
        shell.pack(fill="both", expand=True)

        sidebar = ttk.Frame(
            shell, width=235, padding=16, style="Sidebar.TFrame"
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        ttk.Label(
            sidebar,
            text="LSU TIGERS",
            font=("Segoe UI", 19, "bold"),
            style="SidebarTitle.TLabel",
        ).pack(
            anchor="w", pady=(8, 2)
        )
        ttk.Label(
            sidebar,
            text="FOOTBALL DATABASE",
            font=("Segoe UI", 9, "bold"),
            style="Sidebar.TLabel",
        ).pack(anchor="w", pady=(0, 24))
        logo_path = Path(__file__).with_name("assets") / "lsu_football.png"
        self.logo_image = tk.PhotoImage(file=str(logo_path)).subsample(5, 5)
        ttk.Label(sidebar, image=self.logo_image, style="Logo.TLabel").pack(
            anchor="center", pady=(0, 24)
        )
        ttk.Label(
            sidebar,
            text="INTERFACES",
            font=("Segoe UI", 9, "bold"),
            style="SidebarTitle.TLabel",
        ).pack(
            anchor="w", pady=(0, 8)
        )
        for label, tables in INTERFACES:
            ttk.Button(
                sidebar,
                text=label,
                command=lambda selected=tables: self.show_interface(selected),
                style="Nav.TButton",
            ).pack(fill="x", pady=3)

        content = ttk.Frame(shell)
        content.pack(side="left", fill="both", expand=True)
        self.title_label = ttk.Label(
            content, text="", font=("Segoe UI", 22, "bold"), style="Title.TLabel"
        )
        self.title_label.pack(anchor="w", pady=(5, 2))
        self.count_label = ttk.Label(content, text="", style="Muted.TLabel")
        self.count_label.pack(anchor="w", pady=(0, 16))
        self.switcher = ttk.Frame(content)

        actions = ttk.Frame(content)
        actions.pack(fill="x", pady=(0, 12))
        self.actions = actions
        ttk.Button(actions, text="Add record", command=self.add_record).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(actions, text="Edit selected", command=self.edit_record).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(actions, text="Delete selected", command=self.delete_record).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(actions, text="Refresh", command=self.refresh).pack(side="right")

        table_frame = ttk.Frame(content)
        table_frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table_frame, show="headings", selectmode="browse")
        vertical = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        horizontal = ttk.Scrollbar(
            table_frame, orient="horizontal", command=self.tree.xview
        )
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        self.tree.bind("<Double-1>", lambda _event: self.edit_record())

        ttk.Label(content, textvariable=self.status, style="Muted.TLabel").pack(
            anchor="w", pady=(12, 0)
        )

    def show_interface(self, tables):
        for child in self.switcher.winfo_children():
            child.destroy()
        self.switcher.pack_forget()
        if len(tables) > 1:
            self.switcher.pack(fill="x", before=self.actions)
            for table in tables:
                ttk.Button(
                    self.switcher,
                    text=table,
                    command=lambda selected=table: self.show_table(selected),
                ).pack(side="left", padx=(0, 8), pady=(0, 12))
        self.show_table(tables[0])

    def show_table(self, table):
        self.current_table = table
        self.title_label.configure(text=table)
        self.refresh()

    def refresh(self):
        table = self.current_table
        try:
            cursor = self.connection.execute(
                f"SELECT * FROM {quote_identifier(table)} "
                f"ORDER BY {quote_identifier(TABLES[table]['key'])}"
            )
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
        except sqlite3.Error as error:
            messagebox.showerror("Database error", str(error), parent=self.root)
            self.status.set("Could not load records.")
            return

        self.tree.delete(*self.tree.get_children())
        self.tree.configure(columns=columns)
        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(column, width=130, minwidth=90, stretch=True)
        for row in rows:
            self.tree.insert("", "end", values=row)
        count = len(rows)
        self.count_label.configure(
            text=f"{count} record{'s' if count != 1 else ''}"
        )
        self.status.set("Ready")

    def _record_dialog(self, title, values=None):
        table = self.current_table
        fields = TABLES[table]["columns"]
        key = TABLES[table]["key"]
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.grab_set()

        body = ttk.Frame(dialog, padding=20)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text=title, font=("Segoe UI", 16, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 14)
        )
        entries = {}
        for index, (name, _kind) in enumerate(fields, start=1):
            ttk.Label(body, text=name).grid(
                row=index, column=0, sticky="w", padx=(0, 18), pady=5
            )
            entry = ttk.Entry(body, width=38)
            entry.grid(row=index, column=1, sticky="ew", pady=5)
            if values is not None:
                entry.insert(0, "" if values.get(name) is None else str(values[name]))
            if values is not None and name == key:
                entry.state(["readonly"])
            entries[name] = entry

        def save():
            try:
                parsed = {}
                for name, kind in fields:
                    if values is not None and name == key:
                        continue
                    value = entries[name].get().strip()
                    if not value:
                        raise ValueError(f"{name} cannot be blank.")
                    if kind in ("integer", "employee_id", "student_id"):
                        try:
                            value = int(value)
                        except ValueError:
                            raise ValueError(f"{name} must be a whole number.") from None
                        if kind in ("employee_id", "student_id") and value < 1:
                            raise ValueError(f"{name} must be at least 1.")
                        if kind == "integer" and value < 0:
                            raise ValueError(f"{name} cannot be negative.")
                    parsed[name] = value
                self._save_record(table, parsed, values)
            except ValueError as error:
                messagebox.showerror("Check your entries", str(error), parent=dialog)
                return
            except sqlite3.IntegrityError as error:
                self.connection.rollback()
                messagebox.showerror(
                    "Record could not be saved",
                    self._integrity_message(error),
                    parent=dialog,
                )
                return
            except sqlite3.Error as error:
                self.connection.rollback()
                messagebox.showerror("Database error", str(error), parent=dialog)
                return
            dialog.destroy()
            self.refresh()
            self.status.set("Record saved.")

        buttons = ttk.Frame(body)
        buttons.grid(row=len(fields) + 1, column=0, columnspan=2, sticky="e", pady=(16, 0))
        ttk.Button(buttons, text="Cancel", command=dialog.destroy).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(buttons, text="Save", command=save).pack(side="right")
        dialog.bind("<Return>", lambda _event: save())
        dialog.bind("<Escape>", lambda _event: dialog.destroy())
        first_editable = next(
            (entry for name, entry in entries.items() if not (values and name == key)),
            None,
        )
        if first_editable is not None:
            first_editable.focus_set()

    def _save_record(self, table, parsed, old_values):
        if old_values is None:
            names = list(parsed)
            sql = (
                f"INSERT INTO {quote_identifier(table)} "
                f"({', '.join(quote_identifier(name) for name in names)}) "
                f"VALUES ({', '.join('?' for _ in names)})"
            )
            self.connection.execute(sql, tuple(parsed[name] for name in names))
        else:
            key = TABLES[table]["key"]
            names = list(parsed)
            sql = (
                f"UPDATE {quote_identifier(table)} SET "
                f"{', '.join(f'{quote_identifier(name)} = ?' for name in names)} "
                f"WHERE {quote_identifier(key)} = ?"
            )
            self.connection.execute(
                sql, tuple(parsed[name] for name in names) + (old_values[key],)
            )
        self.connection.commit()

    @staticmethod
    def _integrity_message(error):
        message = str(error).lower()
        if "foreign key" in message:
            return "A referenced record does not exist or is required by another record."
        if "unique" in message or "primary key" in message:
            return "That record ID already exists or is in use."
        return str(error)

    def _selected_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo(
                "Select a record", "Choose a record in the table first.", parent=self.root
            )
            return None
        columns = self.tree["columns"]
        values = self.tree.item(selected[0], "values")
        return dict(zip(columns, values))

    def add_record(self):
        self._record_dialog(f"Add {self.current_table} record")

    def edit_record(self):
        values = self._selected_record()
        if values is not None:
            self._record_dialog(f"Edit {self.current_table} record", values)

    def delete_record(self):
        values = self._selected_record()
        if values is None:
            return
        key = TABLES[self.current_table]["key"]
        if not messagebox.askyesno(
            "Delete record",
            f"Delete {self.current_table} record {key} = {values[key]}?",
            parent=self.root,
        ):
            return
        try:
            cursor = self.connection.execute(
                f"DELETE FROM {quote_identifier(self.current_table)} "
                f"WHERE {quote_identifier(key)} = ?",
                (values[key],),
            )
            self.connection.commit()
        except sqlite3.Error as error:
            self.connection.rollback()
            messagebox.showerror("Database error", str(error), parent=self.root)
            return
        if cursor.rowcount == 0:
            self.status.set("No matching record was found.")
        else:
            self.status.set("Record deleted.")
        self.refresh()

    def close(self):
        self.connection.close()
        self.root.destroy()


def main():
    root = tk.Tk()
    FootballDatabaseApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
