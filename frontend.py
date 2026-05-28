import tkinter as tk
import backend
import data

BG      = "#1e1e2e"
ACCENT  = "#4ecca3"
TEXT    = "black"
MUTED   = "#A6ADCC"
CARD    = "#292d3e"


class KioskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("키오스크")
        self.root.geometry("400x520")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.order_type = None

        container = tk.Frame(root, bg=BG)
        container.pack(fill="both", expand=True)

        self.frames = {}
        for F in (HomeScreen, ProductScreen, PaymentScreen):
            frame = F(container, self)
            self.frames[F] = frame
            frame.place(relwidth=1, relheight=1)

        self.show_frame(HomeScreen)

    def show_frame(self, cls):
        frame = self.frames[cls]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()

    def reset_cart(self):
        data.cart["count"] = 0
        data.cart["total"] = 0

    def order_type_icon(self):
        return "🏠 매장" if self.order_type == "매장" else "🛍️ 포장"


class HomeScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app

        tk.Label(self, text="🍔", font=("Arial", 52), bg=BG).pack(pady=(60, 6))
        tk.Label(self, text="키오스크", font=("Arial", 22, "bold"), bg=BG, fg=TEXT).pack()
        tk.Label(self, text="주문 방식을 선택해주세요",
                 font=("Arial", 11), bg=BG, fg=MUTED).pack(pady=(6, 40))

        row = tk.Frame(self, bg=BG)
        row.pack()

        for icon, label, value in [("🏠", "매장에서\n먹고 가기", "매장"),
                                    ("🛍️", "포장해서\n가져가기", "포장")]:
            btn = tk.Button(row,
                            text=f"{icon}\n{label}",
                            font=("Arial", 13, "bold"),
                            bg=CARD, fg=TEXT,
                            activebackground=ACCENT, activeforeground=BG,
                            width=10, height=5,
                            relief="flat", cursor="hand2",
                            command=lambda v=value: self._select(v))
            btn.pack(side="left", padx=14)

    def _select(self, order_type):
        self.app.order_type = order_type
        self.app.reset_cart()
        self.app.show_frame(ProductScreen)


class ProductScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app

        self.badge = tk.Label(self, text="", font=("Arial", 11), bg=BG, fg=MUTED)
        self.badge.pack(pady=(18, 0))

        tk.Label(self, text="메뉴 선택",
                 font=("Arial", 16, "bold"), bg=BG, fg=TEXT).pack(pady=(4, 24))

        tk.Button(self,
                  text=f"🍔  {data.menu['name']}  ₩{data.menu['price']:,}",
                  font=("Arial", 13),
                  bg=ACCENT, fg=BG,
                  activebackground="#3ab891",
                  relief="flat", cursor="hand2",
                  padx=24, pady=14,
                  command=self._add).pack()

        self.cart_label = tk.Label(self,
                                   text="주문 수: 0개  |  합계: ₩0",
                                   font=("Arial", 13), bg=BG, fg=TEXT)
        self.cart_label.pack(pady=20)

        row = tk.Frame(self, bg=BG)
        row.pack(pady=6)

        tk.Button(row, text="← 처음으로",
                  font=("Arial", 11), bg=CARD, fg=MUTED,
                  relief="flat", cursor="hand2", padx=16, pady=8,
                  command=self._go_home).grid(row=0, column=0, padx=8)

        self.pay_btn = tk.Button(row, text="결제하기 →",
                                 font=("Arial", 11, "bold"),
                                 bg=ACCENT, fg=BG,
                                 relief="flat", cursor="hand2",
                                 padx=16, pady=8,
                                 state="disabled",
                                 command=lambda: self.app.show_frame(PaymentScreen))
        self.pay_btn.grid(row=0, column=1, padx=8)

    def on_show(self):
        cart = backend.get_cart()
        self.badge.config(text=f"[{self.app.order_type_icon()}] 주문")
        self.cart_label.config(
            text=f"주문 수: {cart['count']}개  |  합계: ₩{cart['total']:,}")
        self.pay_btn.config(state="disabled" if cart["count"] == 0 else "normal")

    def _add(self):
        backend.add()
        cart = backend.get_cart()
        self.cart_label.config(
            text=f"주문 수: {cart['count']}개  |  합계: ₩{cart['total']:,}")
        self.pay_btn.config(state="normal")

    def _go_home(self):
        self.app.reset_cart()
        self.app.show_frame(HomeScreen)


class PaymentScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app

        tk.Label(self, text="결제", font=("Arial", 16, "bold"), bg=BG, fg=TEXT).pack(pady=(28, 10))

        # 주문 요약 카드
        card = tk.Frame(self, bg=CARD, padx=22, pady=16)
        card.pack(padx=32, fill="x", pady=4)

        tk.Label(card, text="주문 내역",
                 font=("Arial", 10, "bold"), bg=CARD, fg=MUTED).pack(anchor="w")

        self.type_label  = tk.Label(card, text="", font=("Arial", 11), bg=CARD, fg=TEXT)
        self.type_label.pack(anchor="w", pady=(6, 0))

        self.item_label  = tk.Label(card, text="", font=("Arial", 11), bg=CARD, fg=TEXT)
        self.item_label.pack(anchor="w")

        tk.Frame(card, bg=MUTED, height=1).pack(fill="x", pady=10)

        self.total_label = tk.Label(card, text="", font=("Arial", 14, "bold"), bg=CARD, fg=ACCENT)
        self.total_label.pack(anchor="e")

        # 결제 수단
        tk.Label(self, text="결제 수단",
                 font=("Arial", 11), bg=BG, fg=MUTED).pack(pady=(22, 8))

        self.method_var = tk.StringVar(value="카드")
        row = tk.Frame(self, bg=BG)
        row.pack()
        for icon, method in [("💳", "카드"), ("💵", "현금"), ("📱", "간편결제")]:
            tk.Radiobutton(row,
                           text=f"{icon} {method}",
                           variable=self.method_var, value=method,
                           font=("Arial", 11),
                           bg=BG, fg=TEXT,
                           selectcolor=CARD,
                           activebackground=BG,
                           cursor="hand2").pack(side="left", padx=10)

        # 버튼
        btn_row = tk.Frame(self, bg=BG)
        btn_row.pack(pady=28)

        tk.Button(btn_row, text="← 뒤로",
                  font=("Arial", 11), bg=CARD, fg=MUTED,
                  relief="flat", cursor="hand2", padx=16, pady=8,
                  command=lambda: self.app.show_frame(ProductScreen)).grid(row=0, column=0, padx=8)

        tk.Button(btn_row, text="✓ 결제 완료",
                  font=("Arial", 12, "bold"),
                  bg=ACCENT, fg=BG,
                  activebackground="#3ab891",
                  relief="flat", cursor="hand2",
                  padx=20, pady=8,
                  command=self._confirm).grid(row=0, column=1, padx=8)

    def on_show(self):
        cart = backend.get_cart()
        self.type_label.config(text=self.app.order_type_icon())
        self.item_label.config(text=f"{data.menu['name']}  x{cart['count']}")
        self.total_label.config(text=f"합계  ₩{cart['total']:,}")

    def _confirm(self):
        popup = tk.Toplevel(self.app.root)
        popup.title("")
        popup.geometry("300x200")
        popup.configure(bg=BG)
        popup.resizable(False, False)
        popup.grab_set()

        tk.Label(popup, text="✅", font=("Arial", 40), bg=BG).pack(pady=(24, 4))
        tk.Label(popup, text="결제가 완료되었습니다!",
                 font=("Arial", 13, "bold"), bg=BG, fg=TEXT).pack()
        tk.Label(popup, text=f"{self.method_var.get()} 결제 · {self.app.order_type}",
                 font=("Arial", 10), bg=BG, fg=MUTED).pack(pady=4)

        def go_home():
            popup.destroy()
            self.app.reset_cart()
            self.app.show_frame(HomeScreen)

        tk.Button(popup, text="확인",
                  font=("Arial", 11), bg=ACCENT, fg=BG,
                  relief="flat", padx=24, pady=6, cursor="hand2",
                  command=go_home).pack(pady=12)


if __name__ == "__main__":
    root = tk.Tk()
    KioskApp(root)
    root.mainloop()
