# TurtleBot3 ile Otonom Navigasyon

Bu projede ROS 2 Humble, Gazebo ve Navigation2 kullanılarak TurtleBot3 Burger robotunun harita üzerinde belirlenen beş farklı hedefe sırasıyla otonom olarak ulaşması sağlanmıştır.

Ortamın haritası Cartographer SLAM kullanılarak oluşturulmuştur. Hedef koordinatları YAML dosyasından okunmaktadır. Robotun her hedefe ulaşıp ulaşmadığı terminalde gösterilmektedir.

**Hazırlayan:** Reyyan Ünal

## Kullanılan Teknolojiler

- Ubuntu 22.04
- ROS 2 Humble
- Python 3
- TurtleBot3 Burger
- Gazebo Classic
- Cartographer SLAM
- Navigation2 (Nav2)
- RViz2
- YAML
- Git ve GitHub

## Proje Dosyaları

```text
tb3_gezgin_py/
├── config/
│   ├── noktalar.yaml
│   └── nav2_burger.yaml
├── maps/
│   ├── map.pgm
│   └── map.yaml
├── screenshots/
├── tb3_gezgin_py/
│   ├── __init__.py
│   └── gezgin.py
├── package.xml
├── setup.py
├── setup.cfg
└── README.md
```

## 1. Gerekli Paketlerin Kurulumu

ROS 2 Humble kurulu bir Ubuntu 22.04 sisteminde:

```bash
sudo apt update
sudo apt install ros-humble-turtlebot3 ros-humble-turtlebot3-gazebo ros-humble-turtlebot3-cartographer ros-humble-turtlebot3-navigation2 ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-nav2-simple-commander python3-colcon-common-extensions
```

## 2. Projenin İndirilmesi ve Derlenmesi

```bash
source /opt/ros/humble/setup.bash

mkdir -p ~/turtlebot3_ws/src
cd ~/turtlebot3_ws/src

git clone https://github.com/reyyanunal/tb3_gezgin_py.git

cd ~/turtlebot3_ws

colcon build --symlink-install --packages-select tb3_gezgin_py

source install/setup.bash
```

## 3. SLAM ile Harita Oluşturma

TurtleBot3 World ortamında robot klavye ile hareket ettirilerek çevre taranmıştır.

Cartographer SLAM düğümünü başlatmak için:

```bash
ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True
```

Robotun klavye ile kontrol edilmesi:

```bash
ros2 run turtlebot3_teleop teleop_keyboard
```

Oluşturulan haritanın kaydedilmesi:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/map
```

Kaydedilen map.pgm ve map.yaml dosyaları projenin maps klasörüne eklenmiştir.

Kayıtlı harita kullanılarak navigasyon yapılacağından haritanın yeniden oluşturulması zorunlu değildir.

![SLAM Haritası](screenshots/02_slam_harita.png)

## 4. Projenin Çalıştırılması

### Terminal 1 - Gazebo

```bash
source /opt/ros/humble/setup.bash

export TURTLEBOT3_MODEL=burger
export ROS_LOCALHOST_ONLY=1
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp

source /usr/share/gazebo/setup.sh
export GAZEBO_MODEL_PATH=$GAZEBO_MODEL_PATH:/opt/ros/humble/share/turtlebot3_gazebo/models

ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

### Terminal 2 - Navigation2

```bash
source /opt/ros/humble/setup.bash

export TURTLEBOT3_MODEL=burger
export ROS_LOCALHOST_ONLY=1
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export LIBGL_ALWAYS_SOFTWARE=1

ros2 launch turtlebot3_navigation2 navigation2.launch.py \
use_sim_time:=True \
map:=$HOME/turtlebot3_ws/src/tb3_gezgin_py/maps/map.yaml \
params_file:=$HOME/turtlebot3_ws/src/tb3_gezgin_py/config/nav2_burger.yaml \
use_composition:=False
```

Robotun başlangıç konumu nav2_burger.yaml dosyasında tanımlanmıştır. Navigasyon ve konumlandırma düğümlerinin aktif olması beklenmelidir.

### Terminal 3 - Otonom Navigasyon Düğümü

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash

export ROS_LOCALHOST_ONLY=1
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp

ros2 run tb3_gezgin_py gezgin --ros-args \
--params-file "$(ros2 pkg prefix --share tb3_gezgin_py)/config/noktalar.yaml"
```

## 5. Hedef Noktaları

Hedef koordinatları config/noktalar.yaml dosyasından okunmaktadır.

| Hedef | X (m) | Y (m) |
|---|---:|---:|
| 1 | 0.65 | 0.00 |
| 2 | 1.60 | 0.00 |
| 3 | 3.55 | 0.00 |
| 4 | 3.55 | 1.05 |
| 5 | 1.45 | 1.05 |

Robot, Nav2 Simple Commander aracılığıyla hedeflere sırasıyla gönderilmektedir. Bir hedefin sonucuna göre sonraki hedefe geçilmektedir.

![Navigasyon](screenshots/04_bes_nokta_navigasyon.png)

## 6. Bonus Özelliği

Her hedef için başarılı, başarısız veya iptal edildi bilgisi terminale yazdırılmaktadır.

Görev sonunda başarıyla tamamlanan hedef sayısı gösterilmektedir.

Son testte beş hedefin tamamına başarıyla ulaşılmıştır.

![Bonus Sonuçları](screenshots/06_bonus_hedef_sonuclari.png)

## 7. Karşılaşılan Sorunlar ve Çözümleri

İlk testlerde robotun konumlandırma ve navigasyon sırasında sorun yaşadığı gözlemlenmiştir.

- SLAM haritası daha kapsamlı bir ortam taraması yapılarak iyileştirilmiştir.
- Robotun hız ve ivme değerleri daha kontrollü hareket etmesi için düşürülmüştür.
- TF verilerinin güncellenmemesiyle ilgili sorun araştırılmış ve tf2 ile tf2_ros paketleri 0.25.23 sürümünden 0.25.24 sürümüne güncellenmiştir.

TF2 sürümünü kontrol etmek için:

```bash
apt-cache policy ros-humble-tf2 ros-humble-tf2-ros
```

Gerekirse paketler güncellenebilir:

```bash
sudo apt install --only-upgrade ros-humble-tf2 ros-humble-tf2-ros
```

İlgili hata kaydı:
https://github.com/ros2/geometry2/issues/992

Güncelleme sonrasında beş hedefli navigasyon görevi başarıyla tamamlanmıştır.

## 8. Ekran Görüntüleri

- [Gazebo ortamı](screenshots/01_gazebo.png)
- [SLAM haritası](screenshots/02_slam_harita.png)
- [Nav2 ve RViz2](screenshots/03_nav2.png)
- [Otonom navigasyon](screenshots/04_bes_nokta_navigasyon.png)
- [Tamamlanan navigasyon görevi](screenshots/05_navigasyon_tamamlandi.png)
- [Bonus hedef sonuçları](screenshots/06_bonus_hedef_sonuclari.png)

## Lisans

Apache License 2.0