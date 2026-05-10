import requests

## Nama : Muh. Rizky Destiawansyah
## NIM : F1D02310146
## Kelas : D

class ApiService:
    """
    Service class untuk semua interaksi HTTP dengan Posts API.
    Setiap method melempar exception jika request gagal —
    exception ini akan ditangkap oleh ApiWorker di layer atas.
    """

    BASE_URL = "https://api.pahrul.my.id/api"
    TIMEOUT = 10  

    # ===== POSTS =====

    def get_posts(self):
        """GET /api/posts - Ambil semua posts"""
        response = requests.get(
            f"{self.BASE_URL}/posts",
            timeout=self.TIMEOUT
        )
        response.raise_for_status()
        return response.json()['data']

    def get_post(self, post_id):
        """GET /api/posts/{id} - Ambil 1 post beserta comments"""
        response = requests.get(
            f"{self.BASE_URL}/posts/{post_id}",
            timeout=self.TIMEOUT
        )
        response.raise_for_status()
        return response.json()['data']

    def create_post(self, title, body, author, slug, status):
        """POST /api/posts - Tambah post baru
        
        Mengirim data JSON ke server. Server akan menyimpan data
        dan mengembalikan post baru beserta ID yang di-generate.
        Melempar ValueError dengan detail jika server mengembalikan 422.
        """
        payload = {
            'title': title,
            'body': body,
            'author': author,
            'slug': slug,
            'status': status,
        }
        response = requests.post(
            f"{self.BASE_URL}/posts",
            json=payload,
            timeout=self.TIMEOUT
        )
        # Tangani 422 Unprocessable Entity (validasi server, misal slug duplikat)
        if response.status_code == 422:
            errors = response.json().get('errors', {})
            messages = []
            for field, msgs in errors.items():
                messages.append(f"• {field}: {', '.join(msgs)}")
            raise ValueError("Validasi gagal:\n" + "\n".join(messages))

        response.raise_for_status()
        return response.json()

    def update_post(self, post_id, title, body, author, slug, status):
        """PUT /api/posts/{id} - Update seluruh data post"""
        payload = {
            'title': title,
            'body': body,
            'author': author,
            'slug': slug,
            'status': status,
        }
        response = requests.put(
            f"{self.BASE_URL}/posts/{post_id}",
            json=payload,
            timeout=self.TIMEOUT
        )
        # Tangani 422 Unprocessable Entity
        if response.status_code == 422:
            errors = response.json().get('errors', {})
            messages = []
            for field, msgs in errors.items():
                messages.append(f"• {field}: {', '.join(msgs)}")
            raise ValueError("Validasi gagal:\n" + "\n".join(messages))

        response.raise_for_status()
        return response.json()

    def delete_post(self, post_id):
        """DELETE /api/posts/{id} - Hapus post (cascade delete — comments ikut terhapus)"""
        response = requests.delete(
            f"{self.BASE_URL}/posts/{post_id}",
            timeout=self.TIMEOUT
        )
        response.raise_for_status()
        return True


# ============================================
# Bisa diuji langsung dari terminal:
#   python api_service.py
# ============================================
if __name__ == "__main__":
    svc = ApiService()
    posts = svc.get_posts()
    print(f"Total posts: {len(posts)}")
    print(f"Post pertama: [{posts[0]['id']}] {posts[0]['title']} — {posts[0]['author']}")
