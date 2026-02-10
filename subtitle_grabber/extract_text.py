import cv2
import os
import glob
import numpy as np
from rapidocr_onnxruntime import RapidOCR
from difflib import SequenceMatcher

def is_duplicate(new_text, prev_text, threshold=0.8):
    """
    Checks if new_text is similar to prev_text based on a threshold (0.0 to 1.0).
    A threshold of 0.8 (80%) is generally suitable for subtitles.
    """
    if not prev_text:
        return False
    similarity = SequenceMatcher(None, new_text, prev_text).ratio()
    return similarity > threshold

def apply_white_mask(img, threshold=200):
    # Define lower and upper bounds for white color in BGR
    # High threshold to pick up only bright white text
    lower_white = np.array([threshold, threshold, threshold], dtype=np.uint8)
    upper_white = np.array([255, 255, 255], dtype=np.uint8)
    
    # Create the binary mask
    white_mask = cv2.inRange(img, lower_white, upper_white)
    
    # Apply the mask to the original image (optional, often just the mask or masked img is enough)
    # Using bitwise_and to show only the white parts on black background
    masked_img = cv2.bitwise_and(img, img, mask=white_mask)
    
    # Invert to black text on white background (sometimes better for OCR, but white on black works too)
    # Let's try white on black first as RapidOCR handles it well.
    return masked_img

def process_image(image_path, ocr_engine):
    print(f"Processing: {image_path}")
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not read {image_path}")
        return ""
    
    h, w, _ = img.shape
    
    # Crop bottom 25%
    crop_h = int(h * 0.25)
    start_y = h - crop_h
    roi = img[start_y:h, 0:w]
    
    # Optional: Save ROI for debug
    # cv2.imwrite(f"debug_roi_{os.path.basename(image_path)}", roi)
    
    # Apply white mask
    processed_roi = apply_white_mask(roi, threshold=180)
    
    # Optional: Save processed ROI for debug
    # cv2.imwrite(f"debug_processed_{os.path.basename(image_path)}", processed_roi)
    
    # Run OCR
    result, _ = ocr_engine(processed_roi)
    
    detected_text = []
    if result:
        for line in result:
            text = line[1]
            # Ensure confidence is a float
            try:
                confidence = float(line[2])
            except (ValueError, TypeError):
                confidence = 0.0

            # Simple confidence filter
            if confidence > 0.5:
                detected_text.append(text)
    
    return " ".join(detected_text)

def main(input_dir="images", output_file="extracted_text.txt"):
    ocr = RapidOCR()

    png_files = sorted(glob.glob(os.path.join(input_dir, "*.png")))
    if not png_files:
        print(f"No PNG files found in {input_dir}")
        return

    output_lines = []

    for png_file in png_files:
        text = process_image(png_file, ocr)
        if text:
            if not output_lines or not is_duplicate(text, output_lines[-1]):
                print(f"Extracted: {text}")
                output_lines.append(text)
            else:
                print(f"Duplicate/Similar, skipping {png_file}: {text}")
        else:
            print(f"No text found in {png_file}")

    with open(output_file, "w", encoding="utf-8") as f:
        for line in output_lines:
            f.write(line + "\n")

    print(f"\nSaved {len(output_lines)} lines to {output_file}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Extract text from screenshot images via OCR")
    parser.add_argument("--input-dir", type=str, default="images", help="Directory containing PNG screenshots")
    parser.add_argument("--output", type=str, default="extracted_text.txt", help="Output text file path")
    args = parser.parse_args()
    main(input_dir=args.input_dir, output_file=args.output)
