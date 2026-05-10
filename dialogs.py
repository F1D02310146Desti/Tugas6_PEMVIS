from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QDialogButtonBox, QLabel, QLineEdit, QTextEdit,
    QComboBox, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

## Nama : Muh. Rizky Destiawansyah
## NIM : F1D02310146
## Kelas : D

class PostDialog(QDialog):
    """
    Dialog untuk Tambah dan Edit post.
    Jika parameter post diisi → form terisi data lama (mode Edit).
    Jika post=None → form kosong (mode Tambah).
    """

    def __init__(self, parent=None, post=None):
        super().__init__(parent)

        self.setWindowTitle("Edit Post" if post else "Tambah Post Baru")
        self.setMinimumWidth(480)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header
        mode_label = QLabel("✏️  Edit Post" if post else "➕  Tambah Post Baru")
        mode_label.setFont(QFont("Arial", 13, QFont.Bold))
        layout.addWidget(mode_label)

        # Garis pemisah
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #ddd;")
        layout.addWidget(line)

        # Form fields
        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignRight)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Masukkan judul post...")
        self.title_input.setMinimumHeight(32)

        self.body_input = QTextEdit()
        self.body_input.setPlaceholderText("Tulis isi konten post di sini...")
        self.body_input.setMinimumHeight(120)

        self.author_input = QLineEdit()
        self.author_input.setPlaceholderText("Nama penulis...")
        self.author_input.setMinimumHeight(32)

        self.slug_input = QLineEdit()
        self.slug_input.setPlaceholderText("contoh: judul-post-saya (harus unik)")
        self.slug_input.setMinimumHeight(32)

        self.status_input = QComboBox()
        self.status_input.addItems(["published", "draft"])
        self.status_input.setMinimumHeight(32)

        form.addRow("Title *", self.title_input)
        form.addRow("Body *", self.body_input)
        form.addRow("Author *", self.author_input)
        form.addRow("Slug *", self.slug_input)
        form.addRow("Status", self.status_input)
        layout.addLayout(form)

        # Catatan validasi
        note = QLabel("* Field wajib diisi  |  Slug harus unik di seluruh sistem")
        note.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(note)

        # Tombol OK dan Cancel
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("Simpan")
        buttons.button(QDialogButtonBox.Cancel).setText("Batal")
        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # Jika mode Edit, isi form dengan data lama
        if post:
            self.title_input.setText(post.get('title', ''))
            self.body_input.setPlainText(post.get('body', ''))
            self.author_input.setText(post.get('author', ''))
            self.slug_input.setText(post.get('slug', ''))
            status_val = post.get('status', 'published').lower()
            idx = self.status_input.findText(status_val)
            if idx >= 0:
                self.status_input.setCurrentIndex(idx)

    def validate_and_accept(self):
        """Validasi field wajib sebelum menutup dialog."""
        errors = []
        if not self.title_input.text().strip():
            errors.append("Title tidak boleh kosong")
        if not self.body_input.toPlainText().strip():
            errors.append("Body tidak boleh kosong")
        if not self.author_input.text().strip():
            errors.append("Author tidak boleh kosong")
        if not self.slug_input.text().strip():
            errors.append("Slug tidak boleh kosong")

        if errors:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(
                self, "Validasi Gagal",
                "Harap lengkapi field berikut:\n• " + "\n• ".join(errors)
            )
            return

        self.accept()

    def get_data(self):
        """Ambil data dari form sebagai dict siap kirim ke API."""
        return {
            'title':  self.title_input.text().strip(),
            'body':   self.body_input.toPlainText().strip(),
            'author': self.author_input.text().strip(),
            'slug':   self.slug_input.text().strip(),
            'status': self.status_input.currentText(),
        }
