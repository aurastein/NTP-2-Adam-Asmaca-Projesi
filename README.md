**Adam Asmaca — Proje Özeti (Türkçe)**

Bu proje, klasik "Adam Asmaca" (Hangman) oyununu hem terminal tabanlı hem de grafiksel bir arayüz (GUI) şeklinde sunar. Oyun mantığı `HangmanModel` sınıfı altında toplanmış; GUI ve terminal uygulamaları bu modeli kullanarak aynı işlevselliği sağlar.

**Hızlı Çalıştırma**

1. Python 3.8 veya üzeri kurulu olduğundan emin olun.
2. Proje dizinine gidin ve GUI çalıştırın:

```bash
cd "C:\Users\Arda Güzel\Desktop\adam-asmaca"
python gui_adam_asmaca.py
```

Terminal sürümünü çalıştırmak için:

```bash
python adam_asmaca.py
```

**Dosya Açıklamaları (Detaylı)**

- `adam_asmaca.py` — Projedeki çekirdek dosya. `HangmanModel` sınıfını içerir ve aşağıdaki sorumlulukları üstlenir:
	- Oyun için kelime havuzları ve kategoriler.
	- Rastgele kelime seçimi.
	- Kullanıcı tahminlerinin doğrulanması (`validate_input`).
	- Tahminlerin işlenmesi (`process_guess`), yanlış sayısının takip edilmesi.
	- Kazanma/kaybetme kontrolleri (`check_win`, `check_loss`).
	- Terminal ile etkileşim için basit yardımcı fonksiyonlar (`_prompt_guess`, `_ask_replay`) ve `_cli_run()` fonksiyonu.

- `gui_adam_asmaca.py` — `tkinter` ve `ttk` kullanılarak oluşturulmuş GUI uygulaması:
	- `HangmanGUI` sınıfı pencere, butonlar ve canvas üzerinde adam çizimi/animasyonlarını yönetir.
	- Türkçe harf dizisi (`TURKISH_LETTERS`) ile yerel karakter desteği sağlar.
	- Buton devre dışı bırakma, tema geçişi (Açık/Koyu), animasyonlar (baş, gövde, kol/ bacak) ve kaybetme/atma efektleri içerir.

- `inspect_indent.py` — Küçük bir yardımcı araç. `adam_asmaca.py` dosyasının ham (byte) çıktısını göstererek görünmeyen karakterleri veya girintileme sorunlarını incelemeye yarar.

- `requirements.txt` — Harici paket gereksinimi yok; proje Python standart kütüphanesindeki `tkinter` kullanır. Python 3.8+ gerektirir.

**Özellikler ve Tasarım Notları**

- Ayrıştırılmış mimari: Oyun mantığı (`HangmanModel`) ve sunum (terminal/GUI) net şekilde ayrılmıştır. Bu, test yazmayı ve farklı arayüzlerin eklenmesini kolaylaştırır.
- Türkçe karakter desteği: GUI içinde Türkçe alfabe tanımlanmış; `validate_input` fonksiyonu yalnızca harfleri kabul eder.
- Animasyon ve görsel iyileştirmeler: Canvas tabanlı çizim ile kademeli figür oluşturma ve küçük efektler (flash, bullet/gunshot, blood splash) bulunur.

**Puanlama Sistemi**

- Oyuncu oyun kazanırsa varsayılan olarak +10 puan kazanır.
- Oyuncu kaybederse varsayılan olarak -5 puan ceza alır.
- Puanlar `HangmanModel` içinde saklanır ve oyunlar arası korunur; `Yeni Oyun` seçeneği puanı sıfırlamaz.

Puanlama değerleri `adam_asmaca.py` içindeki `WIN_POINTS` ve `LOSS_PENALTY` sabitleriyle değiştirilebilir.

**Hak Satın Alma (Puanla Can / Hak Sistemi)**

- Oyuncu birikmiş puanını kullanarak ekstra hak satın alabilir.
- Varsayılan oran: `POINTS_PER_LIFE = 100` (100 puana 1 hak).
- GUI: Sağ üstteki "1 Hak Satın Al (100 Puan)" butonunu kullanın. Buton, yeterli puan yoksa devre dışı görünür.
- Terminal: Tahmin isterken komut satırına `/hak` yazarak 1 hak satın almaya çalışabilirsiniz. Başarılıysa o anki oyuna 1 ekstra hak eklenir ve puandan düşülür.

Bu özellik sayesinde oyuncular puan biriktirerek zor kelimelerde ekstra hak alabilirler.

**Sunum (Hocaya anlatmak için kısa notlar)**

- Mimarinin ana fikri: "Model-View ayrımı" — `HangmanModel` iş mantığını yönetir, GUI/terminal sadece görüntü ve kullanıcı etkileşiminden sorumludur.
- Kod okunabilirliği: Dosyalar yorumlu ve fonksiyonlar açık sorumluluklara bölünmüş durumda. `WORD_CATEGORIES` içinde örnek kategoriler ve kelimeler yer alır; bu liste kolayca genişletilebilir.
- Geliştirme önerileri: Kelime listesinin harici bir JSON/CSV dosyasından yüklenmesi, puanlama sistemi eklenmesi ve çoklu oyuncu veya ağ tabanlı oyun eklentisi yapılabilir.

**Test ve Doğrulama**

- GUI: `python gui_adam_asmaca.py` ile çalıştırıp, buton/klavye girişleriyle test edebilirsiniz.
- Terminal: `python adam_asmaca.py` ile interaktif terminal sürümünü deneyin.

**Lisans & İzinler**

Bu repo eğitim amaçlıdır. Kod üzerinde değişiklik yapabilir ve ders sunumlarında kullanabilirsiniz.

---
Eğer isterseniz, README içine sunum için slayt notları veya kısa bir konuşma taslağı da ekleyebilirim.
