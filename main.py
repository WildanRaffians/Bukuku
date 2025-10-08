import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QTextEdit, QPushButton, QInputDialog, QMessageBox,
    QLabel, QSplitter
)
from PyQt6.QtCore import Qt

# Tentukan folder utama untuk menyimpan semua catatan
NOTES_DIR = "MyNotes"

class NoteApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt Notebook")
        self.setGeometry(100, 100, 1000, 700)
        
        # Buat folder utama jika belum ada
        if not os.path.exists(NOTES_DIR):
            os.makedirs(NOTES_DIR)

        # Path file catatan yang sedang aktif
        self.current_note_path = None

        self.initUI()
        self.load_books()

    def initUI(self):
        # --- Layout Utama ---
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Splitter untuk panel yang bisa diubah ukurannya
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        # --- Panel Kiri (Daftar Buku) ---
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.addWidget(QLabel("📚 Buku"))
        
        self.book_list = QListWidget()
        self.book_list.itemClicked.connect(self.load_notes_for_book)
        left_layout.addWidget(self.book_list)

        add_book_button = QPushButton("Buat Buku Baru")
        add_book_button.clicked.connect(self.add_book)
        left_layout.addWidget(add_book_button)
        
        splitter.addWidget(left_panel)

        # --- Panel Tengah (Daftar Catatan) ---
        middle_panel = QWidget()
        middle_layout = QVBoxLayout(middle_panel)
        middle_layout.addWidget(QLabel("📝 Catatan"))

        self.note_list = QListWidget()
        self.note_list.itemClicked.connect(self.load_note_content)
        middle_layout.addWidget(self.note_list)

        add_note_button = QPushButton("Buat Catatan Baru")
        add_note_button.clicked.connect(self.add_note)
        middle_layout.addWidget(add_note_button)

        splitter.addWidget(middle_panel)

        # --- Panel Kanan (Editor Teks) ---
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.addWidget(QLabel("✒️ Editor"))

        self.text_editor = QTextEdit()
        right_layout.addWidget(self.text_editor)

        save_note_button = QPushButton("Simpan Catatan")
        save_note_button.clicked.connect(self.save_note)
        right_layout.addWidget(save_note_button)
        
        splitter.addWidget(right_panel)
        
        # Atur ukuran awal panel
        splitter.setSizes([200, 200, 600])

    def load_books(self):
        """Memuat daftar folder (buku) dari direktori utama."""
        self.book_list.clear()
        try:
            for item in os.listdir(NOTES_DIR):
                if os.path.isdir(os.path.join(NOTES_DIR, item)):
                    self.book_list.addItem(item)
        except FileNotFoundError:
            print(f"Error: Direktori '{NOTES_DIR}' tidak ditemukan.")

    def add_book(self):
        """Meminta nama buku baru dan membuat folder baru."""
        book_name, ok = QInputDialog.getText(self, "Buat Buku Baru", "Masukkan nama buku:")
        if ok and book_name:
            book_path = os.path.join(NOTES_DIR, book_name)
            if not os.path.exists(book_path):
                os.makedirs(book_path)
                self.load_books()
            else:
                QMessageBox.warning(self, "Peringatan", "Buku dengan nama tersebut sudah ada.")

    def load_notes_for_book(self, item):
        """Memuat daftar file (catatan) dari buku yang dipilih."""
        book_name = item.text()
        self.note_list.clear()
        self.text_editor.clear()
        self.current_note_path = None

        book_path = os.path.join(NOTES_DIR, book_name)
        try:
            for file_name in os.listdir(book_path):
                if file_name.endswith(".txt"):
                    # Tampilkan nama file tanpa ekstensi .txt
                    self.note_list.addItem(file_name[:-4])
        except FileNotFoundError:
            print(f"Error: Direktori '{book_path}' tidak ditemukan.")

    def add_note(self):
        """Membuat file catatan baru di buku yang sedang aktif."""
        current_book_item = self.book_list.currentItem()
        if not current_book_item:
            QMessageBox.warning(self, "Peringatan", "Pilih sebuah buku terlebih dahulu.")
            return

        note_name, ok = QInputDialog.getText(self, "Buat Catatan Baru", "Masukkan judul catatan:")
        if ok and note_name:
            book_name = current_book_item.text()
            note_path = os.path.join(NOTES_DIR, book_name, f"{note_name}.txt")
            if not os.path.exists(note_path):
                # Buat file kosong
                with open(note_path, "w") as f:
                    pass
                # Muat ulang daftar catatan
                self.load_notes_for_book(current_book_item)
            else:
                QMessageBox.warning(self, "Peringatan", "Catatan dengan judul tersebut sudah ada.")

    def load_note_content(self, item):
        """Membaca isi file catatan dan menampilkannya di editor."""
        current_book_item = self.book_list.currentItem()
        if not current_book_item:
            return

        note_name = item.text()
        book_name = current_book_item.text()
        self.current_note_path = os.path.join(NOTES_DIR, book_name, f"{note_name}.txt")

        try:
            with open(self.current_note_path, "r", encoding='utf-8') as f:
                self.text_editor.setPlainText(f.read())
        except FileNotFoundError:
            QMessageBox.critical(self, "Error", "File catatan tidak ditemukan.")
            self.current_note_path = None
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal membaca file: {e}")
            self.current_note_path = None


    def save_note(self):
        """Menyimpan konten dari editor ke file yang sedang aktif."""
        if not self.current_note_path:
            QMessageBox.warning(self, "Peringatan", "Tidak ada catatan yang dipilih untuk disimpan.")
            return

        try:
            content = self.text_editor.toPlainText()
            with open(self.current_note_path, "w", encoding='utf-8') as f:
                f.write(content)
            # Anda bisa menambahkan notifikasi "berhasil disimpan" di sini jika mau
            # Misalnya di status bar
            self.statusBar().showMessage("Catatan berhasil disimpan!", 2000)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menyimpan file: {e}")

# --- Jalankan Aplikasi ---
app = QApplication(sys.argv)
window = NoteApp()
window.show()
sys.exit(app.exec())