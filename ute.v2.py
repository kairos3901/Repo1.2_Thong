from client_lib import GetStatus, GetSeg, AVControl, CloseSocket
import cv2
import numpy as np
import math

count = 0

CHECKPOINT = 160

def AngCal(segment_image):
    hsv = cv2.cvtColor(segment_image, cv2.COLOR_BGR2HSV)

    lower_pink = np.array([140, 50, 50])
    upper_pink = np.array([170, 255, 255])
    mask = cv2.inRange(hsv, lower_pink, upper_pink)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    max_area = 0
    pink_lane = None

    for contour in contours:
        area = cv2.contourArea(contour)
        if area > max_area:
            max_area = area
            pink_lane = contour

    if pink_lane is not None:
        M = cv2.moments(pink_lane)
        if M["m00"] != 0:
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])
             # Tính toán vị trí giữa thực tế của làn đườn

            lane_center = segment_image.shape[1] // 2

            # Điều chỉnh hệ số để cua mượt hơn
            steering_factor = 0.16

            # Kiểm tra xem xe có trong làn đường không
            in_lane = abs(cx - lane_center) <= segment_image.shape[1] // 4

            # Tính toán góc dựa trên sự khác biệt giữa vị trí trọng tâm và vị trí của làn đường
            angle = (cx - lane_center) * steering_factor

            # Áp dụng sự điều chỉnh để xử lý đoạn khúc cua sớm hơn
            if not in_lane:
                angle += steering_factor * (cx - lane_center)


            return angle
    return 0



if __name__ == "__main__":
    try:
        while True:
            state = GetStatus()
            segment_image = GetSeg()
            print(segment_image.shape)
            cv2.imshow('segment_image', segment_image)

            angle = AngCal(segment_image)
            a = angle
            if angle != 0:
                # Giảm tốc độ trước khi cua
                AVControl(speed=25, angle=angle)
            else:
                # Duy trì tốc độ mục tiêu trước khi cua
                AVControl(speed=35, angle=angle)
            print(state)
            key = cv2.waitKey(1)
            if key == ord('q'):
                break

    finally:
        print('Closing socket')
        CloseSocket()

# Updated 05/13/2026 10:54:11
