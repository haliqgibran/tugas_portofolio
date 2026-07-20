import os

class Config:
    # Mengatur kunci rahasia untuk sesi dan proteksi CSRF
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'kunci-rahasia-sangat-aman-untuk-dev'
    
    # Konfigurasi URI database SQLite
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'portfolio.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi folder untuk upload gambar proyek
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # Batas maksimal ukuran file (5 MB)
