# Bu dosya: `HangmanModel` sınıfını içerir — oyun mantığının tamamı burada tutulur.
# UI (terminal veya GUI) ile iş mantığını ayırmak için tasarlanmıştır.
#
# - `HangmanModel` oyun durumu, tahmin işleme, kazanç/kayıp kontrolleri ve
#   ASCII art göstergesi gibi çekirdek işlevleri sağlar.
# - Terminal etkileşimi için `_cli_run()` fonksiyonu korunmuştur.

import os
import random
import sys
from typing import List, Set, Tuple


class HangmanModel:
    """Adam Asmaca oyununun temel mantığını yöneten model sınıfı.

    Bu sınıf oyun mantığını UI'den ayırır; terminal veya GUI'den çağrılabilir.
    """

    ASCII_ART: List[str] = [
          r"""
      _______
      |/      |
      |
      |
      |
      |
     _|___
    """,
          r"""
      _______
      |/      |
      |      (_)
      |
      |
      |
     _|___
    """,
          r"""
      _______
      |/      |
      |      (_)
      |       |
      |       |
      |
     _|___
    """,
          r"""
      _______
      |/      |
      |      (_)
      |      \|
      |       |
      |
     _|___
    """,
          r"""
      _______
      |/      |
      |      (_)
      |      \|/
      |       |
      |
     _|___
    """,
          r"""
      _______
      |/      |
      |      (_)
      |      \|/
      |       |
      |      /
     _|___
    """,
          r"""
      _______
      |/      |
      |      (_)
      |      \|/
      |       |
      |      / \
     _|___
    """,
        ]

    WORD_CATEGORIES: List[Tuple[str, List[str]]] = [
        (
            "Yazılım",
            [
                "yazilim",
                "algoritma",
                "veritabani",
                "sunucu",
                "programlama",
                "fonksiyon",
            ],
        ),
        (
            "Hayvanlar",
            [
                "fil",
                "zürafa",
                "timsah",
                "köstebek",
                "penguen",
                "kaplumbağa",
                "sincap",
                "leopar",
                "baykuş",
                "karınca",
                "yunus",
                "kaplan",
                "tavşan",
                "kanguru",
                "zebra",
                "penguen",
            ],
        ),


        (
            "Yemekler",
            [
                "mantı",
                "baklava",
                "hamburger",
                "makarna",
                "çikolata",
                "patates",
                "mandalina",
                "yoğurt",
                "lahmacun",
                "dondurma",
            ],
        ),

        (
            "Meslekler",
            [
                "doktor",
                "mühendis",
                "öğretmen",
                "pilot",
                "aşçı",
                "veteriner",
                "gazeteci",
                "mimar",
                "avukat",
                "yazılımcı",
            ],
        ),

        (
            "Spor",
            [
                "basketbol",
                "voleybol",
                "maraton",
                "yüzme",
                "jimnastik",
                "tenis",
                "güreş",
                "okçuluk",
                "kayak",
                "hentbol",
            ],
        ),




        (
            "Ülkeler",
            [
                "türkiye",
                "almanya",
                "fransa",
                "italya",
                "ispanya",
                "hollanda",
                "norveç",
                "isveç",
                "polonya",
                "yunanistan",
            ],
        ),
        (
            "Doğa",
            [
                "orman",
                "güneş",
                "yıldız",
                "dere",
                "volkan",
                "yayla",
            ],
        ),
    ]

    MAX_MISTAKES: int = 6
    # Puanlama kuralları: kazanıldığında +10, kaybedildiğinde -5 (varsayılan)
    STARTING_SCORE: int = 100
    WIN_POINTS: int = 10
    LOSS_PENALTY: int = 5
    # Her X puana bir hak satın alma (ör: 100 puana 1 hak)
    POINTS_PER_LIFE: int = 100

    def __init__(self) -> None:
        self.secret_word: str = ""
        self.guessed_letters: Set[str] = set()
        self.mistakes: int = 0
        self.category: str = ""
        # Oyuncunun oyunlar arasında saklanan toplam puanı. `start_new_game`
        # çağrıldığında sıfırlanmaz; böylece oyuncu puan biriktirebilir.
        self.score: int = self.STARTING_SCORE
        # Her oyun için geçerli maksimum hata sayısı (ör: ekstra hak satın alındığında artar)
        self.max_mistakes: int = self.MAX_MISTAKES

    # Not: Bu sınıf UI katmanına bağımlı değildir — bu nedenle hem terminal
    # hem de GUI kodu `HangmanModel` örneğini kullanarak oyun davranışını
    # aynı şekilde elde eder. Sunum mantığını değiştirmek gerekiyorsa
    # sadece UI tarafı güncellenmelidir.

    def start_new_game(self) -> None:
        """Yeni bir oyun başlatmak için gerekli değişkenleri sıfırlar."""
        self.secret_word, self.category = self._get_random_word()
        self.guessed_letters = set()
        self.mistakes = 0
        # Yeni oyunda maksimum hak sınırlamasını varsayılan değere getir
        self.max_mistakes = self.MAX_MISTAKES

    # kept as compatibility alias
    def _start_new_game(self) -> None:
        self.start_new_game()

    def _get_random_word(self) -> Tuple[str, str]:
        """Rastgele bir kelime ve kategorisini seçer."""
        category, words = random.choice(self.WORD_CATEGORIES)
        return random.choice(words), category

    def _clear_screen(self) -> None:
        """Terminal ekranını işletim sistemine uygun olarak temizler."""
        command = "cls" if os.name == "nt" else "clear"
        os.system(command)

    def format_word(self) -> str:
        """Henüz tahmin edilmemiş harfleri alt çizgi ile birlikte biçimlendirir."""
        return " ".join(
            letter if letter in self.guessed_letters else "_"
            for letter in self.secret_word
        )

    def get_state(self) -> dict:
        """Mevcut oyun durumunu döndürür (UI için kullanılacak)."""
        ascii_index = min(self.mistakes, len(self.ASCII_ART) - 1)
        return {
            "ascii": self.ASCII_ART[ascii_index],
            "category": self.category,
            "formatted_word": self.format_word(),
            "guessed_letters": sorted(self.guessed_letters),
            "remaining": self.max_mistakes - self.mistakes,
            "mistakes": self.mistakes,
            "max_mistakes": self.max_mistakes,
            "score": self.score,
        }

    def validate_input(self, user_input: str) -> str:
        """Kullanıcının girdiği değeri kontrol eder ve geçerli harfi döndürür."""
        user_input = user_input.strip().lower()
        if len(user_input) != 1:
            raise ValueError("Lütfen sadece tek bir harf girin.")
        if not user_input.isalpha():
            raise ValueError("Yalnızca harf girilebilir. Sayı veya özel karakter kabul edilmez.")
        return user_input

    def process_guess(self, guess: str) -> None:
        """Tahmini işler; tekrar eden tahminlerde KeyError yükseltir."""
        guess = guess.lower()
        if guess in self.guessed_letters:
            raise KeyError("Bu harfi zaten denediniz. Lütfen başka bir harf girin.")

        self.guessed_letters.add(guess)

        if guess not in self.secret_word:
            self.mistakes += 1

    # `process_guess` yalnızca oyun durumu günceller; UI (mesaj, animasyon,
    # uyarı) gösterme sorumluluğu çağıran tarafta (terminal/GUI) kalır.

    def check_win(self) -> bool:
        """Oyuncunun kelimeyi tamamlayıp tamamlamadığını kontrol eder."""
        return all(letter in self.guessed_letters for letter in self.secret_word)

    def check_loss(self) -> bool:
        """Oyuncunun hakkını tüketip tüketmediğini kontrol eder."""
        return self.mistakes >= self.max_mistakes

    # Puanlama yardımcıları
    def award_win(self) -> None:
        """Kazanınca çağrılacak; oyuncuya `WIN_POINTS` kadar puan ekler."""
        self.score += self.WIN_POINTS

    def penalize_loss(self) -> None:
        """Kaybedince çağrılacak; oyuncudan `LOSS_PENALTY` kadar puan düşer."""
        self.score -= self.LOSS_PENALTY

    def purchase_extra_life(self, count: int = 1) -> bool:
        """Puan karşılığında ekstra hak satın alır.

        - `count`: alınacak hak sayısı (varsayılan 1)
        - Her hak için maliyet `POINTS_PER_LIFE`'dır.
        - Başarılı ise True döner, değilse False döner.
        """
        cost = self.POINTS_PER_LIFE * count
        if self.score >= cost:
            self.score -= cost
            self.max_mistakes += count
            return True
        return False

    # Terminal ile interaktif kullanım için yardımcı fonksiyonlar aşağıda bulunmaktadır.

    def _prompt_guess(self) -> str:
        """(Terminal uyumluluğu) Kullanıcıdan geçerli bir harf tahmini alır ve döndürür."""
        while True:
            answer = input("Bir harf girin (hak satın almak için '/hak' yazın): ").strip()
            # Özel komut: '/hak' -> hak satın alma denemesi
            if answer.lower() == '/hak':
                return '/hak'
            try:
                return self.validate_input(answer)
            except ValueError as error:
                print(f"Hata: {error}")
                continue

    def _ask_replay(self) -> bool:
        """(Terminal uyumluluğu) Kullanıcının tekrar oynamak isteyip istemediğini sorar."""
        while True:
            choice = input("Tekrar oynamak ister misin? (E/H): ").strip().lower()
            if choice in {"e", "evet"}:
                return True
            if choice in {"h", "hayir", "hayır"}:
                return False
            print("Lütfen 'E' veya 'H' ile cevaplayın.")


def _cli_run() -> None:
    """Basit terminal arayüzü — önceki davranışı korur."""
    try:
        model = HangmanModel()
        while True:
            model.start_new_game()
            while True:
                # gösterge
                model._clear_screen()
                state = model.get_state()
                print(state["ascii"])
                print(f"Kategori: {state['category']}")
                print(f"Kelime: {state['formatted_word']}")
                print(f"Denenen harfler: {', '.join(state['guessed_letters']) if state['guessed_letters'] else 'Yok'}")
                print(f"Kalan hak: {state['remaining']}")
                print()

                if model.check_win():
                    # Puan verme
                    model.award_win()
                    print("Tebrikler! Kelimeyi doğru bildiniz!")
                    print(f"Kelime: {model.secret_word}")
                    print(f"Puan: +{model.WIN_POINTS}  | Toplam Puan: {model.score}")
                    break
                if model.check_loss():
                    # Puan cezası
                    model.penalize_loss()
                    print("Maalesef kaybettiniz.")
                    print(f"Doğru kelime: {model.secret_word}")
                    print(f"Puan: -{model.LOSS_PENALTY}  | Toplam Puan: {model.score}")
                    break

                guess = model._prompt_guess()
                if guess == '/hak':
                    # Kullanıcı hak satın almak istiyor
                    success = model.purchase_extra_life()
                    if success:
                        print(f"Hak satın alındı. Yeni maksimum hak: {model.max_mistakes} | Kalan puan: {model.score}")
                    else:
                        print(f"Yetersiz puan. {model.POINTS_PER_LIFE} puana 1 hak alabilirsiniz. Mevcut puan: {model.score}")
                    input("Devam etmek için Enter tuşuna basın...")
                    continue
                try:
                    model.process_guess(guess)
                except KeyError as error:
                    print(f"Uyarı: {error}")
                    input("Devam etmek için Enter tuşuna basın...")
                except ValueError as error:
                    print(f"Hata: {error}")
                    input("Devam etmek için Enter tuşuna basın...")

            if not model._ask_replay():
                model._clear_screen()
                print("Oyundan çıkılıyor. Görüşmek üzere!")
                break
    except KeyboardInterrupt:
        print("\nOyun kullanıcı tarafından sonlandırıldı.")
        sys.exit(0)


if __name__ == "__main__":
    _cli_run()
