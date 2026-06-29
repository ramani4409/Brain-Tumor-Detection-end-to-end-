import fitz  # PyMuPDF
import io
import os
from PIL import Image

# Create output folder if it doesn't exist
output_dir = "extracted_images"
os.makedirs(output_dir, exist_ok=True)

# Path to your PDF
pdf_path = "Brain Tumor Detection [END-TO-END].pdf"

print("Opening PDF and searching for images...")
doc = fitz.open(pdf_path)
image_count = 0

for page_num in range(len(doc)):
    page = doc[page_num]
    image_list = page.get_images(full=True)
    
    for img_index, img in enumerate(image_list):
        xref = img[0]
        base_image = doc.extract_image(xref)
        image_bytes = base_image["image"]
        image_ext = base_image["ext"]
        
        # Load to PIL to save cleanly
        image = Image.open(io.BytesIO(image_bytes))
        image_count += 1
        image_path = os.path.join(output_dir, f"tumor_image_{image_count}.{image_ext}")
        image.save(image_path)

print(f"Success! Extracted {image_count} images into the '{output_dir}' folder.")