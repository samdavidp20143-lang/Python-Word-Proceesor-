import tkinter as tk
from tkinter import filedialog, colorchooser, messagebox
from tkinter import font as tkfont

class WordProcessor:
    def __init__(self, root):
        self.root = root
        self.root.title("SamWord TXT Editor Pro")
        self.root.geometry("1000x650")

        self.file_path = None

        # DEFAULT FONT
        self.current_font_family = "Arial"
        self.current_font_size = 12

        # TOP TOOLBAR
        toolbar = tk.Frame(root)
        toolbar.pack(fill="x")

        # FONT FAMILY DROPDOWN
        self.font_var = tk.StringVar(value=self.current_font_family)
        font_list = sorted(tkfont.families())

        font_menu = tk.OptionMenu(toolbar, self.font_var, *font_list, command=self.change_font_family)
        font_menu.pack(side="left")

        # FONT SIZE
        self.size_var = tk.IntVar(value=self.current_font_size)
        size_menu = tk.OptionMenu(toolbar, self.size_var, *list(range(8, 50)), command=self.change_font_size)
        size_menu.pack(side="left")

        # BUTTONS
        tk.Button(toolbar, text="B", command=self.make_bold).pack(side="left")
        tk.Button(toolbar, text="I", command=self.make_italic).pack(side="left")
        tk.Button(toolbar, text="U", command=self.make_underline).pack(side="left")
        tk.Button(toolbar, text="Color", command=self.change_color).pack(side="left")

        # TEXT AREA
        self.text = tk.Text(root, undo=True, wrap="word")
        self.text.pack(fill="both", expand=True)

        # SCROLLBAR
        scrollbar = tk.Scrollbar(self.text)
        scrollbar.pack(side="right", fill="y")
        self.text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.text.yview)

        # MENU
        menu = tk.Menu(root)
        root.config(menu=menu)

        # FILE MENU
        file_menu = tk.Menu(menu, tearoff=0)
        menu.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_file)
        file_menu.add_command(label="Open (.txt)", command=self.open_file)
        file_menu.add_command(label="Save (.txt)", command=self.save_file)
        file_menu.add_command(label="Save As (.txt)", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=root.quit)

        # EDIT MENU
        edit_menu = tk.Menu(menu, tearoff=0)
        menu.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.undo)
        edit_menu.add_command(label="Redo", command=self.redo)
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=lambda: self.text.event_generate("<<Cut>>"))
        edit_menu.add_command(label="Copy", command=lambda: self.text.event_generate("<<Copy>>"))
        edit_menu.add_command(label="Paste", command=lambda: self.text.event_generate("<<Paste>>"))
        edit_menu.add_command(label="Select All", command=self.select_all)

        # STATUS BAR
        self.status = tk.Label(root, text="Words: 0", anchor="e")
        self.status.pack(fill="x")

        self.text.bind("<KeyRelease>", self.update_word_count)

    # FILE FUNCTIONS
    def new_file(self):
        self.text.delete(1.0, tk.END)
        self.file_path = None

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if path:
            with open(path, "r", encoding="utf-8") as file:
                self.text.delete(1.0, tk.END)
                self.text.insert(tk.END, file.read())
            self.file_path = path

    def save_file(self):
        if self.file_path:
            with open(self.file_path, "w", encoding="utf-8") as file:
                file.write(self.text.get(1.0, tk.END))
        else:
            self.save_as()

    def save_as(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt",
                                            filetypes=[("Text Files", "*.txt")])
        if path:
            self.file_path = path
            self.save_file()

    # EDIT FUNCTIONS
    def undo(self):
        try:
            self.text.edit_undo()
        except:
            pass

    def redo(self):
        try:
            self.text.edit_redo()
        except:
            pass

    def select_all(self):
        self.text.tag_add("sel", "1.0", "end")

    # FONT FUNCTIONS
    def change_font_family(self, value):
        self.current_font_family = value
        self.apply_current_font()

    def change_font_size(self, value):
        self.current_font_size = int(value)
        self.apply_current_font()

    def apply_current_font(self):
        try:
            start = self.text.index("sel.first")
            end = self.text.index("sel.last")

            current_tags = self.text.tag_names("sel.first")

            weight = "bold" if "bold" in current_tags else "normal"
            slant = "italic" if "italic" in current_tags else "roman"
            underline = 1 if "underline" in current_tags else 0

            new_font = tkfont.Font(
                family=self.current_font_family,
                size=self.current_font_size,
                weight=weight,
                slant=slant,
                underline=underline
            )

            self.text.tag_add("fontstyle", start, end)
            self.text.tag_config("fontstyle", font=new_font)

        except:
            messagebox.showerror("Error", "Select text first!")

    # STYLE TOGGLES (FIXED)
    def toggle_style(self, tag, option):
        try:
            start = self.text.index("sel.first")
            end = self.text.index("sel.last")

            if tag in self.text.tag_names("sel.first"):
                self.text.tag_remove(tag, start, end)
            else:
                self.text.tag_add(tag, start, end)

            self.update_style()

        except:
            messagebox.showerror("Error", "Select text first!")

    def make_bold(self):
        self.toggle_style("bold", "bold")

    def make_italic(self):
        self.toggle_style("italic", "italic")

    def make_underline(self):
        self.toggle_style("underline", "underline")

    def update_style(self):
        try:
            start = self.text.index("sel.first")

            tags = self.text.tag_names(start)

            weight = "bold" if "bold" in tags else "normal"
            slant = "italic" if "italic" in tags else "roman"
            underline = 1 if "underline" in tags else 0

            new_font = tkfont.Font(
                family=self.current_font_family,
                size=self.current_font_size,
                weight=weight,
                slant=slant,
                underline=underline
            )

            self.text.tag_config("bold", font=new_font)
            self.text.tag_config("italic", font=new_font)
            self.text.tag_config("underline", font=new_font)

        except:
            pass

    def change_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.text.tag_add("color", "sel.first", "sel.last")
            self.text.tag_config("color", foreground=color)

    # WORD COUNT
    def update_word_count(self, event=None):
        text = self.text.get(1.0, tk.END)
        words = len(text.split())
        self.status.config(text=f"Words: {words}")

# RUN
root = tk.Tk()
app = WordProcessor(root)
root.mainloop()
