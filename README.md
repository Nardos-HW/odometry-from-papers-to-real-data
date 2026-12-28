# Odometry from Papers to Real Data

University robotics assignment submission for **Introduction to Robotics and Intelligent Systems** (**Combination 24**).

## Student and Assignment Details

| Field | Value |
| :--- | :--- |
| **Student Name** | Nardos Haile |
| **Student ID** | UGR/0410/16 |
| **Course** | Introduction to Robotics and Intelligent Systems |
| **Assignment** | Odometry from Papers to Real Data |
| **Combination** | 24 |
| **Selected Papers** | Paper 9: VINS-Fusion & Paper 11: Kimera-VIO |
| **Replicated System** | VINS-Fusion (`yangfuyuan/vins_fusion_ros2`, commit `0cdd022`, 2026-03-27) |
| **Dataset Sequence** | EuRoC MAV `MH_01_easy` (monocular camera + IMU, `STEREO: 0`) |
| **Bonus Experiment** | Not completed |

## Selected Papers

1. **Paper 9 — VINS-Fusion:** T. Qin, J. Pan, S. Cao, and S. Shen, *"A General Optimization-based Framework for Local Odometry Estimation with Multiple Sensors,"* arXiv:1901.03638, 2019.
2. **Paper 11 — Kimera-VIO (Kimera):** A. Rosinol, M. Abate, Y. Chang, and L. Carlone, *"Kimera: an Open-Source Library for Real-Time Metric-Semantic Localization and Mapping,"* IEEE ICRA 2020, pp. 1689–1696 (arXiv:1910.02490).

## Project Objective

- Explain the pipelines, drift mechanisms, IMU integration roles, and failure cases (including glass-walled corridors) of visual and LiDAR odometry.
- Review and compare VINS-Fusion and Kimera-VIO using their published EuRoC benchmark results.
- Replicate VINS-Fusion on the real-world **EuRoC MAV `MH_01_easy`** sequence in ROS 2, document all configuration and compatibility steps, and report the actual experimental outcome honestly.

## Repository Structure

```text
odometry-from-papers-to-real-data/
├── .gitignore
├── README.md
├── config/
│   ├── euroc_mono_imu_config.yaml        # Monocular + IMU configuration used (STEREO: 0)
│   └── cam0_mei.yaml                     # MEI camera intrinsics referenced by config
├── patches/
│   └── vins_lyrical_fix.patch            # ROS 2 Lyrical + Ceres 2.2 compatibility patch
├── scripts/
│   └── extract_odometry.py               # Extracts /odometry messages from MCAP bag to CSV
├── results/
│   └── vio_trajectory.csv                # Raw extracted trajectory (7,460 poses — DIVERGED)
├── report/
│   ├── final_report.docx                 # Editable technical report (report version 2)
│   ├── final_report.pdf                  # Final PDF technical report (report version 2)
│   └── figures/
│       └── trajectory_divergence_diagnostic.png
└── evidence/
    ├── screenshots/
    │   ├── rviz_vins_trajectory_01.png   # Original RViz execution screenshot
    │   └── rviz_vins_trajectory_02.png   # Original RViz execution screenshot
    └── recordings/
        ├── vins_launch_and_playback.webm # Screen recording of launch/playback commands
        └── vins_init_and_rviz.webm       # Screen recording of initialization log and RViz
```

> **Note:** The EuRoC `MH_01_easy` dataset, downloaded archives, ROS 1/ROS 2 bag files (including the recorded `/odometry` MCAP bag), and ROS 2 `build/`/`install/`/`log/` directories are **not** included in this repository.

## Hardware and Software Environment

- **Computer:** HP laptop
- **CPU:** Intel Core i5-8250U @ 1.60 GHz (4 cores / 8 logical CPUs)
- **RAM:** ~7.0 GiB
- **GPU:** None (no dedicated GPU)
- **OS:** Ubuntu 26.04.1 LTS (Resolute Raccoon)
- **ROS 2:** Lyrical (`/opt/ros/lyrical`)
- **Python:** 3.14.6 (Anaconda); 3.14.4 (system `/usr/bin/python3`)
- **Libraries:** OpenCV 4.10.0, Ceres Solver 2.2.0, Eigen, glog
- **Upstream Code:** [`https://github.com/yangfuyuan/vins_fusion_ros2`](https://github.com/yangfuyuan/vins_fusion_ros2) at commit `0cdd022` (2026-03-27)

## Dataset Requirements

To reproduce the experiment locally, obtain the **EuRoC MAV `MH_01_easy`** sequence separately from the ETH Zurich ASL dataset archive and convert the ROS 1 `.bag` to a ROS 2 bag (e.g., using `rosbags-convert`). Ensure the converted bag publishes:

- `/cam0/image_raw` (`sensor_msgs/msg/Image`)
- `/imu0` (`sensor_msgs/msg/Imu`)

## Configuration Used

The experiment used [`config/euroc_mono_imu_config.yaml`](config/euroc_mono_imu_config.yaml) with [`config/cam0_mei.yaml`](config/cam0_mei.yaml):

- **Mode:** Monocular camera + IMU (`imu: 1`, `num_of_cam: 1`, runtime `STEREO: 0`)
- **Topics:** `/cam0/image_raw`, `/imu0`
- **Extrinsics / time offset:** Fixed (`estimate_extrinsic: 0`, `estimate_td: 0`, `td: 0.0`)
- **Feature tracking:** `max_cnt: 150`, `min_dist: 30`, `freq: 10`, `F_threshold: 1.0`, `flow_back: 1`
- **Optimization:** `max_solver_time: 0.04`, `max_num_iterations: 8`, `keyframe_parallax: 10.0`
- **IMU noise parameters:** `acc_n: 0.1`, `gyr_n: 0.01`, `acc_w: 0.001`, `gyr_w: 0.0001`, `g_norm: 9.81007`

## Reproducible Commands

### 1. Apply compatibility patch and build (ROS 2 Lyrical + Ceres 2.2.0)

```bash
cd ~/ros2_ws/src/vins_fusion_ros2
git checkout 0cdd022
git apply /path/to/odometry-from-papers-to-real-data/patches/vins_lyrical_fix.patch
cd ~/ros2_ws
colcon build --symlink-install
source /opt/ros/lyrical/setup.bash
source ~/ros2_ws/install/setup.bash
```

### 2. Launch VINS-Fusion

```bash
ros2 launch vins_fusion_ros2 vins_fusion_ros2.launch.py
```

### 3. Open RViz to view the trajectory

```bash
rviz2 -d ~/ros2_ws/src/vins_fusion_ros2/config/vins_rviz_config.rviz
```

### 4. Play the EuRoC `MH_01_easy` ROS 2 bag

```bash
ros2 bag play ~/datasets/MH_01_easy/ros2bag --clock --rate 0.5
```

### 5. Record `/odometry` and extract CSV poses

Because the configured `vio.csv` file remained empty during the run, `/odometry` was recorded separately:

```bash
ros2 bag record -o odometry_record --topics /odometry
```

Then extract poses using [`scripts/extract_odometry.py`](scripts/extract_odometry.py) (update the input/output paths in the script if running in a different directory):

```bash
python3 scripts/extract_odometry.py
```

## Actual Experimental Outcome

### What Worked

- Applied ROS 2 Lyrical and Ceres Solver 2.2.0 compatibility fixes (`patches/vins_lyrical_fix.patch`) and built `vins_fusion_ros2` successfully.
- Launched `vins_fusion_ros2_node` with `MH_01_easy` in monocular + IMU mode (`USE_IMU: 1`, `STEREO: 0`).
- Estimator initialized cleanly and printed:
  `Initialization complete. Switching to NON_LINEAR mode.`
- Recorded `/odometry` (`nav_msgs/msg/Odometry`) in MCAP format and extracted **7,460 poses** with message header timestamps into [`results/vio_trajectory.csv`](results/vio_trajectory.csv).
- Captured original RViz screenshots and screen recordings under `evidence/`.

### Why Valid ATE / RPE Results Are Unavailable

- **Trajectory divergence:** Although rows `0–103` remain bounded (`|p| <= 0.42 m`, duration `5.35 s`), the estimated position jumps to `179.43 m` at row `105` and grows to **`7.083 × 10¹¹ m`** by row `7459`.
- **Non-monotonic timestamps:** Two backward jumps in header timestamps were observed in the recorded CSV: **`−23.30 s`** (row `103 → 104`) and **`−184.05 s`** (row `3777 → 3778`).
- Because the trajectory diverged to physically unreasonable magnitudes, **valid full-sequence ATE and RPE metrics could not be obtained**. Invalid enormous RMSE values and misleading comparison plots are intentionally excluded. Earlier draft ATE calculation scripts are also excluded.
- [`results/vio_trajectory.csv`](results/vio_trajectory.csv) is included strictly as **raw divergent experimental output**, **not** as a valid accuracy benchmark.

## Limitations and Possible Future Work

The exact root cause of divergence was **not confirmed** experimentally. Potential factors to investigate in future work (without claiming any as a confirmed cause):

- Ensuring strict single-pass, monotonic bag playback without restarts or loops during recording.
- Verifying camera/IMU calibration (`cam0_mei.yaml` vs. pinhole model, `body_T_cam0` conventions, IMU noise parameters, and `g_norm`).
- Auditing the Ceres 2.2.0 `Manifold` port (`PoseLocalParameterization::Minus` / `MinusJacobian`, `EigenQuaternionManifold`) against the original `LocalParameterization` implementation and ROS 2 Lyrical QoS/timing behavior.
- Evaluating computational load on higher-memory hardware or without simultaneous RViz rendering.
- Testing stereo-IMU mode (`STEREO: 1`) and additional EuRoC sequences after stabilizing monocular-IMU playback.

## Report

The technical report (first line: `Odometry assignment, report version 2`) is provided in both editable and PDF formats:

- [`report/final_report.docx`](report/final_report.docx)
- [`report/final_report.pdf`](report/final_report.pdf)
