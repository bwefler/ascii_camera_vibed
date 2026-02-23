import cv2
import numpy as np
import sys
import time

class ASCIIConverter:
    """Convert images to ASCII art"""
    
    # ASCII characters from darkest to brightest
    ASCII_CHARS = "@%#*+=-:. "
    
    def __init__(self, width=100):
        self.width = width
    
    def resize_image(self, image, new_width=None):
        """Resize image while maintaining aspect ratio"""
        if new_width is None:
            new_width = self.width
        
        height, width = image.shape[:2]
        aspect_ratio = height / width
        
        # Adjust for character aspect ratio (characters are taller than wide)
        new_height = int(new_width * aspect_ratio * 0.55)
        
        resized = cv2.resize(image, (new_width, new_height))
        return resized
    
    def grayscale(self, image):
        """Convert image to grayscale"""
        if len(image.shape) == 3:
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return image
    
    def pixels_to_ascii(self, image):
        """Convert grayscale pixels to ASCII art"""
        pixels = np.array(image)
        
        # Normalize pixels to range [0, len(ASCII_CHARS)-1]
        max_idx = len(self.ASCII_CHARS) - 1
        pixels = (pixels / 255) * max_idx
        pixels = pixels.astype(int)

        # Invert mapping so brighter pixels map to denser characters
        ascii_str = ""
        for row in pixels:
            ascii_str += "".join([self.ASCII_CHARS[max_idx - pixel] for pixel in row])
            ascii_str += "\n"

        return ascii_str
    
    def convert_image(self, image):
        """Convert image to ASCII art"""
        resized = self.resize_image(image)
        gray = self.grayscale(resized)
        ascii_art = self.pixels_to_ascii(gray)
        return ascii_art
    
    def convert_from_file(self, filepath):
        """Convert image from file"""
        image = cv2.imread(filepath)
        if image is None:
            print(f"Error: Could not read image from {filepath}")
            return None
        return self.convert_image(image)
    
    def convert_from_camera(self, duration=10):
        """Capture and convert frames from camera in real-time"""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        print(f"Camera stream active for {duration} seconds...")
        print("Press 'q' to quit early\n")
        
        start_time = time.time()
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Error: Failed to capture frame")
                    break
                
                ascii_art = self.convert_image(frame)
                
                # Clear screen and print ASCII art
                print("\033[2J\033[H")  # ANSI clear screen
                print(ascii_art)
                
                # Check if time exceeded
                if time.time() - start_time > duration:
                    break
                
                # Check for 'q' key to quit early
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python ascii_camera.py camera [duration_seconds]")
        print("  python ascii_camera.py file <image_path>")
        print("\nExamples:")
        print("  python ascii_camera.py camera 15")
        print("  python ascii_camera.py file ~/Pictures/photo.jpg")
        sys.exit(1)
    
    mode = sys.argv[1]
    converter = ASCIIConverter(width=120)
    
    if mode == "camera":
        duration = 10
        if len(sys.argv) > 2:
            try:
                duration = float(sys.argv[2])
            except ValueError:
                print("Error: Duration must be a number")
                sys.exit(1)
        converter.convert_from_camera(duration)
    
    elif mode == "file":
        if len(sys.argv) < 3:
            print("Error: Please provide image file path")
            print("Usage: python ascii_camera.py file <image_path>")
            sys.exit(1)
        filepath = sys.argv[2]
        ascii_art = converter.convert_from_file(filepath)
        if ascii_art:
            print(ascii_art)
    
    else:
        print(f"Error: Unknown mode '{mode}'")
        print("Use 'camera' or 'file'")
        sys.exit(1)

if __name__ == "__main__":
    main()
