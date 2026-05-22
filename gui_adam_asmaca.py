# GUI dosyası: `tkinter` ile oluşturulmuş pencere tabanlı Adam Asmaca uygulaması.
# Bu dosya sadece kullanıcı arayüzü (butonlar, canvas, animasyonlar) ile
# ilgilenir; oyun mantığı için `HangmanModel` sınıfını kullanır (ayrılmıştır).

import tkinter as tk
from tkinter import messagebox, font, ttk

from adam_asmaca import HangmanModel

TURKISH_LETTERS = list("abcçdefgğhıijklmnoöprsştuüvyz")


class HangmanGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Adam Asmaca")
        self.root.config(bg="#f0f0f0")
        # pencere boyutu ve merkezleme
        w, h = 720, 520
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        root.geometry(f"{w}x{h}+{x}+{y}")
        root.resizable(False, False)
        self.model = HangmanModel()
        self.model.start_new_game()

        self.mono = font.Font(family="Courier", size=12)

        # Stil ve tema (ttk)
        self.style = ttk.Style(root)
        try:
            self.style.theme_use('clam')
        except Exception:
            pass
        self._configure_styles()

        self.line_color = '#333'
        self.figure_color = '#333'

        # Canvas: görsel hangman
        self.canvas = tk.Canvas(root, width=300, height=300, bg="#f8f8f8", highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, padx=12, pady=12)
        self._draw_static_gallows()

        # Info
        self.info_frame = ttk.Frame(root, style='Light.TFrame')
        self.info_frame.pack(padx=8, pady=4, fill=tk.BOTH, expand=True)

        self.category_label = ttk.Label(self.info_frame, text="Kategori: ", style='Light.TLabel')
        self.category_label.pack(anchor=tk.NW, pady=(6, 0))

        # Skor gösterimi
        self.score_label = ttk.Label(self.info_frame, text=f"Puan: {self.model.score}", style='Light.TLabel')
        self.score_label.pack(anchor=tk.NW, pady=(2, 0))

        self.word_label = ttk.Label(self.info_frame, text="Kelime: ", font=("Helvetica", 18), style='Light.TLabel')
        self.word_label.pack(anchor=tk.NW, pady=(6, 0))

        self.guessed_label = ttk.Label(self.info_frame, text="Denenen harfler: ", style='Light.TLabel')
        self.guessed_label.pack(anchor=tk.NW, pady=(6, 0))

        self.remaining_label = ttk.Label(self.info_frame, text="Kalan hak: ", style='Light.TLabel')
        self.remaining_label.pack(anchor=tk.NW, pady=(6, 0))

        # Letters
        self.right_frame = ttk.Frame(root, style='Light.TFrame')
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.letters_frame = ttk.Frame(self.right_frame)
        self.letters_frame.pack(padx=8, pady=6)

        self.letter_buttons = {}
        cols = 8
        for idx, ch in enumerate(TURKISH_LETTERS):
            btn = ttk.Button(self.letters_frame, text=ch.upper(), width=4, command=lambda c=ch: self.on_guess(c))
            btn.grid(row=idx // cols, column=idx % cols, padx=3, pady=3)
            self.letter_buttons[ch] = btn

        # Control
        self.control_frame = ttk.Frame(self.right_frame)
        self.control_frame.pack(padx=8, pady=6)

        self.restart_btn = ttk.Button(self.control_frame, text="Yeni Oyun", command=self.restart_game, style='Light.TButton')
        self.restart_btn.pack(side=tk.LEFT, padx=4)

        self.quit_btn = ttk.Button(self.control_frame, text="Çıkış", command=root.quit, style='Light.TButton')
        self.quit_btn.pack(side=tk.LEFT, padx=4)
        # Hak satın alma butonu
        self.buy_life_btn = ttk.Button(
            self.control_frame,
            text=f"1 Hak Satın Al ({self.model.POINTS_PER_LIFE} Puan)",
            command=self.on_purchase_life,
            style='Light.TButton',
        )
        self.buy_life_btn.pack(side=tk.LEFT, padx=6)
        # tema toggle
        self.current_theme = 'light'
        self.theme_btn = ttk.Button(self.control_frame, text="Tema: Açık", command=self.toggle_theme, style='Accent.TButton')
        self.theme_btn.pack(side=tk.LEFT, padx=6)

        self.line_color = '#333'
        self.figure_color = '#333'

        self.update_ui()
        # klavye girişini yakalamak için fokus ve binding
        root.bind('<Key>', self._on_keypress)
        root.focus_set()

    # Not: GUI katmanı `HangmanModel`'i çağırarak oyunun durumunu günceller
    # ve yalnızca sunum (çizim, düğme durumları, mesaj kutuları) ile ilgilenir.

    def _configure_styles(self) -> None:
        self.style.configure('Light.TFrame', background='#f0f0f0')
        self.style.configure('Dark.TFrame', background='#2b2b2b')
        self.style.configure('Light.TLabel', background='#f0f0f0', foreground='#111')
        self.style.configure('Dark.TLabel', background='#2b2b2b', foreground='#eee')
        self.style.configure('Light.TButton', background='#e0e0e0', foreground='#111')
        self.style.configure('Dark.TButton', background='#444', foreground='#eee')
        self.style.configure('Accent.TButton', background='#5a9df9', foreground='#fff')
        self.style.map('Accent.TButton', background=[('active', '#4a8cf0')], foreground=[('active', '#fff')])
        self.style.map('Dark.TButton', background=[('active', '#5c5c5c')], foreground=[('active', '#fff')])
        self.style.map('Light.TButton', background=[('active', '#d0d0d0')], foreground=[('active', '#111')])

    def on_guess(self, ch: str) -> None:
        # Harf butonuna tıklama veya klavyeden giriş geldiğinde çalışır.
        btn = self.letter_buttons.get(ch)
        if btn and str(btn.state()) != 'disabled':
            btn.state(['disabled'])
        prev_mistakes = self.model.mistakes
        try:
            self.model.process_guess(ch)
        except KeyError as e:
            messagebox.showinfo("Uyarı", str(e))
            return
        except ValueError as e:
            messagebox.showerror("Hata", str(e))
            return

        loss = self.model.check_loss()
        if self.model.mistakes > prev_mistakes:
            self._draw_hangman(prev_mistakes)
            self._flash_canvas()
            if loss:
                self._gunshot_effect()
                self._animate_new_part(self.model.mistakes, on_complete=self._execute_loss_sequence)
            else:
                self._animate_new_part(self.model.mistakes)
        else:
            self.update_ui()

        if self.model.check_win():
            # Puan ver ve göster
            self.model.award_win()
            messagebox.showinfo("Kazandınız!", f"Tebrikler! Kelime: {self.model.secret_word}\nPuan +{self.model.WIN_POINTS}  Toplam: {self.model.score}")
            if messagebox.askyesno("Tekrar", "Tekrar oynamak ister misiniz?"):
                self.restart_game()
            else:
                self.root.quit()
        elif loss:
            return
        elif self.model.check_loss():
            # Puan düş ve göster
            self.model.penalize_loss()
            messagebox.showinfo("Kaybettiniz", f"Doğru kelime: {self.model.secret_word}\nPuan -{self.model.LOSS_PENALTY}  Toplam: {self.model.score}")
            if messagebox.askyesno("Tekrar", "Tekrar oynamak ister misiniz?"):
                self.restart_game()
            else:
                self.root.quit()

    def _on_keypress(self, event) -> None:
        ch = (event.char or '').lower()
        if not ch or not ch.isalpha():
            return
        # sadece tanımlı Türkçe harfler
        if ch in self.letter_buttons and str(self.letter_buttons[ch]['state']) != 'disabled':
            self.on_guess(ch)

    # Diğer yardımcı fonksiyonlar (animasyon, çizim) yorum satırlarıyla
    # takip edilebilir; burada amaç kodun işleyişini öğrenci/inceleyiciler için
    # açık hale getirmektir.

    def update_ui(self, draw_mistakes: int | None = None) -> None:
        state = self.model.get_state()
        # canvas güncelle
        self._draw_hangman(state['mistakes'] if draw_mistakes is None else draw_mistakes)

        self.category_label.config(text=f"Kategori: {state['category']}")
        self.word_label.config(text=state["formatted_word"]) 
        self.guessed_label.config(text=f"Denenen harfler: {', '.join(state['guessed_letters']) if state['guessed_letters'] else 'Yok'}")
        self.remaining_label.config(text=f"Kalan hak: {state['remaining']}")
        # Skoru güncelle
        self.score_label.config(text=f"Puan: {state['score']}")
        # Butonu etkinleştir/ devre dışı bırak: Yeterli puan yoksa devre dışı bırak
        if state['score'] >= self.model.POINTS_PER_LIFE:
            self.buy_life_btn.state(['!disabled'])
        else:
            self.buy_life_btn.state(['disabled'])

    def on_purchase_life(self) -> None:
        """GUI üzerinden hak satın alma isteğini işler."""
        success = self.model.purchase_extra_life()
        if success:
            messagebox.showinfo("Satın Alma", f"1 hak satın alındı. Yeni maksimum hak: {self.model.max_mistakes}\nKalan puan: {self.model.score}")
        else:
            messagebox.showinfo("Satın Alma", f"Yetersiz puan. {self.model.POINTS_PER_LIFE} puana 1 hak alabilirsiniz. Kalan puan: {self.model.score}")
        self.update_ui()

    def restart_game(self) -> None:
        self.model.start_new_game()
        for btn in self.letter_buttons.values():
            btn.state(['!disabled'])
        # temizle ve yeniden çiz
        self.canvas.delete('all')
        self._draw_static_gallows()
        self.update_ui()

    def toggle_theme(self) -> None:
        self.current_theme = 'dark' if self.current_theme == 'light' else 'light'
        self.theme_btn.config(text=f"Tema: {'Koyu' if self.current_theme=='dark' else 'Açık'}")
        if self.current_theme == 'dark':
            self.root.config(bg="#2b2b2b")
            self.canvas.config(bg="#232323")
            self.line_color = '#ddd'
            self.figure_color = '#ddd'
            self.info_frame.config(style='Dark.TFrame')
            self.right_frame.config(style='Dark.TFrame')
            self.category_label.config(style='Dark.TLabel')
            self.word_label.config(style='Dark.TLabel')
            self.guessed_label.config(style='Dark.TLabel')
            self.remaining_label.config(style='Dark.TLabel')
            self.restart_btn.config(style='Dark.TButton')
            self.quit_btn.config(style='Dark.TButton')
            self.theme_btn.config(style='Accent.TButton')
        else:
            self.root.config(bg="#f0f0f0")
            self.canvas.config(bg="#f8f8f8")
            self.line_color = '#333'
            self.figure_color = '#333'
            self.info_frame.config(style='Light.TFrame')
            self.right_frame.config(style='Light.TFrame')
            self.category_label.config(style='Light.TLabel')
            self.word_label.config(style='Light.TLabel')
            self.guessed_label.config(style='Light.TLabel')
            self.remaining_label.config(style='Light.TLabel')
            self.restart_btn.config(style='Light.TButton')
            self.quit_btn.config(style='Light.TButton')
            self.theme_btn.config(style='Accent.TButton')
        self.canvas.delete('gallows')
        self._draw_static_gallows()
        self.update_ui()

    def _flash_canvas(self, flashes: int = 3, delay: int = 120) -> None:
        # kısa kırmızı flash
        def _do_flash(count: int):
            if count <= 0:
                # geri döndür
                self.canvas.config(bg="#232323" if self.current_theme == 'dark' else "#f8f8f8")
                return
            color = "#ffaaaa" if count % 2 == 1 else ("#222" if self.current_theme == 'dark' else "#f8f8f8")
            self.canvas.config(bg=color)
            self.root.after(delay, lambda: _do_flash(count - 1))

        _do_flash(flashes * 2)

    def _gunshot_effect(self) -> None:
        self.canvas.delete('gunshot')
        self.canvas.delete('bullet')
        # pistolu çiz
        self.canvas.create_rectangle(70, 230, 110, 245, fill='#444', outline='#222', width=2, tags='gunshot')
        self.canvas.create_rectangle(110, 238, 130, 242, fill='#444', outline='#222', width=2, tags='gunshot')
        self.canvas.create_polygon(70, 230, 70, 245, 60, 250, 60, 225, fill='#333', outline='#222', width=2, tags='gunshot')
        # alev
        self.canvas.create_oval(128, 232, 142, 248, fill='#ffd966', outline='', tags='gunshot')
        self.canvas.create_oval(132, 234, 140, 246, fill='#ff7a1a', outline='', tags='gunshot')
        self.canvas.create_oval(134, 236, 138, 244, fill='#ffffff', outline='', tags='gunshot')

        start = (140, 240)
        end = (190, 110)
        self._animate_bullet(start, end, steps=12, delay=70)
        self.root.after(850, self._clear_gunshot)

    def _clear_gunshot(self) -> None:
        self.canvas.delete('gunshot')
        self.canvas.delete('bullet')

    def _execute_loss_sequence(self) -> None:
        self.update_ui()
        self._fall_hangman()
        self._blood_splash()
        self.root.after(1300, self._show_loss_dialog)

    def _fall_hangman(self, steps: int = 8) -> None:
        if steps <= 0:
            return
        self.canvas.move('figure', 0, 8)
        self.canvas.move('temp', 0, 8)
        self.root.after(90, lambda: self._fall_hangman(steps - 1))

    def _blood_splash(self) -> None:
        self.canvas.delete('blood')
        drops = [(-12, -8), (6, -10), (0, 0), (-4, 6), (8, 3)]
        for dx, dy in drops:
            self.canvas.create_oval(198 + dx, 148 + dy, 205 + dx, 155 + dy, fill='#bf0f0f', outline='', tags='blood')
        self._animate_blood_drops()

    def _animate_blood_drops(self, steps: int = 6) -> None:
        if steps <= 0:
            return
        for item in self.canvas.find_withtag('blood'):
            self.canvas.move(item, 0, 5)
        self.root.after(120, lambda: self._animate_blood_drops(steps - 1))

    def _show_loss_dialog(self) -> None:
        messagebox.showinfo("Kaybettiniz", f"Doğru kelime: {self.model.secret_word}")
        if messagebox.askyesno("Tekrar", "Tekrar oynamak ister misiniz?"):
            self.restart_game()
        else:
            self.root.quit()

    def _animate_bullet(self, start: tuple[float, float], end: tuple[float, float], steps: int, delay: int) -> None:
        if steps <= 0:
            self.canvas.delete('bullet')
            return
        self.canvas.delete('bullet')
        x1, y1 = start
        x2, y2 = end
        total = 12
        progress = (total - steps + 1) / total
        current_x = x1 + (x2 - x1) * progress
        current_y = y1 + (y2 - y1) * progress
        self.canvas.create_line(x1, y1, current_x, current_y, fill='#ffcc66', width=4, tags='bullet')
        self.canvas.create_oval(current_x - 5, current_y - 5, current_x + 5, current_y + 5, fill='#ffd966', outline='', tags='bullet')
        self.root.after(delay, lambda: self._animate_bullet(start, end, steps - 1, delay))

    def _animate_new_part(self, mistake: int, on_complete=None) -> None:
        animation = self._get_part_animation(mistake)
        if not animation:
            if on_complete:
                on_complete()
            else:
                self.update_ui()
            return
        self._shake_canvas()
        self._animate_part(animation, on_complete)

    def _get_part_animation(self, mistake: int) -> dict | None:
        parts = {
            1: {"type": "oval", "coords": (170, 80, 230, 140), "start": (200, 110, 200, 110)},
            2: {"type": "line", "coords": (200, 140, 200, 210)},
            3: {"type": "line", "coords": (200, 160, 170, 190)},
            4: {"type": "line", "coords": (200, 160, 230, 190)},
            5: {"type": "line", "coords": (200, 210, 170, 250)},
            6: {"type": "line", "coords": (200, 210, 230, 250)},
        }
        return parts.get(mistake)

    def _animate_part(self, animation: dict, on_complete=None) -> None:
        self.canvas.delete('temp')
        anim_color = '#ff6666'
        if animation["type"] == "oval":
            x1, y1, x2, y2 = animation["start"]
            tx1, ty1, tx2, ty2 = animation["coords"]
            steps = 12
            dx1 = (tx1 - x1) / steps
            dy1 = (ty1 - y1) / steps
            dx2 = (tx2 - x2) / steps
            dy2 = (ty2 - y2) / steps
            self._animate_oval(x1, y1, x2, y2, dx1, dy1, dx2, dy2, anim_color, steps, on_complete)
        else:
            x1, y1, x2, y2 = animation["coords"]
            steps = 10
            dx = (x2 - x1) / steps
            dy = (y2 - y1) / steps
            self._animate_line(x1, y1, x2, y2, dx, dy, anim_color, steps, on_complete)

    def _animate_oval(self, x1: float, y1: float, x2: float, y2: float, dx1: float, dy1: float, dx2: float, dy2: float, color: str, steps: int, on_complete=None) -> None:
        if steps <= 0:
            if on_complete:
                on_complete()
            else:
                self.update_ui()
            return
        self.canvas.delete('temp')
        self.canvas.create_oval(x1, y1, x2, y2, width=3, outline=color, tags='temp')
        self.root.after(40, lambda: self._animate_oval(x1 + dx1, y1 + dy1, x2 + dx2, y2 + dy2, dx1, dy1, dx2, dy2, color, steps - 1, on_complete))

    def _animate_line(self, x1: float, y1: float, x2: float, y2: float, dx: float, dy: float, color: str, steps: int, on_complete=None) -> None:
        if steps <= 0:
            if on_complete:
                on_complete()
            else:
                self.update_ui()
            return
        self.canvas.delete('temp')
        progress = (10 - steps + 1) / 10
        current_x = x1 + dx * (10 - steps + 1)
        current_y = y1 + dy * (10 - steps + 1)
        self.canvas.create_line(x1, y1, current_x, current_y, width=3, fill=color, tags='temp')
        self.root.after(35, lambda: self._animate_line(x1, y1, x2, y2, dx, dy, color, steps - 1, on_complete))

    def _shake_canvas(self, intensity: int = 8, count: int = 6) -> None:
        if count <= 0:
            return
        offset = intensity if count % 2 == 0 else -intensity
        self.canvas.move('figure', offset, 0)
        self.canvas.move('temp', offset, 0)
        self.canvas.move('gallows', offset, 0)
        self.root.after(25, lambda: self._shake_canvas(intensity, count - 1))

    # Canvas çizim yardımcıları
    def _draw_static_gallows(self) -> None:
        c = self.canvas
        # base
        c.create_line(20, 280, 280, 280, width=4, fill=self.line_color, tags='gallows')
        # pole
        c.create_line(60, 280, 60, 40, width=4, fill=self.line_color, tags='gallows')
        c.create_line(60, 40, 200, 40, width=4, fill=self.line_color, tags='gallows')
        c.create_line(200, 40, 200, 80, width=4, fill=self.line_color, tags='gallows')

    def _draw_hangman(self, mistakes: int) -> None:
        c = self.canvas
        # temizle önce figür kısmını sil (gallows dışı)
        c.delete('figure')
        # aşama çizimleri
        # 1: head
        if mistakes >= 1:
            c.create_oval(170, 80, 230, 140, width=3, outline=self.figure_color, tags='figure')
        # 2: body
        if mistakes >= 2:
            c.create_line(200, 140, 200, 210, width=3, fill=self.figure_color, tags='figure')
        # 3: left arm
        if mistakes >= 3:
            c.create_line(200, 160, 170, 190, width=3, fill=self.figure_color, tags='figure')
        # 4: right arm
        if mistakes >= 4:
            c.create_line(200, 160, 230, 190, width=3, fill=self.figure_color, tags='figure')
        # 5: left leg
        if mistakes >= 5:
            c.create_line(200, 210, 170, 250, width=3, fill=self.figure_color, tags='figure')
        # 6: right leg
        if mistakes >= 6:
            c.create_line(200, 210, 230, 250, width=3, fill=self.figure_color, tags='figure')


def main():
    root = tk.Tk()
    app = HangmanGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
