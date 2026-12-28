import csv
import rosbag2_py
from rclpy.serialization import deserialize_message
from nav_msgs.msg import Odometry

reader = rosbag2_py.SequentialReader()
reader.open(
    rosbag2_py.StorageOptions(
        uri="/home/el_roi/results/mh01/odometry_record",
        storage_id="mcap"
    ),
    rosbag2_py.ConverterOptions("cdr", "cdr")
)

output = "/home/el_roi/results/mh01/vio_trajectory.csv"
count = 0

with open(output, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["timestamp", "x", "y", "z", "qx", "qy", "qz", "qw"])

    while reader.has_next():
        topic, data, _ = reader.read_next()
        if topic != "/odometry":
            continue

        msg = deserialize_message(data, Odometry)
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9

        writer.writerow([stamp, p.x, p.y, p.z, q.x, q.y, q.z, q.w])
        count += 1

print(f"Extracted {count} poses using message timestamps.")
print(f"Saved: {output}")
