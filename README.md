# robot_sim_v6 — Simulasi Robot, Deteksi Kamera, IMU, Encoder, dan Path Planning

Proyek simulasi robot mobile **differential drive** menggunakan **ROS 2 Jazzy** dan **Gazebo Harmonic**. Robot `ferrari_bot` beroperasi di arena kastil dengan dukungan deteksi objek berbasis kamera, pembacaan sensor, navigasi otomatis, serta misi pengambilan foto objek.

Versi 6 berfokus pada pengembangan sistem deteksi kamera, estimasi posisi objek, pembacaan encoder roda, perencanaan jalur, dan otomatisasi misi robot.

## Fitur Utama

### 1. Simulasi Robot

- Robot differential drive bernama `ferrari_bot`.
- Simulasi lingkungan arena kastil menggunakan Gazebo Harmonic.
- Deskripsi robot menggunakan URDF.
- Integrasi ROS 2 melalui Gazebo Bridge.
- Visualisasi robot, sensor, objek, dan jalur menggunakan RViz2.

### 2. Deteksi Objek Menggunakan Kamera

Deteksi objek dilakukan menggunakan OpenCV dengan metode segmentasi warna HSV.

Objek yang didukung:
- Bola merah.
- Bola hijau.
- Bola biru.
- Kotak biru.
- Kotak hijau.

Fitur deteksi:
- Rentang HSV dapat dikonfigurasi melalui `config/detect.yaml`.
- Hasil deteksi ditampilkan pada gambar kamera yang telah diberi anotasi.
- Posisi objek diproyeksikan ke koordinat dunia menggunakan TF.
- Deteksi objek dikonfirmasi berdasarkan beberapa frame untuk mengurangi deteksi yang tidak stabil.
- Marker objek ditampilkan di RViz2.

Topic utama:
- `/camera/image_raw`
- `/detect/image_annotated`
- `/detect/objects`
- `/detect/visible`
- `/detect/markers`

### 3. IMU

Robot dilengkapi sensor IMU untuk memperoleh informasi gerakan dan orientasi.

Topic:
- `/imu`

Frekuensi sensor mengikuti konfigurasi simulasi.

### 4. Encoder dan Odometry

Encoder membaca perubahan posisi roda melalui `/joint_states`.

Fitur:
- Menghitung tick encoder.
- Menghitung RPM roda.
- Menggunakan resolusi encoder bawaan 1320 tick/revolution.
- Menghasilkan odometry differential drive.

Topic:
- `/joint_states`
- `/encoder/ticks`
- `/encoder/rpm`
- `/odom`

Node encoder dapat dinonaktifkan melalui argumen launch `encoder:=false`.

### 5. Path Planning dan Obstacle Avoidance

Navigasi otomatis menggunakan kombinasi algoritma **A\*** dan **Pure Pursuit**.

Alur perencanaan jalur:

1. Mengambil objek yang telah dikonfirmasi oleh node deteksi.
2. Membentuk occupancy grid dari objek dan dinding arena.
3. Menghitung jarak setiap sel terhadap rintangan menggunakan distance transform.
4. Membentuk cost grid berdasarkan jarak aman terhadap rintangan.
5. Menggunakan A* untuk mencari jalur dengan biaya terendah.
6. Melakukan path smoothing menggunakan metode shortcut dengan pemeriksaan keamanan segmen jalur.
7. Mengikuti jalur menggunakan Pure Pursuit.

Fitur tambahan:
- Rintangan berupa lingkaran dan persegi panjang.
- Obstacle inflation berdasarkan radius efektif robot.
- Clearance cost untuk menghindari jalur yang terlalu dekat dengan rintangan.
- Pemeriksaan diagonal agar jalur tidak memotong sudut rintangan.
- Replanning secara berkala.
- Pembatasan jalur agar tetap berada di area jalan melalui road mask.
- Penyesuaian radius efektif secara bertahap ketika jalur tidak ditemukan.
- Navigasi menuju goal dari RViz2 melalui `/goal_pose`.

Topic navigasi:
- `/plan`
- `/route`
- `/cmd_vel`
- `/detect/costmap`
- `/detect/status`
- `/goal_pose`

### 6. Misi Foto Otomatis

Robot memiliki sistem misi foto menggunakan Finite State Machine (FSM).

Urutan target:
1. Kotak biru.
2. Kotak hijau.

Tahapan setiap target:

| State | Fungsi |
|---|---|
| IDLE | Robot mengikuti rute dan menunggu target masuk jangkauan. |
| TURN | Robot berhenti dan memutar hingga menghadap kotak. |
| HOLD | Robot diam untuk menstabilkan posisi sebelum pengambilan foto. |
| WAIT | Robot menunggu hasil proses capture. |

Mekanisme pengambilan foto:
- Misi dimulai ketika kotak target berada dalam jarak yang ditentukan.
- Robot menghadap target sebelum mengambil foto.
- Node planner mengirim perintah melalui `/capture/trigger`.
- Node capture melakukan pemeriksaan deteksi dan menyimpan gambar.
- Hasil capture dikirim melalui `/capture/result`.
- Jika gagal, sistem dapat mengulang percobaan.
- Pada percobaan terakhir, foto tetap diambil menggunakan mode force dan ditandai tidak terverifikasi.
- Jika seluruh percobaan gagal, target dilewati dan misi berlanjut.

Topic:
- `/capture/trigger`
- `/capture/result`
- `/capture/image`

Hasil foto disimpan secara default di:

```bash
~/robot_captures
```

File foto terdiri dari gambar asli (`*_raw.png`) dan gambar anotasi (`*_anotasi.png`).

## Struktur Package

```text
robot_sim_v6/
├── config/
│   └── detect.yaml
├── launch/
│   └── sim.launch.py
├── resource/
│   └── robot_sim_v6
├── robot_sim_v6/
│   ├── __init__.py
│   ├── arena_markers.py
│   ├── capture_core.py
│   ├── capture_node.py
│   ├── course.py
│   ├── detect_core.py
│   ├── detector_node.py
│   ├── encoder_core.py
│   ├── encoder_node.py
│   ├── gen_world.py
│   ├── hsv_probe.py
│   ├── mission_core.py
│   ├── monitor.py
│   ├── planner_core.py
│   ├── planner_node.py
│   └── route_follower.py
├── rviz/
│   └── castle.rviz
├── test/
│   └── test_all.py
├── tools/
│   ├── cek_sistem.sh
│   └── stop_all.sh
├── urdf/
│   └── ferrari_bot.urdf
├── worlds/
│   └── arena.sdf
├── package.xml
├── setup.cfg
├── setup.py
└── README.md
```

## Persyaratan Sistem

Perangkat lunak utama:
- Ubuntu yang mendukung ROS 2 Jazzy.
- ROS 2 Jazzy.
- Gazebo Harmonic.
- Python 3.
- OpenCV.
- NumPy.
- RViz2.
- `tf2_ros`.
- ROS 2 Gazebo integration.

Pastikan lingkungan ROS 2 Jazzy sudah terpasang dan dapat digunakan sebelum menjalankan package.

## Instalasi dan Build

### 1. Siapkan workspace

```bash
mkdir -p ~/ws_robot_v6/src
cd ~/ws_robot_v6/src
```

Clone repository:

```bash
git clone https://github.com/IKANASIN-05/Project-1.git robot_sim_v6
```

### 2. Source ROS 2

```bash
source /opt/ros/jazzy/setup.bash
```

### 3. Install dependency

```bash
cd ~/ws_robot_v6

rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

### 4. Build package

```bash
colcon build --symlink-install
```

### 5. Source workspace

```bash
source ~/ws_robot_v6/install/setup.bash
```

## Menjalankan Simulasi

Jalankan:

```bash
ros2 launch robot_sim_v6 sim.launch.py
```

Perintah tersebut menggunakan konfigurasi default:
- `drive:=planner`
- `side:=left`
- `detect:=true`
- `rviz:=true`
- `encoder:=true`

### Konfigurasi Launch

| Argumen | Pilihan | Default | Fungsi |
|---|---|---|---|
| `drive` | `planner`, `route`, `none` | `planner` | Memilih mode penggerak robot. |
| `side` | `left`, `right` | `left` | Memilih sisi arena. |
| `detect` | `true`, `false` | `true` | Mengatur deteksi pada mode selain planner. |
| `rviz` | `true`, `false` | `true` | Mengaktifkan RViz2. |
| `encoder` | `true`, `false` | `true` | Mengaktifkan node encoder. |

Contoh:

**Mode planner:**

```bash
ros2 launch robot_sim_v6 sim.launch.py drive:=planner side:=left
```

**Mode planner di sisi kanan:**

```bash
ros2 launch robot_sim_v6 sim.launch.py drive:=planner side:=right
```

**Mode route follower:**

```bash
ros2 launch robot_sim_v6 sim.launch.py drive:=route side:=left
```

**Menjalankan simulasi tanpa node penggerak:**

```bash
ros2 launch robot_sim_v6 sim.launch.py drive:=none
```

**Menjalankan tanpa RViz2:**

```bash
ros2 launch robot_sim_v6 sim.launch.py rviz:=false
```

**Menjalankan tanpa encoder:**

```bash
ros2 launch robot_sim_v6 sim.launch.py encoder:=false
```

Catatan: pada mode `drive:=planner`, node detector dan capture tetap diluncurkan karena keduanya merupakan bagian dari kebutuhan planner. Oleh sebab itu, `detect:=false` tidak menonaktifkan keduanya dalam mode planner.

## Konfigurasi Deteksi

Parameter deteksi berada di:

```text
config/detect.yaml
```

Contoh konfigurasi:

```yaml
detector:
  ros__parameters:
    use_sim_time: true
    image_topic: /camera/image_raw
    world_frame: map
    camera_frame: camera_link
    hfov_deg: 103.1
    box_height: 0.5
    max_range: 4.5
    min_range: 0.7
    min_area: 80
    confirm_n: 3
    assoc_dist: 0.5
```

Rentang HSV dapat disesuaikan untuk kondisi pencahayaan dan warna objek pada simulasi.

Contoh:

```yaml
hsv_green: [52, 100, 35, 63, 255, 255]
hsv_gbox: [65, 80, 35, 80, 255, 255]
```

Format rentang HSV:

```text
[H_min, S_min, V_min, H_max, S_max, V_max]
```

Nilai Hue OpenCV menggunakan rentang 0–179.

## Pengujian dan Pemeriksaan

### 1. Pengujian offline

Jalankan:

```bash
cd ~/ws_robot_v6/src/robot_sim_v6

python3 test/test_all.py
```

### 2. Pemeriksaan sistem

```bash
bash tools/cek_sistem.sh
```

### 3. Memeriksa topic ROS 2

```bash
ros2 topic list
```

Memeriksa kamera:

```bash
ros2 topic echo /camera/image_raw
```

Memeriksa deteksi objek:

```bash
ros2 topic echo /detect/objects
```

Memeriksa IMU:

```bash
ros2 topic echo /imu
```

Memeriksa encoder:

```bash
ros2 topic echo /encoder/ticks
ros2 topic echo /encoder/rpm
```

Memeriksa odometry:

```bash
ros2 topic echo /odom
```

Memeriksa status planner:

```bash
ros2 topic echo /detect/status
```

## Troubleshooting

**1. Package tidak ditemukan**

Pastikan workspace sudah di-build dan di-source:

```bash
cd ~/ws_robot_v6
colcon build --symlink-install
source install/setup.bash
```

**2. Kamera tidak menampilkan gambar**

Periksa topic kamera:

```bash
ros2 topic list | grep camera
```

Pastikan Gazebo Bridge dan sensor kamera berjalan.

**3. Objek tidak terdeteksi**

- Periksa gambar kamera.
- Periksa rentang HSV di `config/detect.yaml`.
- Pastikan objek berada dalam jangkauan deteksi.
- Sesuaikan `min_area` jika diperlukan.

**4. Robot tidak menemukan jalur**

- Periksa hasil deteksi objek.
- Periksa posisi robot dan goal.
- Periksa batas arena dan obstacle clearance.
- Periksa konfigurasi road mask dan parameter planner.

**5. Foto tidak berhasil diverifikasi**

- Periksa topic `/detect/visible`.
- Pastikan target terdeteksi dengan benar.
- Periksa jarak dan arah hadap robot.
- Periksa respons `/capture/result`.

## Catatan

- Sistem ini merupakan proyek simulasi robot, bukan validasi langsung pada perangkat keras robot fisik.
- Akurasi deteksi dipengaruhi oleh pencahayaan, posisi kamera, dan konfigurasi HSV.
- Hasil navigasi dipengaruhi oleh estimasi posisi objek, konfigurasi grid, dan parameter obstacle clearance.
- Foto yang diambil menggunakan mode force tidak otomatis berarti target berhasil diverifikasi.

## Repository

GitHub:

https://github.com/IKANASIN-05/Project-1

**Package:** `robot_sim_v6`  
**ROS Distribution:** Jazzy  
**Simulator:** Gazebo Harmonic
