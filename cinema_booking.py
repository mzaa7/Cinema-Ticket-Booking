"""
Cinema Ticket Booking - OOP (Encapsulation, Abstraction, Polymorphism) + Streamlit
Jalankan: streamlit run cinema_booking.py
"""
from __future__ import annotations

import random
import uuid
from abc import ABC, abstractmethod
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components


def rupiah(n: int) -> str:
    return "Rp " + f"{int(n):,}".replace(",", ".")


# =====================================================================
# MODEL OOP
# =====================================================================
class SeatUnavailableError(Exception):
    """Dilempar saat kursi sudah dipesan atau tidak ditemukan."""


# ---------- ABSTRACTION + POLYMORPHISM: Seat ----------
class Seat(ABC):
    """Kelas abstrak kursi. Subclass wajib mendefinisikan kategori & harga."""

    def __init__(self, row: str, number: int):
        self.__row = row            # ENCAPSULATION: atribut private
        self.__number = number
        self.__booked = False

    @property
    def label(self) -> str:
        return f"{self.__row}{self.__number}"

    @property
    def row(self) -> str:
        return self.__row

    @property
    def number(self) -> int:
        return self.__number

    @property
    def is_booked(self) -> bool:
        return self.__booked

    def book(self) -> None:
        if self.__booked:
            raise SeatUnavailableError(f"Kursi {self.label} sudah terisi.")
        self.__booked = True

    @property
    @abstractmethod
    def category(self) -> str: ...

    @property
    @abstractmethod
    def base_price(self) -> int: ...

    @abstractmethod
    def final_price(self, multiplier: float) -> int:
        """Harga akhir berbeda untuk tiap jenis kursi (polymorphism)."""


class RegularSeat(Seat):
    category = "Regular"
    base_price = 45_000

    def final_price(self, multiplier: float) -> int:
        return int(self.base_price * multiplier)


class VIPSeat(Seat):
    category = "VIP"
    base_price = 65_000

    def final_price(self, multiplier: float) -> int:
        return int(self.base_price * multiplier) + 5_000  # layanan recliner


class SweetboxSeat(Seat):
    category = "Sweetbox"
    base_price = 90_000

    def final_price(self, multiplier: float) -> int:
        return int(self.base_price * multiplier) + 10_000  # kursi berdua


# ---------- Movie ----------
class Movie:
    def __init__(self, movie_id, title, genre, duration, rating, age, emoji, gradient, synopsis):
        self.__id, self.__title, self.__genre = movie_id, title, genre
        self.__duration, self.__rating, self.__age = duration, rating, age
        self.__emoji, self.__gradient, self.__synopsis = emoji, gradient, synopsis

    id = property(lambda s: s.__id)
    title = property(lambda s: s.__title)
    genre = property(lambda s: s.__genre)
    duration = property(lambda s: s.__duration)
    rating = property(lambda s: s.__rating)
    age = property(lambda s: s.__age)
    emoji = property(lambda s: s.__emoji)
    gradient = property(lambda s: s.__gradient)
    synopsis = property(lambda s: s.__synopsis)


# ---------- Showtime (mengelola kursi) ----------
class Showtime:
    ROWS = "ABCDEFGH"
    COLS = 10
    SEAT_BY_ROW = {**{r: RegularSeat for r in "ABCD"}, **{r: VIPSeat for r in "EFG"}, "H": SweetboxSeat}

    def __init__(self, sid: str, movie: Movie, day: str, time: str, studio: str, multiplier: float):
        self.__id, self.__movie = sid, movie
        self.__day, self.__time, self.__studio = day, time, studio
        self.__multiplier = multiplier
        self.__seats = {}
        for r in self.ROWS:
            for n in range(1, self.COLS + 1):
                seat = self.SEAT_BY_ROW[r](r, n)  # polymorphic creation
                self.__seats[seat.label] = seat
        rnd = random.Random(sid)  # simulasi kursi yang sudah terjual
        for label in rnd.sample(list(self.__seats), 28):
            self.__seats[label].book()

    id = property(lambda s: s.__id)
    movie = property(lambda s: s.__movie)
    day = property(lambda s: s.__day)
    time = property(lambda s: s.__time)
    studio = property(lambda s: s.__studio)
    multiplier = property(lambda s: s.__multiplier)

    def seat(self, label: str) -> Seat:
        if label not in self.__seats:
            raise SeatUnavailableError(f"Kursi {label} tidak ada.")
        return self.__seats[label]

    def available_count(self) -> int:
        return sum(not s.is_booked for s in self.__seats.values())

    def book_seats(self, labels: list[str]) -> int:
        """Atomik: cek semua dulu, baru pesan. Mengembalikan subtotal."""
        seats = [self.seat(l) for l in labels]
        for s in seats:
            if s.is_booked:
                raise SeatUnavailableError(f"Kursi {s.label} baru saja terisi.")
        for s in seats:
            s.book()
        return sum(s.final_price(self.__multiplier) for s in seats)

    def describe(self) -> str:
        return f"{self.__day}, {self.__time} - {self.__studio}"


# ---------- ABSTRACTION + POLYMORPHISM: Payment ----------
class Payment(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def icon(self) -> str: ...

    @abstractmethod
    def fee(self, amount: int) -> int: ...

    def pay(self, amount: int) -> dict:
        fee = self.fee(amount)
        return {"method": self.name, "fee": fee, "total": amount + fee}


class EWalletPayment(Payment):
    name, icon = "E-Wallet", "📱"

    def fee(self, amount: int) -> int:
        return 0  # gratis biaya


class BankTransferPayment(Payment):
    name, icon = "Transfer Bank", "🏦"

    def fee(self, amount: int) -> int:
        return 2_500  # biaya flat


class CreditCardPayment(Payment):
    name, icon = "Kartu Kredit", "💳"

    def fee(self, amount: int) -> int:
        return int(amount * 0.02)  # 2% dari total


# ---------- Booking ----------
class Booking:
    def __init__(self, showtime: Showtime, labels: list[str], customer: str, subtotal: int, receipt: dict):
        self.__code = "CNX-" + uuid.uuid4().hex[:6].upper()
        self.__showtime, self.__labels, self.__customer = showtime, labels, customer
        self.__subtotal, self.__receipt = subtotal, receipt
        self.__created = datetime.now()

    code = property(lambda s: s.__code)
    showtime = property(lambda s: s.__showtime)
    seats = property(lambda s: list(s.__labels))  # salinan, bukan referensi asli
    customer = property(lambda s: s.__customer)
    subtotal = property(lambda s: s.__subtotal)
    receipt = property(lambda s: dict(s.__receipt))
    created = property(lambda s: s.__created)


# ---------- Facade: BookingSystem ----------
class BookingSystem:
    def __init__(self):
        self.__movies = [
            Movie("m1", "Senja di Kota Tua", "Drama", 118, 8.4, "13+", "🌇", "from-amber-500 to-rose-600",
                  "Dua sahabat lama bertemu kembali di Batavia lama dan membuka rahasia keluarga."),
            Movie("m2", "Galaksi Terakhir", "Sci-Fi", 142, 8.9, "13+", "🚀", "from-indigo-500 to-cyan-500",
                  "Awak kapal antariksa mencari rumah baru setelah Bumi tak lagi bisa dihuni."),
            Movie("m3", "Rumah di Ujung Gang", "Horor", 99, 7.6, "17+", "👻", "from-slate-600 to-purple-800",
                  "Keluarga muda pindah ke rumah murah dan mendengar ketukan dari dinding kamar anak."),
            Movie("m4", "Lari Dari Hujan", "Komedi", 105, 8.1, "SU", "🌧️", "from-emerald-500 to-teal-700",
                  "Kurir motor yang selalu sial harus mengantar paket penting sebelum tengah malam."),
        ]
        slots = [("Hari ini", "13:15", 1.0), ("Hari ini", "16:40", 1.0), ("Hari ini", "19:30", 1.2),
                 ("Besok", "14:00", 1.1), ("Besok", "20:15", 1.25)]
        self.__showtimes = {}
        for m in self.__movies:
            for i, (day, t, mul) in enumerate(slots):
                sid = f"{m.id}-{i}"
                self.__showtimes[sid] = Showtime(sid, m, day, t, f"Studio {1 + (i + len(m.id)) % 4}", mul)
        self.__bookings: list[Booking] = []

    @property
    def movies(self):
        return list(self.__movies)

    @property
    def bookings(self):
        return list(self.__bookings)

    def movie(self, mid: str) -> Movie:
        return next(m for m in self.__movies if m.id == mid)

    def showtime(self, sid: str) -> Showtime:
        return self.__showtimes[sid]

    def showtimes_for(self, mid: str) -> list[Showtime]:
        return [s for s in self.__showtimes.values() if s.movie.id == mid]

    def create_booking(self, sid: str, labels: list[str], customer: str, payment: Payment) -> Booking:
        st_ = self.showtime(sid)
        subtotal = st_.book_seats(labels)
        booking = Booking(st_, labels, customer, subtotal, payment.pay(subtotal))
        self.__bookings.append(booking)
        return booking


PAYMENTS: list[Payment] = [EWalletPayment(), BankTransferPayment(), CreditCardPayment()]


# =====================================================================
# UI (Streamlit + CSS + Tailwind)
# =====================================================================
st.set_page_config(page_title="Cinemax - Pesan Tiket", page_icon="🎟️", layout="wide")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Bricolage Grotesque', sans-serif; }
.stApp { background: radial-gradient(1200px 600px at 10% -10%, #2b1d4a 0%, #14101f 55%) fixed; color: #f3eefb; }
header[data-testid="stHeader"], #MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 1.5rem; max-width: 1180px; }
h1, h2, h3, label, p, span { color: #f3eefb; }
section[data-testid="stSidebar"] { background: #1a1428; border-right: 1px solid rgba(255,255,255,.08); }
.stButton > button {
  border-radius: 14px; border: 1px solid rgba(255,255,255,.14); background: rgba(255,255,255,.06);
  color: #f3eefb; font-weight: 600; transition: all .15s ease; padding: .45rem .6rem;
}
.stButton > button:hover { border-color: #f4b942; color: #f4b942; background: rgba(244,185,66,.08); }
.stButton > button[kind="primary"] { background: #f4b942; color: #1a1428; border-color: #f4b942; }
.stButton > button[kind="primary"]:hover { background: #ffd067; color: #1a1428; }
.stButton > button:disabled { background: rgba(255,255,255,.03); color: rgba(255,255,255,.22);
  border-color: rgba(255,255,255,.05); text-decoration: line-through; }
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div { background: rgba(255,255,255,.06); border-radius: 12px; }
div[role="radiogroup"] label { background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1);
  padding: .35rem .8rem; border-radius: 999px; }
div[data-testid="stHorizontalBlock"] { gap: .4rem; }
iframe { border: 0; width: 100%; }

/* ---------- Responsif: tablet & mobile ---------- */
@media (max-width: 900px) {
  .block-container { padding-left: 1rem; padding-right: 1rem; }
}
@media (max-width: 640px) {
  .block-container { padding: 1rem .6rem 3rem; }
  h2 { font-size: 1.35rem !important; }
  h3 { font-size: 1.15rem !important; }
  /* Streamlit menumpuk kolom di layar sempit; denah kursi harus tetap satu baris */
  div[data-testid="stHorizontalBlock"]:has(.seat-row) {
    flex-wrap: nowrap !important; gap: .15rem !important; margin-bottom: -.55rem;
  }
  div[data-testid="stHorizontalBlock"]:has(.seat-row) > div[data-testid="stColumn"],
  div[data-testid="stHorizontalBlock"]:has(.seat-row) > div[data-testid="column"] {
    min-width: 0 !important; width: auto !important; flex: 1 1 0 !important;
  }
  div[data-testid="stHorizontalBlock"]:has(.seat-row) .stButton > button {
    padding: .15rem 0 !important; min-height: 1.85rem; font-size: .68rem; border-radius: 8px;
  }
  .seat-cat { display: none; }
  div[role="radiogroup"] { gap: .35rem; }
  div[role="radiogroup"] label { padding: .25rem .6rem; font-size: .85rem; }
}
</style>
""",
    unsafe_allow_html=True,
)


def tw(body: str, height: int) -> None:
    """Render HTML ber-Tailwind (CDN) lewat iframe."""
    components.html(
        f"""<meta name="viewport" content="width=device-width, initial-scale=1">
<script src="https://cdn.tailwindcss.com/3.4.17"></script>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800&display=swap" rel="stylesheet">
<style>body{{margin:0;background:transparent;font-family:'Bricolage Grotesque',sans-serif;color:#f3eefb}}
#w{{display:flow-root;padding:4px}}</style>
<div id="w">{body}</div>
<script>
(function () {{
  var w = document.getElementById('w');
  function fit() {{
    try {{ window.frameElement.style.height = (w.offsetHeight + 2) + 'px'; }} catch (e) {{}}
  }}
  new ResizeObserver(fit).observe(w);
  window.addEventListener('load', fit);
  setTimeout(fit, 300); setTimeout(fit, 1000);
}})();
</script>""",
        height=height,
    )


def init_state() -> None:
    ss = st.session_state
    ss.setdefault("sys", BookingSystem())
    ss.setdefault("step", "home")
    ss.setdefault("movie_id", None)
    ss.setdefault("selected", [])
    ss.setdefault("last_booking", None)


def go(step: str, **kw) -> None:
    st.session_state.step = step
    for k, v in kw.items():
        st.session_state[k] = v


def toggle_seat(label: str) -> None:
    sel = st.session_state.selected
    sel.remove(label) if label in sel else sel.append(label)


def clear_selection() -> None:
    st.session_state.selected = []


def stepper() -> None:
    steps = [("home", "Pilih film"), ("seats", "Pilih kursi"), ("payment", "Pembayaran"), ("ticket", "E-tiket")]
    idx = [s[0] for s in steps].index(st.session_state.step)
    items = ""
    for i, (_, name) in enumerate(steps):
        done, active = i < idx, i == idx
        cls = "bg-amber-400 text-slate-900" if (done or active) else "bg-white/10 text-white/50"
        ring = "ring-4 ring-amber-400/30" if active else ""
        line = '<div class="flex-1 h-px bg-white/15 mx-2 sm:mx-3"></div>' if i < len(steps) - 1 else ""
        label_cls = "font-semibold" if active else "text-white/50 hidden sm:inline"
        items += f'<div class="flex items-center {"flex-1" if line else ""}"><div class="w-8 h-8 shrink-0 rounded-full grid place-items-center text-sm font-bold {cls} {ring}">{"✓" if done else i + 1}</div><span class="ml-2 text-sm whitespace-nowrap {label_cls}">{name}</span>{line}</div>'
    tw(f'<div class="flex items-center w-full py-2">{items}</div>', 56)


# ---------------------------- Halaman ----------------------------
def page_home(system: BookingSystem) -> None:
    tw(
        """<div class="relative overflow-hidden rounded-3xl p-5 sm:p-8 bg-gradient-to-br from-amber-400 via-orange-500 to-rose-600 text-slate-900">
        <div class="absolute -right-4 -top-4 text-[6rem] sm:text-[9rem] opacity-20 rotate-12">🎟️</div>
        <h1 class="relative text-2xl sm:text-4xl font-extrabold leading-tight max-w-xl">Pesan tiket, pilih kursi, langsung masuk studio.</h1>
        <p class="relative mt-2 text-sm sm:text-base text-slate-900/80 max-w-lg">Lima jam tayang tiap hari, kursi Regular sampai Sweetbox, bayar lewat e-wallet, transfer, atau kartu.</p>
        </div>""",
        190,
    )
    st.write("")
    st.subheader("Sedang tayang")
    cols = st.columns(len(system.movies))
    for col, m in zip(cols, system.movies):
        with col:
            tw(
                f"""<div class="rounded-2xl overflow-hidden bg-[#1f1833] border border-white/10">
                <div class="h-36 grid place-items-center text-6xl bg-gradient-to-br {m.gradient}">{m.emoji}</div>
                <div class="p-4">
                  <div class="flex items-center justify-between text-xs">
                    <span class="px-2 py-1 rounded-full bg-white/10">{m.genre}</span>
                    <span class="text-amber-300 font-semibold">★ {m.rating}</span></div>
                  <h3 class="mt-3 font-bold text-lg leading-snug">{m.title}</h3>
                  <p class="text-xs text-white/50 mt-1">{m.duration} menit, usia {m.age}</p>
                  <p class="text-xs text-white/70 mt-2 leading-relaxed">{m.synopsis}</p>
                </div></div>""",
                330,
            )
            st.button("Pilih film", key=f"pick_{m.id}", use_container_width=True, type="primary",
                      on_click=lambda mid=m.id: (go("seats", movie_id=mid), clear_selection()))


def page_seats(system: BookingSystem) -> None:
    ss = st.session_state
    movie = system.movie(ss.movie_id)
    shows = system.showtimes_for(movie.id)
    ids = [s.id for s in shows]
    if ss.get("showtime_id") not in ids:
        saved = ss.get("active_showtime_id")
        ss.showtime_id = saved if saved in ids else ids[0]

    tw(
        f"""<div class="flex items-center gap-4 rounded-2xl p-4 bg-white/5 border border-white/10">
        <div class="w-14 h-14 rounded-xl grid place-items-center text-3xl bg-gradient-to-br {movie.gradient}">{movie.emoji}</div>
        <div><h2 class="text-xl font-bold">{movie.title}</h2>
        <p class="text-sm text-white/60">{movie.genre}, {movie.duration} menit, usia {movie.age}</p></div></div>""",
        96,
    )
    st.radio("Jadwal tayang", ids, key="showtime_id", horizontal=True, on_change=clear_selection,
             format_func=lambda i: f"{system.showtime(i).day} {system.showtime(i).time}")
    ss.active_showtime_id = ss.showtime_id  # key non-widget, tetap ada di halaman lain
    show = system.showtime(ss.showtime_id)

    left, right = st.columns([2.3, 1])
    with left:
        tw(
            """<div class="px-10"><div class="h-2 rounded-full bg-gradient-to-r from-transparent via-amber-300 to-transparent shadow-[0_8px_30px_rgba(244,185,66,.5)]"></div>
            <p class="text-center text-xs text-white/40 mt-2">Layar</p></div>""",
            50,
        )
        for r in Showtime.ROWS:
            cols = st.columns([0.9] + [1] * Showtime.COLS)
            cat = show.seat(f"{r}1").category
            cols[0].markdown(f"<div class='seat-row' style='padding-top:.4rem;font-weight:700;white-space:nowrap'>{r} <span class='seat-cat' style='font-size:.65rem;opacity:.5'>{cat}</span></div>",
                             unsafe_allow_html=True)
            for n in range(1, Showtime.COLS + 1):
                seat = show.seat(f"{r}{n}")
                chosen = seat.label in ss.selected
                cols[n].button(str(n), key=f"s_{show.id}_{seat.label}", disabled=seat.is_booked,
                               type="primary" if chosen else "secondary", on_click=toggle_seat,
                               args=(seat.label,), use_container_width=True)
        tw(
            """<div class="flex flex-wrap gap-4 justify-center text-xs text-white/70 pt-2">
            <span class="flex items-center gap-2"><i class="w-4 h-4 rounded bg-white/15 border border-white/20"></i>Tersedia</span>
            <span class="flex items-center gap-2"><i class="w-4 h-4 rounded bg-amber-400"></i>Dipilih</span>
            <span class="flex items-center gap-2"><i class="w-4 h-4 rounded bg-white/5 border border-white/5"></i>Terisi</span>
            <span>Baris A-D Regular, E-G VIP, H Sweetbox</span></div>""",
            50,
        )
    with right:
        seats = [show.seat(l) for l in sorted(ss.selected)]
        subtotal = sum(s.final_price(show.multiplier) for s in seats)
        rows = "".join(
            f'<div class="flex justify-between text-sm py-1"><span>{s.label} <span class="text-white/50">{s.category}</span></span><span>{rupiah(s.final_price(show.multiplier))}</span></div>'
            for s in seats
        ) or '<p class="text-sm text-white/50 py-3">Belum ada kursi dipilih. Klik nomor kursi di denah.</p>'
        tw(
            f"""<div class="rounded-2xl p-5 bg-[#1f1833] border border-white/10">
            <h3 class="font-bold text-lg">Ringkasan</h3>
            <p class="text-sm text-white/60 mb-3">{show.describe()}, {show.available_count()} kursi tersisa</p>
            <div class="divide-y divide-white/10">{rows}</div>
            <div class="flex justify-between mt-4 pt-3 border-t border-white/15 font-bold text-lg text-amber-300">
            <span>Subtotal</span><span>{rupiah(subtotal)}</span></div></div>""",
            110 + 36 * max(len(seats), 1) + 60,
        )
        st.button("Lanjut ke pembayaran", type="primary", use_container_width=True,
                  disabled=not seats, on_click=go, args=("payment",))
        st.button("Ganti film", use_container_width=True, on_click=go, args=("home",))


def page_payment(system: BookingSystem) -> None:
    ss = st.session_state
    show = system.showtime(ss.active_showtime_id)
    seats = [show.seat(l) for l in sorted(ss.selected)]
    subtotal = sum(s.final_price(show.multiplier) for s in seats)

    left, right = st.columns([1.3, 1])
    with left:
        st.subheader("Data pemesan")
        name = st.text_input("Nama lengkap", key="cust_name", placeholder="Contoh: Budi Santoso")
        st.text_input("Email untuk e-tiket", key="cust_email", placeholder="nama@email.com")
        st.subheader("Metode pembayaran")
        method = st.radio("Metode", PAYMENTS, format_func=lambda p: f"{p.icon} {p.name}", horizontal=True,
                          label_visibility="collapsed")
    receipt = method.pay(subtotal)  # polymorphism: biaya dihitung berbeda tiap metode
    with right:
        tw(
            f"""<div class="rounded-2xl p-5 bg-[#1f1833] border border-white/10">
            <h3 class="font-bold text-lg">{show.movie.title}</h3>
            <p class="text-sm text-white/60">{show.describe()}</p>
            <p class="text-sm mt-3">Kursi: <b>{", ".join(s.label for s in seats)}</b></p>
            <div class="mt-4 space-y-1 text-sm">
              <div class="flex justify-between"><span class="text-white/60">Subtotal</span><span>{rupiah(subtotal)}</span></div>
              <div class="flex justify-between"><span class="text-white/60">Biaya {method.name}</span><span>{rupiah(receipt["fee"])}</span></div>
              <div class="flex justify-between pt-3 mt-2 border-t border-white/15 text-lg font-bold text-amber-300"><span>Total bayar</span><span>{rupiah(receipt["total"])}</span></div>
            </div></div>""",
            250,
        )
        if st.button(f"Bayar {rupiah(receipt['total'])}", type="primary", use_container_width=True):
            if not name.strip():
                st.error("Isi nama lengkap dulu agar tiket bisa diterbitkan.")
            else:
                try:
                    ss.last_booking = system.create_booking(show.id, sorted(ss.selected), name.strip(), method)
                    go("ticket")
                    st.rerun()
                except SeatUnavailableError as e:
                    st.error(f"{e} Pilih kursi lain.")
                    clear_selection()
        st.button("Kembali ke kursi", use_container_width=True, on_click=go, args=("seats",))


def page_ticket() -> None:
    b: Booking = st.session_state.last_booking
    show = b.showtime
    rnd = random.Random(b.code)
    bars = "".join(f'<i class="inline-block h-12 bg-slate-900" style="width:{rnd.choice([2, 3, 5])}px;margin-right:{rnd.choice([2, 3])}px"></i>' for _ in range(38))
    st.success("Pembayaran berhasil. Tiket Anda sudah terbit.")
    tw(
        f"""<div class="max-w-2xl mx-auto flex flex-col sm:flex-row rounded-3xl overflow-hidden shadow-2xl">
        <div class="flex-1 p-5 sm:p-6 bg-gradient-to-br {show.movie.gradient}">
          <p class="text-sm text-white/80">{show.studio}</p>
          <h2 class="text-2xl sm:text-3xl font-extrabold mt-1">{show.movie.emoji} {show.movie.title}</h2>
          <div class="grid grid-cols-3 gap-3 mt-6 text-sm">
            <div><p class="text-white/70">Tanggal</p><p class="font-bold">{show.day}</p></div>
            <div><p class="text-white/70">Jam</p><p class="font-bold">{show.time}</p></div>
            <div><p class="text-white/70">Kursi</p><p class="font-bold">{", ".join(b.seats)}</p></div>
          </div>
          <p class="mt-6 text-sm text-white/80">Atas nama</p><p class="font-bold text-lg">{b.customer}</p>
        </div>
        <div class="w-full sm:w-52 p-5 bg-amber-50 text-slate-900 border-t-4 sm:border-t-0 sm:border-l-4 border-dashed border-slate-300 text-center">
          <p class="text-xs text-slate-500">Kode booking</p>
          <p class="font-extrabold text-xl tracking-wide">{b.code}</p>
          <div class="mt-3 overflow-hidden whitespace-nowrap">{bars}</div>
          <p class="text-xs text-slate-500 mt-3">Dibayar via {b.receipt["method"]}</p>
          <p class="font-bold">{rupiah(b.receipt["total"])}</p>
        </div></div>""",
        260,
    )
    st.button("Pesan tiket lagi", type="primary", on_click=go, args=("home",))


def sidebar(system: BookingSystem) -> None:
    with st.sidebar:
        st.markdown("### 🎟️ Cinemax")
        st.caption("Riwayat pemesanan sesi ini")
        if not system.bookings:
            st.info("Belum ada pesanan. Pilih film untuk mulai.")
        for b in reversed(system.bookings):
            with st.expander(f"{b.code}: {b.showtime.movie.title}"):
                st.write(f"{b.showtime.describe()}")
                st.write(f"Kursi: {', '.join(b.seats)}")
                st.write(f"Total: {rupiah(b.receipt['total'])}")
        st.button("Beranda", use_container_width=True, on_click=go, args=("home",))


def main() -> None:
    init_state()
    system: BookingSystem = st.session_state.sys
    sidebar(system)
    stepper()
    step = st.session_state.step
    if step == "home":
        page_home(system)
    elif step == "seats":
        page_seats(system)
    elif step == "payment":
        page_payment(system)
    else:
        page_ticket()


main()
