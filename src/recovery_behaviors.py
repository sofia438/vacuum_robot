#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist
import time

class Recovery:
    def __init__(self, cmd_vel_topic="/cmd_vel"):
        self.pub = rospy.Publisher(cmd_vel_topic, Twist, queue_size=10)

    def move_forward(self, meters=0.2, speed=0.15):
        twist = Twist()
        twist.linear.x = speed
        duration = abs(meters / speed)
        self._publish(twist, duration)

    def rotate(self, rad=0.5, speed=0.4):
        twist = Twist()
        twist.angular.z = speed if rad > 0 else -speed
        duration = abs(rad / speed)
        self._publish(twist, duration)

    def _publish(self, twist, duration):
        rate = rospy.Rate(10)
        start = time.time()
        while time.time() - start < duration and not rospy.is_shutdown():
            self.pub.publish(twist)
            rate.sleep()
        self.pub.publish(Twist())
