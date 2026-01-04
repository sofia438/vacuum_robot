#!/usr/bin/env python3
import rospy
import yaml
import math
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from std_msgs.msg import String
from tf.transformations import quaternion_from_euler

class TaskManager:
    def __init__(self):
        rospy.init_node("task_manager")

        self.mission_file = rospy.get_param("~mission_file",
            "/home/safia/robotg_ws/src/vacuum_robot/config/mission.yaml")

        with open(self.mission_file, "r") as f:
            self.mission = yaml.safe_load(f)

        self.rooms = self.mission["rooms"]
        self.current_room_index = 0
        self.current_qr = None
        self.report = {}

        rospy.Subscriber("/qr_result", String, self.qr_callback)

        self.move_client = actionlib.SimpleActionClient(
            "move_base", MoveBaseAction)
        rospy.loginfo("⏳ Waiting for move_base...")
        self.move_client.wait_for_server()
        rospy.loginfo("✅ move_base connected")

        rospy.sleep(2)
        self.run()

    def qr_callback(self, msg):
        self.current_qr = msg.data

    def send_goal(self, x, y, yaw):
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        goal.target_pose.header.stamp = rospy.Time.now()

        q = quaternion_from_euler(0, 0, yaw)
        goal.target_pose.pose.position.x = x
        goal.target_pose.pose.position.y = y
        goal.target_pose.pose.orientation.x = q[0]
        goal.target_pose.pose.orientation.y = q[1]
        goal.target_pose.pose.orientation.z = q[2]
        goal.target_pose.pose.orientation.w = q[3]

        self.move_client.send_goal(goal)
        finished = self.move_client.wait_for_result(rospy.Duration(60))

        return finished and self.move_client.get_state() == 3

    def run(self):
        while not rospy.is_shutdown() and self.current_room_index < len(self.rooms):
            room = self.rooms[self.current_room_index]
            rospy.loginfo(f"➡️ Going to {room} entry")

            entry = self.mission[room]["entry_goal"]
            success = self.send_goal(entry["x"], entry["y"], entry["theta"])

            if not success:
                self.report[room] = "FAIL_NAV"
                self.current_room_index += 1
                continue

            rospy.sleep(2)
            self.current_qr = None
            rospy.loginfo("📷 Waiting for QR...")

            timeout = rospy.Time.now() + rospy.Duration(10)
            while rospy.Time.now() < timeout and self.current_qr is None:
                rospy.sleep(0.2)

            expected = self.mission[room]["qr_expected"]

            if self.current_qr != expected:
                rospy.logwarn(f"❌ QR mismatch or not detected in {room}")
                self.report[room] = "SKIPPED_QR"
                self.current_room_index += 1
                continue

            rospy.loginfo(f"✅ QR verified for {room}")
            rospy.loginfo(f"🧹 Cleaning {room}")

            for wp in self.mission[room]["cleaning_goals"]:
                self.send_goal(wp["x"], wp["y"], wp["theta"])
                rospy.sleep(1)

            self.report[room] = "CLEANED"
            self.current_room_index += 1

        rospy.loginfo("🏁 MISSION COMPLETE")
        rospy.loginfo("📋 FINAL REPORT:")
        for r, s in self.report.items():
            rospy.loginfo(f"{r}: {s}")

if __name__ == "__main__":
    TaskManager()
