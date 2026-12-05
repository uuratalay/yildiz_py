# Kaplumbağayla Yıldız Çizme (yildiz_py)

Turtlesim kaplumbağasıyla 5 köşeli yıldız (pentagram) çizen ROS2 (Python) düğümü.

## Mantık

- **go_to_goal:** Kaplumbağa pose geri beslemesiyle (oransal kontrolcü) `(3.0, 3.0)` noktasına gider, ardından yönü `0°`'ye çevrilir.
- **Yıldız:** 5 kez → `kenar` birim ileri + `144°` sola dönüş. 5 × 144° = 720° (iki tam tur), bu da `{5/2}` yıldız poligonunu yani pentagramı verir.
- **Parametre:** `kenar` (kenar uzunluğu), varsayılan `4.0`.
- **Bonus:** Yıldıza başlamadan önce `/clear` servisi çağrılır (hedefe giderken çizilen iz silinir, tuval temiz başlar).

> **Neden kapalı döngü?** İleri gitme ve dönüşler sabit süreyle (açık döngü) değil, `/turtle1/pose`'tan okunan konum ve açı üzerinden yapılır. Böylece her kenar aynı uzunlukta, her dönüş tam 144° olur ve yıldız düzgün kapanır.

## Derleme

```bash
cd ~/ros2_ws
colcon build --packages-select yildiz_py
source install/setup.bash
```

## Çalıştırma

**1. Terminal — turtlesim'i başlat:**
```bash
ros2 run turtlesim turtlesim_node
```

**2. Terminal — yıldızı çizdir:**
```bash
ros2 run yildiz_py yildiz
```

**Farklı kenar uzunluğuyla (parametre):**
```bash
ros2 run yildiz_py yildiz --ros-args -p kenar:=3.0
```

Düğüm çıktısı:
```
[INFO] [yildiz_cizer]: Baslangic: (3.0, 3.0) hedefi, kenar=4.0
[INFO] [yildiz_cizer]: Tuval temizlendi (/clear).
[INFO] [yildiz_cizer]: Yildiz ciziliyor...
[INFO] [yildiz_cizer]: Kenar 1/5 tamam
...
[INFO] [yildiz_cizer]: Yildiz tamamlandi.
```

## Ekran görüntüsü

<!-- Turtlesim penceresindeki yıldızın ekran görüntüsünü buraya ekleyin -->
![Turtlesim yıldız](docs/turtlesim.png)
