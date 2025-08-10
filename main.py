import tkinter as tk
from ocr_enhancer import OCREnhancer

if __name__ == "__main__":
    root = tk.Tk()
    app = OCREnhancer(root)
    root.mainloop() 