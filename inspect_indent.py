"""Küçük yardımcı araç: `adam_asmaca.py` dosyasının ilk satırlarının
bayt gösterimini yazdırır. Bu dosya özellikle girintileme veya görünmeyen
karakterleri incelemek için geliştirilmiştir.

Kullanım: dosyayı çalıştırın; çıktı ilk 80 satırın ham içeriğini gösterir.
"""

path = r"C:\Users\Arda Güzel\Desktop\adam-asmaca\adam_asmaca.py"
with open(path, 'rb') as f:
    for i in range(1, 81):
        line = f.readline()
        if not line:
            break
        # Her satırın ilk 200 byte'ını repr() ile gösterir — görünmeyen
        # karakterleri kontrol etmek için yararlıdır.
        print(f"{i:03}: {line[:200]!r}")
