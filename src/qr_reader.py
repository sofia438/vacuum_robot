#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2

class QRReader:
    def __init__(self):
        rospy.init_node('qr_reader')

        self.bridge = CvBridge()
        self.detector = cv2.QRCodeDetector()

        self.image_sub = rospy.Subscriber(
            "/camera/rgb/image_raw",
            Image,
            self.image_callback,
            queue_size=1
        )

        self.pub = rospy.Publisher("/qr_result", String, queue_size=10)

        rospy.loginfo("✅ QR Reader Node Started")

    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        except Exception as e:
            rospy.logerr(e)
            return

        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Resize to improve detection
        gray = cv2.resize(gray, None, fx=1.5, fy=1.5)

        # 🔥 Adaptive threshold (CRITICAL for Gazebo QR)
        th = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            5
        )

        # Decode QR
        data, bbox, _ = self.detector.detectAndDecode(th)

        if data:
            rospy.loginfo(f"🎯 QR DETECTED: {data}")
            self.pub.publish(data)

            if bbox is not None:
                for i in range(len(bbox)):
                    pt1 = tuple(bbox[i][0].astype(int))
                    pt2 = tuple(bbox[(i + 1) % len(bbox)][0].astype(int))
                    cv2.line(frame, pt1, pt2, (0, 255, 0), 2)

        # Show thresholded image
        cv2.imshow("QR View", th)
        cv2.waitKey(1)

if __name__ == "__main__":
    try:
        QRReader()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
