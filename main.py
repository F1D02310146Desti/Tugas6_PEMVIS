import sys
from PySide6.QtCore import QThread, Qt
from PySide6.QtGui import QFont, QColor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTableWidget, QTableWidgetItem,
    QTextEdit, QSplitter, QHeaderView, QMessageBox, QDialog,
    QFrame, QStatusBar
)

# Nama : Muh. Rizky Destiawansyah
# NIM : F1D02310146
# Kelas : D

from dialogs import PostDialog      # ← dari dialogs.py
from api_worker import ApiWorker    # ← dari api_worker.py


# Helper  untuk buat QTableWidgetItem rata tengah
def centered_item(text):
    item = QTableWidgetItem(text)
    item.setTextAlignment(Qt.AlignCenter)
    return item


class PostManagerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📰 Post Manager — Pemrograman Visual")
        self.setGeometry(100, 80, 1050, 660)

        self.posts_data = []   # cache data posts dari server
        self._thread = None
        self._worker = None

        self._setup_style()
        self._setup_ui()
        self._setup_statusbar()

        # Fetch data saat aplikasi pertama dibuka
        self.fetch_posts()

    # SETUP STYLE
   
    def _setup_style(self):
        self.setStyleSheet("""
            QMainWindow { background: #f4f6f9; }

            QWidget { font-family: 'Segoe UI', Arial, sans-serif; font-size: 13px; }

            QPushButton {
                padding: 7px 16px;
                border-radius: 6px;
                border: none;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton#btn_refresh {
                background: #3498db; color: white;
            }
            QPushButton#btn_refresh:hover { background: #2980b9; }
            QPushButton#btn_tambah {
                background: #27ae60; color: white;
            }
            QPushButton#btn_tambah:hover { background: #219150; }
            QPushButton#btn_edit {
                background: #f39c12; color: white;
            }
            QPushButton#btn_edit:hover { background: #d68910; }
            QPushButton#btn_hapus {
                background: #e74c3c; color: white;
            }
            QPushButton#btn_hapus:hover { background: #c0392b; }
            QPushButton:disabled {
                background: #bdc3c7; color: #7f8c8d;
            }

            QTableWidget {
                background: white;
                border: 1px solid #dce3ea;
                border-radius: 8px;
                gridline-color: #ecf0f1;
                selection-background-color: #d6eaf8;
                selection-color: #1a252f;
                alternate-background-color: #f8fafc;
            }
            QTableWidget::item { padding: 6px 8px; }
            QHeaderView::section {
                background: #2c3e50;
                color: white;
                font-weight: bold;
                padding: 8px;
                border: none;
                border-right: 1px solid #3d5166;
            }

            QTextEdit {
                background: white;
                border: 1px solid #dce3ea;
                border-radius: 8px;
                padding: 10px;
                line-height: 1.5;
            }

            QLabel#lbl_status {
                padding: 6px 12px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }

            QFrame#panel_header {
                background: #2c3e50;
                border-radius: 8px 8px 0 0;
            }

            QSplitter::handle { background: #dce3ea; width: 2px; }
        """)

    
    # SETUP UI
    
    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 14, 16, 10)
        root.setSpacing(10)

        # Header bar
        header = QHBoxLayout()
        title_lbl = QLabel("📰 Post Manager")
        title_lbl.setFont(QFont("Segoe UI", 15, QFont.Bold))
        title_lbl.setStyleSheet("color: #2c3e50;")
        header.addWidget(title_lbl)
        header.addStretch()

        self.lbl_status = QLabel("Siap")
        self.lbl_status.setObjectName("lbl_status")
        self.lbl_status.setStyleSheet(
            "background:#ecf0f1; color:#7f8c8d; padding:6px 12px; border-radius:5px; font-weight:bold; font-size:12px;"
        )
        header.addWidget(self.lbl_status)
        root.addLayout(header)

        # Toolbar tombol 
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.btn_refresh = QPushButton("🔄  Refresh")
        self.btn_refresh.setObjectName("btn_refresh")
        self.btn_tambah  = QPushButton("➕  Tambah Post")
        self.btn_tambah.setObjectName("btn_tambah")
        self.btn_edit    = QPushButton("✏️  Edit")
        self.btn_edit.setObjectName("btn_edit")
        self.btn_hapus   = QPushButton("🗑️  Hapus")
        self.btn_hapus.setObjectName("btn_hapus")

        # Edit & Hapus awalnya disabled — aktif saat baris dipilih
        self.btn_edit.setEnabled(False)
        self.btn_hapus.setEnabled(False)

        for btn in [self.btn_refresh, self.btn_tambah, self.btn_edit, self.btn_hapus]:
            btn.setMinimumHeight(36)
            toolbar.addWidget(btn)
        toolbar.addStretch()
        root.addLayout(toolbar)

        # Splitter: tabel kiri | detail kanan 
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(6)

        # Panel kiri: tabel posts
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(4)

        lbl_tabel = QLabel("Daftar Posts")
        lbl_tabel.setFont(QFont("Segoe UI", 11, QFont.Bold))
        lbl_tabel.setStyleSheet("color:#555; margin-bottom:2px;")
        left_layout.addWidget(lbl_tabel)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Title", "Author", "Status"])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)

        # Lebar kolom
        self.table.setColumnWidth(0, 44)   # ID
        self.table.setColumnWidth(2, 130)  # Author
        self.table.setColumnWidth(3, 88)   # Status
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)  # Title

        left_layout.addWidget(self.table)
        splitter.addWidget(left_panel)

        # Panel kanan: detail post
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(4)

        lbl_detail = QLabel("Detail Post")
        lbl_detail.setFont(QFont("Segoe UI", 11, QFont.Bold))
        lbl_detail.setStyleSheet("color:#555; margin-bottom:2px;")
        right_layout.addWidget(lbl_detail)

        self.detail = QTextEdit()
        self.detail.setReadOnly(True)
        self.detail.setPlaceholderText("← Klik baris di tabel untuk melihat detail post dan komentar.")
        right_layout.addWidget(self.detail)
        splitter.addWidget(right_panel)

        splitter.setSizes([560, 440])
        root.addWidget(splitter)

        # Hubungkan signals ke slots 
        self.btn_refresh.clicked.connect(self.fetch_posts)
        self.btn_tambah.clicked.connect(self.add_post)
        self.btn_edit.clicked.connect(self.edit_post)
        self.btn_hapus.clicked.connect(self.delete_post)
        self.table.currentCellChanged.connect(self._on_row_changed)

    def _setup_statusbar(self):
        sb = QStatusBar()
        sb.setStyleSheet("font-size:11px; color:#7f8c8d;")
        self.setStatusBar(sb)
        sb.showMessage("Post Manager siap digunakan  |  API: api.pahrul.my.id")


    # HELPER: JALANKAN WORKER DI THREAD BARU
    def _run_worker(self, action, on_success, **kwargs):
        """
        Buat QThread + ApiWorker, hubungkan signals, lalu start.
        Semua API call menggunakan helper ini agar tidak ada duplikasi kode.
        """
        self._thread = QThread()
        self._worker = ApiWorker(action, **kwargs)
        self._worker.moveToThread(self._thread)

        self._thread.started.connect(self._worker.run)
        self._worker.success.connect(on_success)
        self._worker.error.connect(self._on_error)
        self._worker.finished.connect(self._thread.quit)
        self._worker.finished.connect(lambda: self._set_loading(False))

        self._set_loading(True)
        self._thread.start()

    def _set_loading(self, is_loading):
        """Nonaktifkan semua tombol saat request berjalan."""
        for btn in [self.btn_refresh, self.btn_tambah, self.btn_edit, self.btn_hapus]:
            btn.setEnabled(not is_loading)

        # Setelah loading selesai, kembalikan state Edit & Hapus
        # sesuai apakah ada baris yang terpilih
        if not is_loading:
            has_selection = self.table.currentRow() >= 0
            self.btn_edit.setEnabled(has_selection)
            self.btn_hapus.setEnabled(has_selection)

        if is_loading:
            self._set_status("⏳ Loading...", "#3498db")

    def _set_status(self, text, color="#7f8c8d", bg="#ecf0f1"):
        self.lbl_status.setText(text)
        self.lbl_status.setStyleSheet(
            f"background:{bg}; color:{color}; padding:6px 12px; "
            f"border-radius:5px; font-weight:bold; font-size:12px;"
        )

    
    # FETCH ALL POSTS
    
    def fetch_posts(self):
        self.detail.clear()
        self._run_worker("get_posts", self._on_posts_loaded)

    def _on_posts_loaded(self, posts):
        self.posts_data = posts
        self.table.setRowCount(0)

        for p in posts:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, centered_item(str(p['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(p['title']))
            self.table.setItem(row, 2, QTableWidgetItem(p.get('author', '-')))

            # Status badge dengan warna
            status_item = centered_item(p.get('status', '-').capitalize())
            if p.get('status', '').lower() == 'published':
                status_item.setForeground(QColor("#27ae60"))
            else:
                status_item.setForeground(QColor("#e67e22"))
            self.table.setItem(row, 3, status_item)

        count = len(posts)
        if count == 0:
            self._set_status("ℹ️ Tidak ada post", "#f39c12", "#fef9e7")
        else:
            self._set_status(f"✅ {count} post dimuat", "#27ae60", "#eafaf1")

        self.statusBar().showMessage(f"Berhasil memuat {count} posts dari server.")

    
    # PILIH BARIS → FETCH DETAIL POST
    
    def _on_row_changed(self, row, col, prev_row, prev_col):
        has_selection = (row >= 0 and row < len(self.posts_data))
        self.btn_edit.setEnabled(has_selection)
        self.btn_hapus.setEnabled(has_selection)

        if not has_selection:
            return

        post = self.posts_data[row]
        # Fetch detail (termasuk comments) via GET /api/posts/{id}
        self._run_worker("get_post", self._on_detail_loaded, post_id=post['id'])

    def _on_detail_loaded(self, post):
        lines = []
        lines.append(f"ID       : {post['id']}")
        lines.append(f"Title    : {post['title']}")
        lines.append(f"Author   : {post.get('author', '-')}")
        lines.append(f"Slug     : {post.get('slug', '-')}")
        lines.append(f"Status   : {post.get('status', '-').capitalize()}")
        lines.append(f"Dibuat   : {post.get('created_at', '-')[:10]}")
        lines.append(f"Diupdate : {post.get('updated_at', '-')[:10]}")
        lines.append("")
        lines.append("─" * 45)
        lines.append("BODY:")
        lines.append(post.get('body', ''))

        # Tampilkan comments jika ada
        comments = post.get('comments', [])
        lines.append("")
        lines.append("─" * 45)
        if comments:
            lines.append(f"KOMENTAR ({len(comments)}):")
            for c in comments:
                lines.append(f"\n  [{c.get('id', '?')}] {c.get('author', 'Anonim')}")
                lines.append(f"  {c.get('body', '')}")
        else:
            lines.append("KOMENTAR: Tidak ada komentar.")

        self.detail.setPlainText("\n".join(lines))

    
    # TAMBAH POST
    
    def add_post(self):
        dialog = PostDialog(self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self._run_worker(
                "create_post", self._on_post_created,
                title=data['title'], body=data['body'],
                author=data['author'], slug=data['slug'],
                status=data['status']
            )

    def _on_post_created(self, result):
        new_id = result.get('data', {}).get('id', '?')
        QMessageBox.information(
            self, "✅ Sukses",
            f"Post berhasil ditambahkan!\nID yang dikembalikan server: {new_id}"
        )
        self.fetch_posts()

    
    # EDIT POST
    
    def edit_post(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.posts_data):
            QMessageBox.warning(self, "Peringatan", "Pilih post terlebih dahulu!")
            return

        post = self.posts_data[row]
        dialog = PostDialog(self, post)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self._run_worker(
                "update_post", self._on_post_updated,
                post_id=post['id'],
                title=data['title'], body=data['body'],
                author=data['author'], slug=data['slug'],
                status=data['status']
            )

    def _on_post_updated(self, result):
        QMessageBox.information(self, "✅ Sukses", "Post berhasil diupdate!")
        self.fetch_posts()

    
    # HAPUS POST
    
    def delete_post(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.posts_data):
            QMessageBox.warning(self, "Peringatan", "Pilih post terlebih dahulu!")
            return

        post = self.posts_data[row]
        reply = QMessageBox.question(
            self,
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus post berikut?\n\n"
            f"  ID    : {post['id']}\n"
            f"  Title : {post['title']}\n\n"
            "⚠️  Semua komentar pada post ini juga akan ikut terhapus (cascade delete).",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No  # default ke No agar tidak tidak sengaja hapus
        )
        if reply == QMessageBox.Yes:
            self._run_worker(
                "delete_post", self._on_post_deleted,
                post_id=post['id']
            )

    def _on_post_deleted(self, result):
        self.detail.clear()
        QMessageBox.information(self, "✅ Sukses", "Post berhasil dihapus!")
        self.fetch_posts()

    # ───────────────────────────────────────────
    # ERROR HANDLER
    # ───────────────────────────────────────────
    def _on_error(self, message):
        self._set_status("❌ Error", "#e74c3c", "#fdedec")
        self.statusBar().showMessage(f"Error: {message}")

        # Tampilkan dialog error dengan pesan lengkap
        # (termasuk detail validasi 422 dari server)
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Critical)
        msg_box.setWindowTitle("❌ Terjadi Kesalahan")
        msg_box.setText("Request ke server gagal.")
        msg_box.setDetailedText(message)
        msg_box.exec()



# ENTRY POINT

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = PostManagerApp()
    window.show()
    sys.exit(app.exec())
