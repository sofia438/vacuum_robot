# KTÜN – Robotiğe Giriş
## Final Uygulama Ödevi  
### Süpürge Robotu – Oda Bazlı Temizlik ve QR Doğrulama

---

## 📌 Proje Tanımı
Bu projede TurtleBot3 tabanlı bir süpürge robotu, Gazebo ortamında bir ev içerisinde
haritalama (SLAM), lokalizasyon ve navigasyon yaparak oda bazlı temizlik görevi
gerçekleştirmektedir.

Robot her odaya girişte QR kod okuyarak doğru odada olduğunu doğrular.
QR doğrulaması başarılı olursa odaya ait temizlik rotasını uygular,
aksi halde odayı atlayarak bir sonraki göreve geçer.

---

## 🧱 Kullanılan Teknolojiler
- ROS1 Noetic
- TurtleBot3 (Waffle)
- Gazebo
- RViz
- OpenCV
- QR Code (opencv + pyzbar)
- SLAM (gmapping)
- Navigation Stack (AMCL + move_base)

---

## 📂 Paket Yapısı
vacuum_robot/
├── launch/
│ ├── sim_house.launch
│ ├── slam.launch
│ ├── nav.launch
│ └── task_manager.launch
├── src/
│ ├── qr_reader.py
│ └── task_manager.py
├── config/
│ └── mission.yaml
├── world/
│ └── turtlebot3_house.world
├── maps/
│ ├── map.yaml
│ └── map.pgm
└── README.md
📷 QR Kod Formatı
Her odada bir QR kod bulunur:

ROOM=LIVINGROOM
ROOM=CORRIDOR
ROOM=BEDROOM
ROOM=KITCHEN

QR içeriği `mission.yaml` dosyası ile karşılaştırılır.

---


REPORT 
➡️ Going to KITCHEN entry
[INFO] [1767171851.095750, 223.067000]: 🏁 MISSION COMPLETE
[INFO] [1767171851.097960, 223.067000]: 📋 FINAL REPORT:
[INFO] [1767171851.099818, 223.067000]: LIVINGROOM: SKIPPED_QR
[INFO] [1767171851.101972, 223.067000]: CORRIDOR: SKIPPED_QR
[INFO] [1767171851.103771, 223.067000]: BEDROOM: SKIPPED_QR
[INFO] [1767171851.105664, 223.067000]: KITCHEN: FAIL_NAV
[task_manager-2] process has finished cleanly

QR calismadi

## 🚀 Çalıştırma Adımları

### 1️⃣ Simülasyonu Başlat
```bash
export TURTLEBOT3_MODEL=waffle
roslaunch vacuum_robot sim_house.launch
2️⃣ SLAM (Haritalama)
roslaunch vacuum_robot slam.launch


Haritayı kaydet:

rosrun map_server map_saver -f ~/robotg_ws/src/vacuum_robot/maps/map

3️⃣ Navigasyon
roslaunch vacuum_robot nav.launch


RViz üzerinden 2D Pose Estimate verilmelidir.

4️⃣ QR Okuyucu
rosrun vacuum_robot qr_reader.py


Robot kamera görüntüsünden QR kodu algılar ve sonucu yayınlar.

5️⃣ Görev Yöneticisi (Task Manager)
roslaunch vacuum_robot task_manager.launch


FSM yapısı ile:

Oda girişine git

QR doğrula

Temizlik yap




