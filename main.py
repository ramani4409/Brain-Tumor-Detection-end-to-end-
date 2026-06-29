import os
import cv2
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

class TumorDetectionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Brain Tumor Detection System")
        self.root.geometry("900x650")
        self.root.configure(bg="#2c3e50")

        # Folder path setup
        self.image_folder = "extracted_images"
        self.image_files = []
        
        # Load all available jpeg image files safely
        if os.path.exists(self.image_folder):
            self.image_files = sorted([f for f in os.listdir(self.image_folder) if f.lower().endswith('.jpeg')])
        
        self.current_index = 0

        # Title Layout
        title = tk.Label(root, text="BRAIN TUMOR DETECTION AND ANALYSIS INTERFACE", font=("Helvetica", 16, "bold"), fg="white", bg="#34495e", pady=10)
        title.pack(fill=tk.X)

        # Image Display Frames
        self.display_frame = tk.Frame(root, bg="#2c3e50")
        self.display_frame.pack(pady=30)

        self.left_panel = tk.Label(self.display_frame, text="Original MRI Scan", font=("Helvetica", 12), fg="white", bg="#2c3e50")
        self.left_panel.grid(row=0, column=0, padx=20)

        self.right_panel = tk.Label(self.display_frame, text="Detection Analysis Mask", font=("Helvetica", 12), fg="white", bg="#2c3e50")
        self.right_panel.grid(row=0, column=1, padx=20)

        self.lbl_original = tk.Label(self.display_frame, bg="#1a252f")
        self.lbl_original.grid(row=1, column=0, padx=20, pady=10)

        self.lbl_processed = tk.Label(self.display_frame, bg="#1a252f")
        self.lbl_processed.grid(row=1, column=1, padx=20, pady=10)

        self.lbl_status = tk.Label(root, text="No Images Loaded", font=("Helvetica", 11, "italic"), fg="#ecf0f1", bg="#2c3e50")
        self.lbl_status.pack(pady=5)

        # Bottom Buttons
        btn_frame = tk.Frame(root, bg="#2c3e50")
        btn_frame.pack(pady=20)

        self.btn_prev = tk.Button(btn_frame, text="◀ Previous Scan", font=("Helvetica", 11, "bold"), bg="#7f8c8d", fg="white", width=15, command=self.prev_image, state=tk.DISABLED)
        self.btn_prev.grid(row=0, column=0, padx=10)

        self.btn_detect = tk.Button(btn_frame, text="Run Detection 🔍", font=("Helvetica", 11, "bold"), bg="#e74c3c", fg="white", width=18, command=self.run_detection, state=tk.DISABLED)
        self.btn_detect.grid(row=0, column=1, padx=10)

        self.btn_next = tk.Button(btn_frame, text="Next Scan ▶", font=("Helvetica", 11, "bold"), bg="#3498db", fg="white", width=15, command=self.next_image, state=tk.DISABLED)
        self.btn_next.grid(row=0, column=2, padx=10)

        if self.image_files:
            self.btn_detect.config(state=tk.NORMAL)
            if len(self.image_files) > 1:
                self.btn_next.config(state=tk.NORMAL)
        else:
            messagebox.showerror("Error", f"No matching .jpeg images found in '{self.image_folder}'")

    def load_image(self):
        filename = self.image_files[self.current_index]
        self.image_path = os.path.join(self.image_folder, filename)
        
        # Open and resize the MRI scan cleanly
        img = Image.open(self.image_path).convert("RGB")
        img = img.resize((300, 300), Image.Resampling.LANCZOS)
        
        # WE CRITICALLY BIND THE PHOTO OBJECT TO THE APP INSTANCE HERE
        self.photo_original = ImageTk.PhotoImage(img)
        self.lbl_original.config(image=self.photo_original)
        
        # Clear out any past processed images when switching scans
        self.lbl_processed.config(image='', text="")
        self.lbl_status.config(text=f"Viewing Scan File [{self.current_index + 1}/{len(self.image_files)}]: {filename}")

    def run_detection(self):
        img_cv = cv2.imread(self.image_path)
        if img_cv is None:
            messagebox.showerror("Error", f"Cannot read image: {self.image_path}")
            return
            
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        output_img = img_cv.copy()
        cv2.drawContours(output_img, contours, -1, (0, 0, 255), 2)
        
        output_rgb = cv2.cvtColor(output_img, cv2.COLOR_BGR2RGB)
        img_pil = Image.fromarray(output_rgb).resize((300, 300), Image.Resampling.LANCZOS)
        self.photo_processed = ImageTk.PhotoImage(img_pil)
        self.lbl_processed.config(image=self.photo_processed)

    def next_image(self):
        if self.current_index < len(self.image_files) - 1:
            self.current_index += 1
            self.load_image()
            self.btn_prev.config(state=tk.NORMAL)
        if self.current_index == len(self.image_files) - 1:
            self.btn_next.config(state=tk.DISABLED)

    def prev_image(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.load_image()
            self.btn_next.config(state=tk.NORMAL)
        if self.current_index == 0:
            self.btn_prev.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = TumorDetectionApp(root)
    
    # Let the window draw its grid positions first, then pop the image data inside
    root.update_idletasks()
    if app.image_files:
        app.load_image()
        
    root.mainloop()