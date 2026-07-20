import os
from app import app, db, User, Profile, Skill, Project

def seed():
    with app.app_context():
        # 1. Pastikan tabel sudah ada
        db.create_all()

        # 2. Setup Admin (Jika belum ada)
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)

        # 3. Hapus profil lama dan buat yang baru
        Profile.query.delete()
        new_profile = Profile(
            name="Moch Haliq Gibran",
            headline="Cybersecurity Enthusiast & Web Developer",
            about="[ SYS_INFO: IDENTIFICATION_DATA ]\n\n- TTL: Bandung, 17 September 2005 (20 Tahun)\n- Kontak: 089602561100\n- Status: Active\n\nSeorang pengembang perangkat lunak (Software Developer) yang berbasis di Bandung, dengan fokus pada pengembangan web backend dan keamanan siber (cybersecurity). Memiliki ketertarikan mendalam terhadap teknologi modern, perancangan database, dan pemecahan algoritma kompleks. Saat ini sedang memperdalam ekosistem Python dan framework Flask untuk menciptakan arsitektur sistem yang handal dan aman.",
            email="haliqgibran5@gmail.com",
            github_link="https://github.com/haliqgibran",
            linkedin_link="https://linkedin.com/",
            profile_picture="default.jpg"
        )
        db.session.add(new_profile)

        # 4. Hapus skill lama dan tambahkan yang baru
        Skill.query.delete()
        skills = ['Python', 'Flask', 'SQLAlchemy', 'Cybersecurity', 'Tailwind CSS', 'Linux SysAdmin', 'Git/GitHub']
        for s in skills:
            db.session.add(Skill(name=s))

        # 5. Tambahkan Proyek Portofolio
        Project.query.delete()
        p1 = Project(
            title="Sistem Enkripsi Data Terpusat",
            description="Aplikasi web backend yang mengimplementasikan sistem enkripsi dan dekripsi file menggunakan standar enkripsi AES-256. Dibangun untuk memastikan transmisi data yang aman antar node.",
            technologies="Python, Flask, Cryptography",
            github_link="https://github.com/haliqgibran",
            image_file="default.jpg"
        )
        p2 = Project(
            title="Cyber Sentinel Dashboard",
            description="Antarmuka pemantauan jaringan (Network Monitoring) statis yang memvisualisasikan lalu lintas data dummy. Dirancang menggunakan Tailwind CSS untuk memberikan nuansa dark/cyber yang kental.",
            technologies="HTML5, Tailwind CSS, JavaScript",
            github_link="https://github.com/haliqgibran",
            image_file="default.jpg"
        )
        p3 = Project(
            title="Siber Portofolio Dinamis",
            description="Sistem manajemen portofolio (CMS) berbasis Flask dengan otentikasi login admin, database SQLite, dan desain UI cyberpunk yang futuristik. Proyek Capstone untuk demonstrasi penguasaan fullstack web.",
            technologies="Python, Flask, SQLite, Tailwind",
            github_link="https://github.com/haliqgibran/portofolio-flask",
            live_link="http://127.0.0.1:5000",
            image_file="default.jpg"
        )
        db.session.add_all([p1, p2, p3])

        # Commit semua perubahan
        db.session.commit()
        print("Database berhasil di-seed (diisi) dengan data Moch Haliq Gibran.")

if __name__ == '__main__':
    seed()
