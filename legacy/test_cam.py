import cv2
import time

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise RuntimeError("Could not start camera")

while True:
    # time.sleep(0.2)
    _, output_frame = cap.read()
    cv2.imshow("display", output_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
# Destroy all the windows
cv2.destroyAllWindows()