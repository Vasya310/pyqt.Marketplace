import sys
import os
import csv
import sqlite3
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QDialog, QWidget, QVBoxLayout, QHBoxLayout,
    QFormLayout, QLabel, QPushButton, QLineEdit, QComboBox, QDoubleSpinBox,
    QTabWidget, QTableWidget, QTableWidgetItem, QTextBrowser, QMessageBox,
    QInputDialog, QHeaderView, QAbstractItemView, QFileDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont, QAction, QIcon

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_NAME = os.path.join(BASE_DIR, "school_journal.db")

START_BALANCE = 100000.0

CATEGORIES = [
    "Электроника",
    "Компьютеры и комплектующие",
    "Спорт и отдых",
    "Одежда и обувь",
    "Периферия и аксессуары"
]

CARD_COLORS = {
    "Синий": "#4A90E2",
    "Бирюзовый": "#50E3C2",
    "Оранжевый": "#F5A623",
    "Красный": "#D0021B",
    "Фиолетовый": "#9013FE",
    "Зеленый": "#7ED321"
}


class DatabaseManager:
    def __init__(self, db_name):
        self.db_name = db_name
        self.init_tables()

    def connect(self):
        return sqlite3.connect(self.db_name)

    def init_tables(self):
        conn = self.connect()
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                seller TEXT NOT NULL,
                tag TEXT NOT NULL,
                color TEXT NOT NULL,
                aggressiveness REAL NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                balance REAL NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_title TEXT NOT NULL,
                category TEXT NOT NULL,
                seller TEXT NOT NULL,
                final_price REAL NOT NULL,
                purchase_date TEXT NOT NULL,
                review TEXT DEFAULT 'Без отзыва'
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS trade_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_title TEXT NOT NULL,
                seller TEXT NOT NULL,
                offered_price REAL NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        cur.execute("SELECT COUNT(*) FROM users")
        if cur.fetchone()[0] == 0:
            cur.execute(
                "INSERT INTO users (id, username, balance) VALUES (1, 'Покупатель', ?)",
                (START_BALANCE,)
            )

        cur.execute("SELECT COUNT(*) FROM products")
        if cur.fetchone()[0] == 0:
            initial_products = [
                ("iPhone 13 Pro", "Электроника", 65000.0, "Бот_Антон", "TEL", "#4A90E2", 0.85),
                ("Видеокарта RTX 3060", "Компьютеры и комплектующие", 32000.0, "Бот_Дмитрий", "GPU", "#50E3C2", 0.90),
                ("Велосипед Горный", "Спорт и отдых", 18000.0, "Бот_Елена", "BIKE", "#F5A623", 0.80),
                ("Кожаная куртка", "Одежда и обувь", 5500.0, "Бот_Олег", "WEAR", "#D0021B", 0.88),
                ("Ноутбук ASUS VivoBook", "Компьютеры и комплектующие", 45000.0, "Бот_Мария", "NOTE", "#9013FE", 0.92),
                ("Механическая клавиатура", "Периферия и аксессуары", 3500.0, "Бот_Артур", "KEY", "#7ED321", 0.82),
                ("Монитор 27 дюймов 144Гц", "Компьютеры и комплектующие", 24000.0, "Бот_Дмитрий", "MON", "#4A90E2", 0.87),
                ("Умные часы Watch SE", "Электроника", 19500.0, "Бот_Антон", "TIME", "#9013FE", 0.84)
            ]
            cur.executemany(
                """INSERT INTO products
                   (title, category, price, seller, tag, color, aggressiveness)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                initial_products
            )

        conn.commit()
        conn.close()

    def get_balance(self):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("SELECT balance FROM users WHERE id = 1")
        row = cur.fetchone()
        conn.close()
        return row[0] if row else 0.0

    def update_balance(self, new_balance):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("UPDATE users SET balance = ? WHERE id = 1", (round(new_balance, 2),))
        conn.commit()
        conn.close()

    def get_products(self, category_filter="Все категории", search_query=""):
        conn = self.connect()
        cur = conn.cursor()
        query = "SELECT id, title, category, price, seller, tag, color, aggressiveness FROM products WHERE 1=1"
        params = []

        if category_filter != "Все категории":
            query += " AND category = ?"
            params.append(category_filter)

        if search_query:
            query += " AND LOWER(title) LIKE ?"
            params.append(f"%{search_query.lower()}%")

        cur.execute(query, params)
        rows = cur.fetchall()
        conn.close()
        return rows

    def add_product(self, title, category, price, seller, tag, color, aggressiveness):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO products
               (title, category, price, seller, tag, color, aggressiveness)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (title, category, price, seller, tag, color, aggressiveness)
        )
        conn.commit()
        conn.close()

    def add_trade_log(self, product_title, seller, offered_price, status):
        conn = self.connect()
        cur = conn.cursor()
        now_str = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        cur.execute(
            """INSERT INTO trade_logs
               (product_title, seller, offered_price, status, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (product_title, seller, offered_price, status, now_str)
        )
        conn.commit()
        conn.close()

    def get_trade_logs(self):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, created_at, product_title, seller, offered_price, status FROM trade_logs ORDER BY id DESC"
        )
        rows = cur.fetchall()
        conn.close()
        return rows

    def add_purchase(self, product_title, category, seller, final_price):
        conn = self.connect()
        cur = conn.cursor()
        now_str = datetime.now().strftime("%d.%m.%Y %H:%M")
        cur.execute(
            """INSERT INTO purchases
               (product_title, category, seller, final_price, purchase_date)
               VALUES (?, ?, ?, ?, ?)""",
            (product_title, category, seller, final_price, now_str)
        )
        conn.commit()
        conn.close()

    def get_purchases(self):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, product_title, category, seller, final_price, purchase_date, review FROM purchases"
        )
        rows = cur.fetchall()
        conn.close()
        return rows

    def update_review(self, purchase_id, review_text):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("UPDATE purchases SET review = ? WHERE id = ?", (review_text, purchase_id))
        conn.commit()
        conn.close()

    def delete_purchase(self, purchase_id):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("DELETE FROM purchases WHERE id = ?", (purchase_id,))
        conn.commit()
        conn.close()
class IconGenerator:
    @staticmethod
    def build_pixmap(tag_text, color_hex, size=48):
        pixmap = QPixmap(size, size)
        pixmap.fill(QColor(color_hex))
        painter = QPainter(pixmap)
        painter.setPen(QColor("#FFFFFF"))
        font_size = max(10, int(size * 0.28))
        painter.setFont(QFont("Arial", font_size, QFont.Weight.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, tag_text[:4].upper())
        painter.end()
        return pixmap

    @staticmethod
    def build_icon(tag_text, color_hex, size=48):
        return QIcon(IconGenerator.build_pixmap(tag_text, color_hex, size))


class AddProductDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление нового объявления")
        self.setFixedWidth(420)
        self.init_form()

    def init_form(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Например: Игровая мышь Logitech")
        form.addRow("Название товара:", self.title_edit)

        self.category_combo = QComboBox()
        self.category_combo.addItems(CATEGORIES)
        form.addRow("Категория:", self.category_combo)

        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(100.0, 5000000.0)
        self.price_spin.setSingleStep(500.0)
        self.price_spin.setValue(5000.0)
        self.price_spin.setSuffix(" руб.")
        form.addRow("Начальная цена:", self.price_spin)

        self.seller_edit = QLineEdit()
        self.seller_edit.setText("Бот_Виктор")
        form.addRow("Имя продавца:", self.seller_edit)

        self.tag_edit = QLineEdit()
        self.tag_edit.setMaxLength(4)
        self.tag_edit.setText("ITEM")
        form.addRow("Код метки (до 4 букв):", self.tag_edit)

        self.color_combo = QComboBox()
        self.color_combo.addItems(list(CARD_COLORS.keys()))
        form.addRow("Цвет карточки:", self.color_combo)

        self.aggr_spin = QDoubleSpinBox()
        self.aggr_spin.setRange(0.50, 0.99)
        self.aggr_spin.setSingleStep(0.05)
        self.aggr_spin.setValue(0.85)
        form.addRow("Порог торга (0.50 - 0.99):", self.aggr_spin)

        layout.addLayout(form)

        btn_row = QHBoxLayout()
        btn_save = QPushButton("Добавить в каталог")
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.clicked.connect(self.validate_and_accept)

        btn_cancel = QPushButton("Отмена")
        btn_cancel.clicked.connect(self.reject)

        btn_row.addWidget(btn_save)
        btn_row.addWidget(btn_cancel)
        layout.addLayout(btn_row)

    def validate_and_accept(self):
        if not self.title_edit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите название товара.")
            return
        if not self.seller_edit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите имя продавца.")
            return
        self.accept()

    def get_data(self):
        color_name = self.color_combo.currentText()
        return {
            "title": self.title_edit.text().strip(),
            "category": self.category_combo.currentText(),
            "price": self.price_spin.value(),
            "seller": self.seller_edit.text().strip(),
            "tag": self.tag_edit.text().strip() or "ITEM",
            "color": CARD_COLORS[color_name],
            "aggressiveness": self.aggr_spin.value()
        }
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Торговая площадка с ботами (PyQt6 + SQLite)")
        self.resize(980, 660)

        self.db = DatabaseManager(DB_NAME)
        self.current_product = None
        self.products_cache = []

        self.init_menu()
        self.init_ui()
        self.apply_styles()

        self.refresh_balance()
        self.refresh_catalog()
        self.refresh_purchases()
        self.refresh_logs()

    def init_menu(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("Файл")
        add_prod_act = QAction("Разместить новое объявление...", self)
        add_prod_act.triggered.connect(self.open_add_product_dialog)
        file_menu.addAction(add_prod_act)

        export_cat_act = QAction("Экспорт каталога в CSV", self)
        export_cat_act.triggered.connect(self.export_catalog_csv)
        file_menu.addAction(export_cat_act)

        export_purch_act = QAction("Экспорт покупок в CSV", self)
        export_purch_act.triggered.connect(self.export_purchases_csv)
        file_menu.addAction(export_purch_act)

        file_menu.addSeparator()
        exit_act = QAction("Выход", self)
        exit_act.triggered.connect(self.close)
        file_menu.addAction(exit_act)

        wallet_menu = menubar.addMenu("Кошелек")
        topup_act = QAction("Пополнить баланс...", self)
        topup_act.triggered.connect(self.open_topup_dialog)
        wallet_menu.addAction(topup_act)

        help_menu = menubar.addMenu("Справка")
        about_act = QAction("О программе", self)
        about_act.triggered.connect(self.show_about)
        help_menu.addAction(about_act)

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        header = QHBoxLayout()
        header.addWidget(QLabel("<h2>Торговая площадка с ботами-продавцами</h2>"))
        header.addStretch()

        self.balance_lbl = QLabel("Баланс: 0 руб.")
        self.balance_lbl.setObjectName("balanceLabel")
        header.addWidget(self.balance_lbl)

        self.btn_topup = QPushButton("+ Пополнить")
        self.btn_topup.setObjectName("topupBtn")
        self.btn_topup.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_topup.clicked.connect(self.open_topup_dialog)
        header.addWidget(self.btn_topup)

        main_layout.addLayout(header)

        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        self.build_catalog_tab()
        self.build_chat_tab()
        self.build_purchases_tab()
        self.build_logs_tab()

    def build_catalog_tab(self):
        self.tab_catalog = QWidget()
        layout = QVBoxLayout(self.tab_catalog)

        filter_bar = QHBoxLayout()
        filter_bar.addWidget(QLabel("Категория:"))

        self.filter_category = QComboBox()
        self.filter_category.addItem("Все категории")
        self.filter_category.addItems(CATEGORIES)
        self.filter_category.currentTextChanged.connect(self.refresh_catalog)
        filter_bar.addWidget(self.filter_category)

        filter_bar.addWidget(QLabel("Поиск по названию:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите название товара...")
        self.search_input.textChanged.connect(self.refresh_catalog)
        filter_bar.addWidget(self.search_input)

        btn_new_ad = QPushButton("+ Новое объявление")
        btn_new_ad.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_new_ad.clicked.connect(self.open_add_product_dialog)
        filter_bar.addWidget(btn_new_ad)

        layout.addLayout(filter_bar)

        self.catalog_table = QTableWidget()
        self.catalog_table.setColumnCount(5)
        self.catalog_table.setHorizontalHeaderLabels(
            ["Метка", "Название товара", "Категория", "Цена (руб.)", "Продавец"]
        )
        self.catalog_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.catalog_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.catalog_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.catalog_table.verticalHeader().setDefaultSectionSize(52)
        self.catalog_table.doubleClicked.connect(self.start_trade)
        layout.addWidget(self.catalog_table)

        btn_trade = QPushButton("Перейти к торгу с выбранным продавцом")
        btn_trade.setObjectName("primaryBtn")
        btn_trade.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_trade.clicked.connect(self.start_trade)
        layout.addWidget(btn_trade)

        self.tabs.addTab(self.tab_catalog, "Каталог товаров")

    def build_chat_tab(self):
        self.tab_chat = QWidget()
        layout = QVBoxLayout(self.tab_chat)

        top_info = QHBoxLayout()
        self.chat_icon_lbl = QLabel()
        self.chat_title_lbl = QLabel("<b>Выберите товар во вкладке «Каталог товаров»</b>")
        top_info.addWidget(self.chat_icon_lbl)
        top_info.addWidget(self.chat_title_lbl)
        top_info.addStretch()
        layout.addLayout(top_info)

        self.chat_browser = QTextBrowser()
        layout.addWidget(self.chat_browser)

        input_bar = QHBoxLayout()
        self.offer_input = QLineEdit()
        self.offer_input.setPlaceholderText("Введите вашу цену в рублях и нажмите Enter...")
        input_bar.addWidget(self.offer_input)

        self.btn_offer = QPushButton("Предложить цену")
        self.btn_offer.setObjectName("primaryBtn")
        self.btn_offer.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_offer.clicked.connect(self.send_offer)
        input_bar.addWidget(self.btn_offer)

        layout.addLayout(input_bar)
        self.tabs.addTab(self.tab_chat, "Чат и торг")

    def build_purchases_tab(self):
        self.tab_purchases = QWidget()
        layout = QVBoxLayout(self.tab_purchases)

        self.purchases_table = QTableWidget()
        self.purchases_table.setColumnCount(7)
        self.purchases_table.setHorizontalHeaderLabels(
            ["ID", "Товар", "Категория", "Продавец", "Цена сделки", "Дата", "Отзыв"]
        )
        self.purchases_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.purchases_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.purchases_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.purchases_table)

        actions_bar = QHBoxLayout()
        btn_review = QPushButton("Оставить / изменить отзыв")
        btn_review.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_review.clicked.connect(self.edit_review)
        actions_bar.addWidget(btn_review)

        btn_receipt = QPushButton("Сохранить чек в TXT")
        btn_receipt.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_receipt.clicked.connect(self.save_receipt_txt)
        actions_bar.addWidget(btn_receipt)

        btn_delete = QPushButton("Удалить запись")
        btn_delete.setObjectName("dangerBtn")
        btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_delete.clicked.connect(self.delete_purchase)
        actions_bar.addWidget(btn_delete)

        layout.addLayout(actions_bar)
        self.tabs.addTab(self.tab_purchases, "Мои покупки и отзывы")

    def build_logs_tab(self):
        self.tab_logs = QWidget()
        layout = QVBoxLayout(self.tab_logs)

        self.stats_lbl = QLabel("Статистика сделок: загрузка...")
        layout.addWidget(self.stats_lbl)

        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(6)
        self.logs_table.setHorizontalHeaderLabels(
            ["ID", "Время", "Товар", "Продавец", "Предложенная цена", "Результат"]
        )
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.logs_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.logs_table)

        self.tabs.addTab(self.tab_logs, "Журнал ставок")
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F4F6F8;
            }
            QLabel#balanceLabel {
                background-color: #E8F8F0;
                color: #008844;
                border: 1px solid #B7E4C7;
                border-radius: 6px;
                padding: 6px 12px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton#topupBtn {
                background-color: #00AA66;
                color: white;
                border-radius: 6px;
                padding: 7px 14px;
                font-weight: bold;
            }
            QPushButton#topupBtn:hover {
                background-color: #008844;
            }
            QPushButton#primaryBtn {
                background-color: #00AAFF;
                color: white;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton#primaryBtn:hover {
                background-color: #0088CC;
            }
            QPushButton#dangerBtn {
                background-color: #E53935;
                color: white;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QTextBrowser, QTableWidget {
                background-color: white;
                border: 1px solid #DCDCDC;
                border-radius: 6px;
            }
        """)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if self.tabs.currentIndex() == 1:
                self.send_offer()
        super().keyPressEvent(event)

    def refresh_balance(self):
        bal = self.db.get_balance()
        formatted = f"Баланс: {bal:,.0f} руб.".replace(",", " ")
        self.balance_lbl.setText(formatted)

    def open_topup_dialog(self):
        amount, ok = QInputDialog.getDouble(
            self,
            "Пополнение кошелька",
            "Введите сумму для зачисления (руб.):",
            10000.0,
            1.0,
            10000000.0,
            0
        )
        if ok and amount > 0:
            self.db.update_balance(self.db.get_balance() + amount)
            self.refresh_balance()

    def open_add_product_dialog(self):
        dialog = AddProductDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            self.db.add_product(
                data["title"],
                data["category"],
                data["price"],
                data["seller"],
                data["tag"],
                data["color"],
                data["aggressiveness"]
            )
            self.refresh_catalog()
            QMessageBox.information(self, "Готово", "Новое объявление добавлено в каталог.")

    def refresh_catalog(self):
        cat = self.filter_category.currentText()
        search = self.search_input.text().strip()
        rows = self.db.get_products(cat, search)
        self.products_cache = rows

        self.catalog_table.setRowCount(len(rows))
        for r_idx, item in enumerate(rows):
            _, title, category, price, seller, tag, color, _ = item
            icon_cell = QTableWidgetItem()
            icon_cell.setIcon(IconGenerator.build_icon(tag, color, 44))
            self.catalog_table.setItem(r_idx, 0, icon_cell)
            self.catalog_table.setItem(r_idx, 1, QTableWidgetItem(title))
            self.catalog_table.setItem(r_idx, 2, QTableWidgetItem(category))
            self.catalog_table.setItem(r_idx, 3, QTableWidgetItem(f"{price:.0f}"))
            self.catalog_table.setItem(r_idx, 4, QTableWidgetItem(seller))
    def start_trade(self):
        row = self.catalog_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Внимание", "Сначала выберите товар в таблице.")
            return

        item = self.products_cache[row]
        self.current_product = {
            "id": item[0],
            "title": item[1],
            "category": item[2],
            "price": item[3],
            "seller": item[4],
            "tag": item[5],
            "color": item[6],
            "aggressiveness": item[7]
        }

        self.chat_icon_lbl.setPixmap(IconGenerator.build_pixmap(item[5], item[6], 52))
        self.chat_title_lbl.setText(
            f"<b>Товар:</b> {item[1]} ({item[2]}) | "
            f"<b>Цена:</b> {item[3]:.0f} руб. | <b>Продавец:</b> {item[4]}"
        )
        self.chat_browser.clear()
        self.chat_browser.append(
            f"<p style='color:#0066CC;'><b>[{item[4]}]:</b> Здравствуйте! "
            f"Готов обсудить цену на <i>{item[1]}</i>. Какую сумму предложите?</p>"
        )
        self.offer_input.setEnabled(True)
        self.btn_offer.setEnabled(True)
        self.tabs.setCurrentIndex(1)

    def send_offer(self):
        if not self.current_product:
            QMessageBox.warning(self, "Ошибка", "Сначала выберите товар в каталоге.")
            return

        raw_val = self.offer_input.text().strip()
        if not raw_val:
            return

        try:
            offer = float(raw_val)
        except ValueError:
            QMessageBox.warning(self, "Ошибка ввода", "Введите корректное числовое значение.")
            return

        if offer <= 0:
            QMessageBox.warning(self, "Ошибка ввода", "Цена должна быть больше нуля.")
            return

        self.chat_browser.append(f"<p><b>[Вы]:</b> Предлагаю {offer:.0f} руб.</p>")
        self.offer_input.clear()

        balance = self.db.get_balance()
        title = self.current_product["title"]
        category = self.current_product["category"]
        seller = self.current_product["seller"]
        base_price = self.current_product["price"]
        min_price = base_price * self.current_product["aggressiveness"]

        if offer > balance:
            self.db.add_trade_log(title, seller, offer, "Отказ (нехватка средств)")
            self.refresh_logs()
            self.chat_browser.append(
                f"<p style='color:#D0021B;'><b>[{seller}]:</b> Недостаточно средств на балансе "
                f"(доступно {balance:.0f} руб.).</p>"
            )
            return

        if offer >= min_price:
            final_price = base_price if offer >= base_price else offer
            self.db.update_balance(balance - final_price)
            self.db.add_purchase(title, category, seller, final_price)
            self.db.add_trade_log(title, seller, final_price, "Сделка совершена")

            self.refresh_balance()
            self.refresh_purchases()
            self.refresh_logs()

            self.chat_browser.append(
                f"<p style='color:#008844;'><b>[{seller}]:</b> Договорились! "
                f"Товар продан за {final_price:.0f} руб. Вы можете оставить отзыв в разделе «Мои покупки и отзывы».</p>"
            )
            self.offer_input.setEnabled(False)
            self.btn_offer.setEnabled(False)
        else:
            counter_price = round(base_price * ((1 + self.current_product["aggressiveness"]) / 2), -2)
            self.db.add_trade_log(title, seller, offer, "Отказ (низкая цена)")
            self.refresh_logs()
            self.chat_browser.append(
                f"<p style='color:#0066CC;'><b>[{seller}]:</b> Слишком дешево. "
                f"Минимальная цена, за которую готов отдать: {counter_price:.0f} руб.</p>"
            )

    def refresh_purchases(self):
        rows = self.db.get_purchases()
        self.purchases_table.setRowCount(len(rows))
        for r_idx, row in enumerate(rows):
            for c_idx, val in enumerate(row):
                text = f"{val:.0f} руб." if c_idx == 4 else str(val)
                self.purchases_table.setItem(r_idx, c_idx, QTableWidgetItem(text))

    def refresh_logs(self):
        logs = self.db.get_trade_logs()
        self.logs_table.setRowCount(len(logs))
        success_count = 0
        for r_idx, row in enumerate(logs):
            if row[5] == "Сделка совершена":
                success_count += 1
            for c_idx, val in enumerate(row):
                text = f"{val:.0f} руб." if c_idx == 4 else str(val)
                self.logs_table.setItem(r_idx, c_idx, QTableWidgetItem(text))

        self.stats_lbl.setText(
            f"Всего попыток торга: {len(logs)} | Успешных сделок: {success_count}"
        )

    def edit_review(self):
        row = self.purchases_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите покупку в таблице.")
            return

        purchase_id = int(self.purchases_table.item(row, 0).text())
        old_review = self.purchases_table.item(row, 6).text()

        text, ok = QInputDialog.getText(
            self,
            "Отзыв о продавце",
            "Введите текст отзыва:",
            text="" if old_review == "Без отзыва" else old_review
        )
        if ok and text.strip():
            self.db.update_review(purchase_id, text.strip())
            self.refresh_purchases()

    def delete_purchase(self):
        row = self.purchases_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите запись для удаления.")
            return

        purchase_id = int(self.purchases_table.item(row, 0).text())
        self.db.delete_purchase(purchase_id)
        self.refresh_purchases()

    def save_receipt_txt(self):
        row = self.purchases_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите покупку для формирования чека.")
            return

        rec_id = self.purchases_table.item(row, 0).text()
        title = self.purchases_table.item(row, 1).text()
        category = self.purchases_table.item(row, 2).text()
        seller = self.purchases_table.item(row, 3).text()
        price = self.purchases_table.item(row, 4).text()
        date_str = self.purchases_table.item(row, 5).text()
        review = self.purchases_table.item(row, 6).text()

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить чек", f"receipt_{rec_id}.txt", "Text Files (*.txt)"
        )
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("=== ТОВАРНЫЙ ЧЕК ===\n")
                f.write(f"Номер сделки: {rec_id}\n")
                f.write(f"Дата и время: {date_str}\n")
                f.write(f"Товар: {title}\n")
                f.write(f"Категория: {category}\n")
                f.write(f"Продавец: {seller}\n")
                f.write(f"Итоговая сумма: {price}\n")
                f.write(f"Отзыв покупателя: {review}\n")
                f.write("====================\n")
            QMessageBox.information(self, "Успех", "Чек успешно сохранен в текстовый файл.")

    def export_catalog_csv(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Экспорт каталога", "catalog_export.csv", "CSV Files (*.csv)"
        )
        if file_path:
            rows = self.db.get_products()
            with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, delimiter=";")
                writer.writerow(["ID", "Название", "Категория", "Цена", "Продавец"])
                for r in rows:
                    writer.writerow([r[0], r[1], r[2], r[3], r[4]])
            QMessageBox.information(self, "Экспорт завершен", "Каталог выгружен в CSV.")

    def export_purchases_csv(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Экспорт покупок", "purchases_export.csv", "CSV Files (*.csv)"
        )
        if file_path:
            rows = self.db.get_purchases()
            with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, delimiter=";")
                writer.writerow(["ID", "Товар", "Категория", "Продавец", "Цена", "Дата", "Отзыв"])
                for r in rows:
                    writer.writerow(r)
            QMessageBox.information(self, "Экспорт завершен", "История покупок выгружена в CSV.")

    def show_about(self):
        QMessageBox.information(
            self,
            "О программе",
            "Учебный проект: Торговая площадка с ботами-продавцами.\n"
            "Стек: Python 3, PyQt6, SQLite3.\n"
            "Поддерживает работу с несколькими формами, БД, CSV и TXT отчетами."
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
