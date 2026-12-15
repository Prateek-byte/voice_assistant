import cv2
import mediapipe as mp
import numpy as np
import os  # For system commands (or use a specific library for volume control)

def main():
    # Initialize MediaPipe solutions for face and hands
    mp_face = mp.solutions.face_mesh
    mp_hands = mp.solutions.hands

    face_mesh = mp_face.FaceMesh(min_detection_confidence=0.5)
    hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

    # Function to mute the PC
    def mute_pc():
        # For Windows example using system command:
        os.system("nircmd.exe mutesysvolume 1")
        # Alternatively, use a Python library like pycaw for more control.
        print("PC Muted!")

    # Start capturing video
    cap = cv2.VideoCapture(0)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # Convert the frame color to RGB as required by MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process face landmarks
        face_results = face_mesh.process(rgb_frame)
        # Process hand landmarks
        hand_results = hands.process(rgb_frame)

        # Example: get lip region from face landmarks (requires further implementation)
        lips_region = None
        if face_results.multi_face_landmarks:
            for face_landmarks in face_results.multi_face_landmarks:
                # Extract specific lip landmark points (you may need to refer to MediaPipe's face mesh index mapping)
                # For simplicity, we assume lips_region is determined here
                lips_region = np.array([[landmark.x, landmark.y] for landmark in face_landmarks.landmark])[48:68]  # Example indices

        # Process hand landmarks and detect if hand is near lips
        if hand_results.multi_hand_landmarks and lips_region is not None:
            for hand_landmarks in hand_results.multi_hand_landmarks:
                # Example: get index finger tip (landmark index 8 in MediaPipe Hands)
                index_finger_tip = hand_landmarks.landmark[8]
                # Convert normalized coordinates to pixel coordinates
                h, w, _ = frame.shape
                finger_x, finger_y = int(index_finger_tip.x * w), int(index_finger_tip.y * h)
                
                # Check if the index finger tip is within the lips region (this is a simplistic check)
                # You could use cv2.pointPolygonTest if lips_region is a polygon.
                if cv2.pointPolygonTest(lips_region.astype(np.int32), (finger_x, finger_y), False) >= 0:
                    mute_pc()
                    # Optionally, break or wait for some time to avoid repeated triggers.
                    break

        cv2.imshow("Voice Assistant - Gesture Control", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
