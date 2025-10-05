import cv2
import mediapipe as mp
import numpy as np
import time
import os
import sys

# -------------------------------
# 1. Initialize MediaPipe Modules
# -------------------------------
mp_pose = mp.solutions.pose
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5)
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2, min_detection_confidence=0.7)

# -------------------------------
# 2. Get Gown Image Path from Command Line
# -------------------------------
if len(sys.argv) < 2:
    print("Usage: python gown.py path_to_gown_image")
    exit()

gown_path = sys.argv[1]

if not os.path.isfile(gown_path):
    print(f"Error: Gown image file does not exist: {gown_path}")
    exit()

gown = cv2.imread(gown_path, cv2.IMREAD_UNCHANGED)
if gown is None:
    print("Error reading gown image! Exiting...")
    exit()

# Ensure alpha channel
if gown.shape[2] != 4:
    alpha = np.ones((gown.shape[0], gown.shape[1], 1), dtype=gown.dtype) * 255
    gown = np.concatenate([gown, alpha], axis=2)

# -------------------------------
# 3. Open Webcam
# -------------------------------
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Cannot open camera! Exiting...")
    exit()

# -------------------------------
# Enable fullscreen window with delay
# -------------------------------
cv2.namedWindow("Gown Try-On + Landmarks", cv2.WINDOW_NORMAL)
cv2.setWindowProperty("Gown Try-On + Landmarks", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
time.sleep(0.5)  # Short delay to allow window to initialize

# -------------------------------
# 4. Buttons for Scaling + Vertical + Screenshot
# -------------------------------
button_w, button_h = 100, 40
spacing = 8
scale_w, scale_h = 1.0, 1.0
vertical_offset = 0
cooldown = 0.3
last_tap_time = 0
button_color = (128, 0, 128)
hover_color = (180, 0, 180)

# Top row buttons
buttons = {
    "Height+": (10, 10, 10 + button_w, 10 + button_h),
    "Height-": (10 + (button_w + spacing), 10, 10 + 2*button_w + spacing, 10 + button_h),
    "Width+":  (10 + 2*(button_w + spacing), 10, 10 + 3*button_w + 2*spacing, 10 + button_h),
    "Width-":  (10 + 3*(button_w + spacing), 10, 10 + 4*button_w + 3*spacing, 10 + button_h),
    "Up+":     (10 + 4*(button_w + spacing), 10, 10 + 5*button_w + 4*spacing, 10 + button_h),
    "Down+":   (10 + 5*(button_w + spacing), 10, 10 + 6*button_w + 5*spacing, 10 + button_h),
}

# Screenshot counter + save directory
screenshot_counter = 1
save_dir = r'D:\DressTrailAppBackend\screenshots\gowns'

# Ensure the save directory exists
os.makedirs(save_dir, exist_ok=True)

# Variables for showing message
screenshot_message = ""
message_time = 0

# -------------------------------
# 5. Overlay Gown Function
# -------------------------------
def overlay_gown(frame, gown_img, landmarks, scale_w=1.0, scale_h=1.0, vertical_offset=0):
    h, w, _ = frame.shape
    try:
        left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
        left_knee = landmarks[mp_pose.PoseLandmark.LEFT_KNEE]
        right_knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE]

        lx, ly = int(left_shoulder.x * w), int(left_shoulder.y * h)
        rx, ry = int(right_shoulder.x * w), int(right_shoulder.y * h)
        lknee_y = int(left_knee.y * h)
        rknee_y = int(right_knee.y * h)

        mid_x = (lx + rx) // 2
        top_y = (ly + ry) // 2 + vertical_offset
        gown_bottom_y = max(lknee_y, rknee_y)

        gown_height = int((gown_bottom_y - top_y) * 1.3 * scale_h)
        gown_width = int(gown_height / 2 + abs(rx - lx) * scale_w)

        if gown_width <= 0 or gown_height <= 0:
            return frame

        gown_resized = cv2.resize(gown_img, (gown_width, gown_height), interpolation=cv2.INTER_AREA)

        x_start = max(mid_x - gown_width // 2, 0)
        y_start = max(top_y, 0)
        x_end = min(x_start + gown_width, w)
        y_end = min(y_start + gown_height, h)

        gown_crop = gown_resized[:y_end - y_start, :x_end - x_start]
        alpha_s = gown_crop[:, :, 3] / 255.0
        alpha_l = 1.0 - alpha_s

        for c in range(3):
            frame[y_start:y_end, x_start:x_end, c] = (
                alpha_s * gown_crop[:, :, c] +
                alpha_l * frame[y_start:y_end, x_start:x_end, c]
            )
    except Exception as e:
        print("Gown overlay error:", e)

    return frame

# -------------------------------
# 6. Main Loop
# -------------------------------
while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame")
        break

    h, w, _ = frame.shape
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    clean_frame = frame.copy()

    results_pose = pose.process(frame_rgb)
    results_hands = hands.process(frame_rgb)

    # Overlay gown
    if results_pose.pose_landmarks:
        clean_frame = overlay_gown(clean_frame, gown, results_pose.pose_landmarks.landmark, scale_w, scale_h, vertical_offset)
        frame = overlay_gown(frame, gown, results_pose.pose_landmarks.landmark, scale_w, scale_h, vertical_offset)
        mp_draw.draw_landmarks(frame, results_pose.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    # Hand interaction
    fingertip_x, fingertip_y = None, None
    if results_hands.multi_hand_landmarks:
        for hand_landmarks in results_hands.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            index_tip = hand_landmarks.landmark[8]
            fingertip_x = int(index_tip.x * w)
            fingertip_y = int(index_tip.y * h)

            if time.time() - last_tap_time > cooldown:
                for name, (bx1, by1, bx2, by2) in buttons.items():
                    if bx1 <= fingertip_x <= bx2 and by1 <= fingertip_y <= by2:
                        if name == "Height+":
                            scale_h += 0.05
                        elif name == "Height-":
                            scale_h = max(0.1, scale_h - 0.05)
                        elif name == "Width+":
                            scale_w += 0.05
                        elif name == "Width-":
                            scale_w = max(0.1, scale_w - 0.05)
                        elif name == "Up+":
                            vertical_offset -= 5
                        elif name == "Down+":
                            vertical_offset += 5
                        elif name == "Screenshot":
                            try:
                                filename = os.path.join(save_dir, f"gownstyle{screenshot_counter}.png")
                                success = cv2.imwrite(filename, clean_frame)
                                if success:
                                    print(f"Screenshot saved as {filename}")
                                    screenshot_message = "Screenshot saved successfully!"
                                    message_time = time.time()
                                    screenshot_counter += 1
                                else:
                                    print(f"Failed to save screenshot: {filename}")
                            except Exception as e:
                                print(f"Screenshot error: {e}")
                        last_tap_time = time.time()
                        break

    # Screenshot button (middle-right)
    buttons["Screenshot"] = (
        w - button_w - 10,
        h // 2 - button_h // 2,
        w - 10,
        h // 2 + button_h // 2
    )

    # Draw buttons
    for name, (bx1, by1, bx2, by2) in buttons.items():
        color = button_color
        if fingertip_x is not None and fingertip_y is not None:
            if bx1 <= fingertip_x <= bx2 and by1 <= fingertip_y <= by2:
                color = hover_color
        cv2.rectangle(frame, (bx1, by1), (bx2, by2), color, -1)
        cv2.putText(frame, name, (bx1 + 8, by1 + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # Show screenshot message for 2 seconds
    if screenshot_message and time.time() - message_time < 2:
        cv2.putText(frame, screenshot_message, (w // 2 - 150, h - 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 139), 2)  # Dark blue

    cv2.imshow("Gown Try-On + Landmarks", frame)

    # Keyboard shortcuts
    key = cv2.waitKey(1) & 0xFF
    if key == ord('s'):
        try:
            filename = os.path.join(save_dir, f"gownstyle{screenshot_counter}.png")
            success = cv2.imwrite(filename, clean_frame)
            if success:
                print(f"Screenshot saved as {filename}")
                screenshot_message = "Screenshot saved successfully!"
                message_time = time.time()
                screenshot_counter += 1
            else:
                print(f"Failed to save screenshot: {filename}")
        except Exception as e:
            print(f"Screenshot error: {e}")
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
