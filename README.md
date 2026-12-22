# robot_sim_v6 — Simulasi Robot, Deteksi Kamera, IMU, dan Encoder

## Deskripsi

`robot_sim_v6` merupakan proyek simulasi robot menggunakan ROS 2 Jazzy dan Gazebo Harmonic. Proyek ini mengembangkan simulasi robot `ferrari_bot` pada arena kastil dengan sistem deteksi objek berbasis kamera, sensor IMU, encoder roda, odometri, serta visualisasi menggunakan RViz2.

Robot dan arena tetap menggunakan desain dasar dari versi sebelumnya. Pengembangan pada versi 6 difokuskan pada perbaikan sistem deteksi kamera, penambahan pembacaan encoder, dan penyempurnaan visualisasi.

## Fitur Utama

1. **Deteksi objek menggunakan kamera**
   - Mendeteksi objek berbentuk bola berwarna merah, hijau, dan biru.
   - Mendeteksi kotak berwarna biru dan hijau.
   - Menampilkan hasil deteksi melalui topik `/detect/image_annotated`.
   - Menggunakan parameter HSV yang dapat disesuaikan melalui file konfigurasi.

2. **Sensor IMU**
   - Membaca data percepatan dan kecepatan sudut robot.
   - Dipublikasikan melalui topik `/imu`.
   - Frekuensi sensor sekitar 100 Hz.

3. **Encoder roda**
   - Membaca perubahan sudut joint roda melalui `/joint_states`.
   - Menghasilkan data tick encoder melalui `/encoder/ticks`.
   - Menghasilkan kecepatan putaran roda melalui `/encoder/rpm`.
   - Nilai default encoder adalah 1320 tick per revolusi.

4. **Odometri**
   - Menggunakan plugin differential drive.
   - Menghasilkan informasi posisi dan pergerakan robot melalui `/odom`.

5. **Visualisasi RViz2**
   - Menampilkan model robot dan lingkungan simulasi.
   - Menampilkan hasil deteksi kamera.
   - Menampilkan informasi sensor dan marker objek.

6. **Path Planning**
   - Menyediakan mode pergerakan menggunakan planner dan route.
   - Mendukung pengaturan sisi kiri atau kanan arena.

## Struktur Package

```text
robot_sim_v6/
├── config/
├── launch/
├── resource/
├── robot_sim_v6/
├── rviz/
├── test/
├── tools/
├── urdf/
├── worlds/
├── package.xml
├── setup.cfg
├── setup.py
└── README.md
```

## Persyaratan Sistem

- Ubuntu 24.04 LTS
- ROS 2 Jazzy
- Gazebo Harmonic
- Python 3
- OpenCV
- NumPy
- RViz2
- ROS-Gazebo Integration

## Instalasi Dependensi

Pastikan ROS 2 Jazzy sudah terpasang dan aktif.

```bash
source /opt/ros/jazzy/setup.bash

sudo apt update

sudo apt install -y \
python3-opencv \
python3-numpy \
ros-jazzy-tf2-ros \
ros-jazzy-rviz2 \
ros-jazzy-ros-gz \
ros-jazzy-robot-state-publisher
```

## Build Package

Masuk ke workspace ROS 2:

```bash
cd ~/ws_robot_v6
```

Aktifkan ROS 2 Jazzy:

```bash
source /opt/ros/jazzy/setup.bash
```

Build package:

```bash
colcon build --packages-select robot_sim_v6 --symlink-install
```

Aktifkan workspace:

```bash
source install/setup.bash
```

Periksa executable package:

```bash
ros2 pkg executables robot_sim_v6
```

## Menjalankan Simulasi

Sebelum menjalankan simulasi, bersihkan proses simulasi sebelumnya:

```bash
bash ~/ws_robot_v6/src/robot_sim_v6/tools/stop_all.sh
```

Aktifkan ROS 2 dan workspace:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ws_robot_v6/install/setup.bash
```

Jalankan simulasi:

```bash
ros2 launch robot_sim_v6 sim.launch.py drive:=planner side:=left rviz:=true
```

Parameter yang tersedia:

- `drive:=planner` — menjalankan robot menggunakan planner.
- `drive:=route` — menjalankan mode route.
- `drive:=none` — menjalankan simulasi tanpa pergerakan otomatis.
- `side:=left` — memilih sisi kiri arena.
- `side:=right` — memilih sisi kanan arena.
- `rviz:=true` — mengaktifkan visualisasi RViz2.
- `detect:=false` — menonaktifkan deteksi kamera.
- `encoder:=false` — menonaktifkan node encoder.

Untuk menghentikan simulasi, tekan `Ctrl + C` pada terminal yang menjalankan launch.

**Catatan:** Hindari menekan tombol reset pada Gazebo ketika robot sudah di-spawn karena dapat menghilangkan model robot dari simulasi.

## Pengujian Sistem

### 1. Pengujian Offline

Jalankan pengujian:

```bash
cd ~/ws_robot_v6/src/robot_sim_v6
python3 test/test_all.py
```

Pengujian mencakup fungsi pemrosesan HSV, encoder, proyeksi, path planning, dan logika pendukung lainnya.

### 2. Pemeriksaan Node

```bash
bash ~/ws_robot_v6/src/robot_sim_v6/tools/cek_sistem.sh
```

Node utama yang diperiksa:

- `/detector`
- `/planner`
- `/encoder`

### 3. Pemeriksaan Kamera

```bash
ros2 topic hz /camera/image_raw
```

```bash
ros2 topic hz /detect/image_annotated
```

Kamera dikonfigurasi dengan resolusi 640 × 480 dan frekuensi sekitar 15 Hz. Hasil gambar deteksi dapat memiliki frekuensi lebih rendah karena pemrosesan dilakukan pada frame tertentu.

### 4. Pemeriksaan Hasil Deteksi

```bash
ros2 topic echo /detect/objects --once
```

Untuk melihat gambar hasil deteksi, gunakan topik:

```text
/detect/image_annotated
```

### 5. Pemeriksaan Sensor IMU

```bash
ros2 topic echo /imu --once
```

### 6. Pemeriksaan Encoder

```bash
ros2 topic echo /encoder/ticks
```

```bash
ros2 topic echo /encoder/rpm
```

## Konfigurasi Deteksi Kamera

Parameter deteksi warna berada pada:

```text
config/detect.yaml
```

Parameter HSV dapat disesuaikan untuk meningkatkan akurasi deteksi terhadap kondisi pencahayaan dan warna objek pada simulasi.

Untuk membantu pemeriksaan warna, tersedia:

```bash
ros2 run robot_sim_v6 hsv_probe
```

## Troubleshooting

**Kamera tidak mengirimkan gambar**

Periksa topik kamera:

```bash
ros2 topic hz /camera/image_raw
```

**Marker objek tidak muncul**

Periksa transformasi kamera:

```bash
ros2 run tf2_ros tf2_echo map camera_link
```

**Node berjalan lebih dari satu kali**

Hentikan proses simulasi sebelumnya:

```bash
bash ~/ws_robot_v6/src/robot_sim_v6/tools/stop_all.sh
```

**Hasil deteksi warna kurang akurat**

Periksa dan sesuaikan parameter HSV pada `config/detect.yaml`.

## Batasan

Hasil deteksi berbasis warna dan ukuran objek dapat dipengaruhi oleh kondisi pencahayaan serta karakteristik rendering simulasi. Parameter sensor dan encoder dapat disesuaikan berdasarkan kebutuhan pengujian.

## Pengembang

**Project:** robot_sim_v6  
**Platform:** ROS 2 Jazzy  
**Simulator:** Gazebo Harmonic  
**Visualisasi:** RViz2  
**Bahasa Pemrograman:** Python

