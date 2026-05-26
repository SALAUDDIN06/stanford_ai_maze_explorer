
from tkinter import Canvas as TkCanvas
from tkinter import Tk


class Canvas:
    """Simple drawing window with shapes, text, keyboard, and mouse support."""

    def __init__(self, width, height, title="Graphics Window"):
        self.width = width
        self.height = height
        self.root = Tk()
        self.root.title(title)
        self.root.resizable(False, False)

        self._canvas = TkCanvas(
            self.root,
            width=width,
            height=height,
            highlightthickness=0,
        )
        self._canvas.pack()
        self._keys = set()
        self._click = None

        self.root.bind("<KeyPress>", self._on_key_press)
        self.root.bind("<KeyRelease>", self._on_key_release)
        self._canvas.bind("<Button-1>", self._on_click)
        self._canvas.focus_set()

    def _on_key_press(self, event):
        self._keys.add(event.keysym)

    def _on_key_release(self, event):
        self._keys.discard(event.keysym)

    def _on_click(self, event):
        self._click = (event.x, event.y)

    def clear(self):
        self._canvas.delete("all")

    def create_rectangle(self, x1, y1, x2, y2, color, outline=None, width=1):
        return self._canvas.create_rectangle(
            x1,
            y1,
            x2,
            y2,
            fill=color,
            outline=color if outline is None else outline,
            width=width,
        )

    def create_oval(self, x1, y1, x2, y2, color, outline=None, width=1):
        return self._canvas.create_oval(
            x1,
            y1,
            x2,
            y2,
            fill=color,
            outline=color if outline is None else outline,
            width=width,
        )

    def create_line(self, x1, y1, x2, y2, color, width=1):
        return self._canvas.create_line(x1, y1, x2, y2, fill=color, width=width)

    def create_text(self, x, y, text, color="black", font=("Arial", 16), anchor="center"):
        return self._canvas.create_text(x, y, text=text, fill=color, font=font, anchor=anchor)

    def key_down(self, key):
        return key in self._keys

    def get_click(self):
        click = self._click
        self._click = None
        return click

    def after(self, milliseconds, callback):
        self.root.after(milliseconds, callback)

    def mainloop(self):
        self.root.mainloop()
