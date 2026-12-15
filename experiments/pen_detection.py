# Required libraries:
# pip install opencv-python mediapipe pyautogui

import cv2
import time
import subprocess
import numpy as np

# Global process handle for Notepad
notepad_proc = None

# Function to detect pen-like line segments in an image
def detect_pens(img):
    # Convert to grayscale and blur
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)

    # Edge detection
    edges = cv2.Canny(blurred, 50, 150)

    # Probabilistic Hough line transform
    lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100,
                            minLineLength=120, maxLineGap=10)

    if lines is None:
        return 0

    # Cluster line midpoints to count distinct pens
    clusters = []  # list of cluster centroids
    for l in lines:
        x1, y1, x2, y2 = l[0]
        length = np.hypot(x2 - x1, y2 - y1)
        if length < 100:
            continue
        # compute midpoint
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        # associate with existing cluster or create new
        assigned = False
        for i, (cx, cy, count) in enumerate(clusters):
            if np.hypot(mx - cx, my - cy) < 50:  # within 50px
                # update centroid
                new_cx = (cx * count + mx) / (count + 1)
                new_cy = (cy * count + my) / (count + 1)
                clusters[i] = (new_cx, new_cy, count + 1)
                assigned = True
                break
        if not assigned:
            clusters.append((mx, my, 1))

    return len(clusters)

def main():
    global notepad_proc
    # Main loop: periodically listen for 5-second windows
    cap = cv2.VideoCapture(0)

    try:
        while True:
            start_time = time.time()
            counts = []

            # Capture frames for 5 seconds
            while time.time() - start_time < 5:
                success, frame = cap.read()
                if not success:
                    continue

                pens = detect_pens(frame)
                counts.append(pens)

                # Optionally display count on frame
                cv2.putText(frame, f"Pens: {pens}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.imshow("Pen Detector", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    raise KeyboardInterrupt

            # Decide on the dominant pen count
            if counts:
                dominant = max(set(counts), key=counts.count)
                print(f"Detected {dominant} pens")

                if dominant == 1:
                    # Open Notepad if not already open
                    if notepad_proc is None or notepad_proc.poll() is not None:
                        notepad_proc = subprocess.Popen(['notepad.exe'])
                        print("Opened Notepad")
                elif dominant == 2:
                    # Close Notepad if it's open
                    if notepad_proc is not None and notepad_proc.poll() is None:
                        notepad_proc.terminate()
                        print("Closed Notepad")
            else:
                print("No pens detected in this interval.")

            # Short delay before next cycle
            time.sleep(1)

    except KeyboardInterrupt:
        print("Exiting...")

    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
