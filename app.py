import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from models import db, User, Project, Message, Profile, Skill
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config.from_object(Config)

# Inisialisasi Database dan Login Manager
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Konfigurasi Upload Gambar
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==========================================
# RUTE PUBLIK (FRONTEND)
# ==========================================

@app.route('/')
def index():
    profile = Profile.query.first()
    return render_template('index.html', profile=profile)

@app.route('/about')
def about():
    profile = Profile.query.first()
    skills = Skill.query.all()
    return render_template('about.html', profile=profile, skills=skills)

@app.route('/portfolio')
def portfolio():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template('portfolio.html', projects=projects)

@app.route('/project/<int:id>')
def project_detail(id):
    project = Project.query.get_or_404(id)
    return render_template('project_detail.html', project=project)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    profile = Profile.query.first()
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        msg_text = request.form.get('message')
        
        new_message = Message(name=name, email=email, message=msg_text)
        db.session.add(new_message)
        db.session.commit()
        flash('Pesan Anda berhasil dikirim! Terima kasih.', 'success')
        return redirect(url_for('contact'))
        
    return render_template('contact.html', profile=profile)

# ==========================================
# RUTE AUTENTIKASI & DASHBOARD ADMIN
# ==========================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard_index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard_index'))
        else:
            flash('Username atau password salah', 'error')
            
    return render_template('dashboard/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard_index():
    total_projects = Project.query.count()
    unread_messages = Message.query.filter_by(is_read=False).count()
    return render_template('dashboard/index.html', total_projects=total_projects, unread_messages=unread_messages)

@app.route('/dashboard/projects')
@login_required
def dashboard_projects():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template('dashboard/projects.html', projects=projects)

@app.route('/dashboard/projects/add', methods=['GET', 'POST'])
@login_required
def add_project():
    if request.method == 'POST':
        title = request.form.get('title')
        desc = request.form.get('description')
        tech = request.form.get('technologies')
        github_link = request.form.get('github_link')
        live_link = request.form.get('live_link')
        
        file = request.files.get('image')
        img_name = 'default.jpg'
        
        if file and allowed_file(file.filename):
            img_name = secure_filename(file.filename)
            # Ensure upload folder exists
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], img_name))
            
        project = Project(title=title, description=desc, technologies=tech, 
                          github_link=github_link, live_link=live_link, image_file=img_name)
        db.session.add(project)
        db.session.commit()
        flash('Proyek berhasil ditambahkan!', 'success')
        return redirect(url_for('dashboard_projects'))
        
    return render_template('dashboard/add_project.html')

@app.route('/dashboard/projects/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_project(id):
    project = Project.query.get_or_404(id)
    if request.method == 'POST':
        project.title = request.form.get('title')
        project.description = request.form.get('description')
        project.technologies = request.form.get('technologies')
        project.github_link = request.form.get('github_link')
        project.live_link = request.form.get('live_link')
        
        file = request.files.get('image')
        if file and allowed_file(file.filename):
            img_name = secure_filename(file.filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], img_name))
            project.image_file = img_name
            
        db.session.commit()
        flash('Proyek berhasil diperbarui!', 'success')
        return redirect(url_for('dashboard_projects'))
        
    return render_template('dashboard/edit_project.html', project=project)

@app.route('/dashboard/projects/delete/<int:id>', methods=['POST'])
@login_required
def delete_project(id):
    project = Project.query.get_or_404(id)
    db.session.delete(project)
    db.session.commit()
    flash('Proyek berhasil dihapus!', 'success')
    return redirect(url_for('dashboard_projects'))

@app.route('/dashboard/profile', methods=['GET', 'POST'])
@login_required
def dashboard_profile():
    profile = Profile.query.first()
    skills = Skill.query.all()
    
    if request.method == 'POST':
        profile.name = request.form.get('name')
        profile.headline = request.form.get('headline')
        profile.about = request.form.get('about')
        profile.email = request.form.get('email')
        profile.github_link = request.form.get('github_link')
        profile.linkedin_link = request.form.get('linkedin_link')
        db.session.commit()
        flash('Profil berhasil diperbarui!', 'success')
        return redirect(url_for('dashboard_profile'))
        
    return render_template('dashboard/profile.html', profile=profile, skills=skills)

@app.route('/dashboard/upload-photo', methods=['POST'])
@login_required
def upload_photo():
    """Upload/ganti foto profil admin."""
    profile = Profile.query.first()
    file = request.files.get('photo')
    if not file or not allowed_file(file.filename):
        flash('File tidak valid. Gunakan format PNG, JPG, atau WEBP.', 'error')
        return redirect(url_for('dashboard_profile'))

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    filename = 'profile_photo.' + file.filename.rsplit('.', 1)[1].lower()
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    profile.profile_picture = filename
    db.session.commit()
    flash('Foto profil berhasil diperbarui!', 'success')
    return redirect(url_for('dashboard_settings'))

@app.route('/dashboard/settings', methods=['GET'])
@login_required
def dashboard_settings():
    """Halaman pengaturan akun admin."""
    return render_template('dashboard/settings.html', user=current_user)

@app.route('/dashboard/settings/change-password', methods=['POST'])
@login_required
def change_password():
    """Ganti password admin dengan verifikasi password lama."""
    old_pw = request.form.get('old_password')
    new_pw = request.form.get('new_password')
    confirm_pw = request.form.get('confirm_password')

    if not current_user.check_password(old_pw):
        flash('Password lama tidak sesuai!', 'error')
        return redirect(url_for('dashboard_settings'))
    if new_pw != confirm_pw:
        flash('Konfirmasi password baru tidak cocok!', 'error')
        return redirect(url_for('dashboard_settings'))
    if len(new_pw) < 6:
        flash('Password baru harus minimal 6 karakter!', 'error')
        return redirect(url_for('dashboard_settings'))

    current_user.set_password(new_pw)
    db.session.commit()
    flash('Password berhasil diperbarui! Silakan login ulang.', 'success')
    return redirect(url_for('dashboard_settings'))

@app.route('/dashboard/settings/change-username', methods=['POST'])
@login_required
def change_username():
    """Ganti username admin."""
    new_username = request.form.get('new_username', '').strip()
    password = request.form.get('password_confirm')

    if not current_user.check_password(password):
        flash('Password salah, tidak bisa mengubah username!', 'error')
        return redirect(url_for('dashboard_settings'))
    if not new_username or len(new_username) < 3:
        flash('Username harus minimal 3 karakter!', 'error')
        return redirect(url_for('dashboard_settings'))
    existing = User.query.filter_by(username=new_username).first()
    if existing and existing.id != current_user.id:
        flash('Username sudah dipakai!', 'error')
        return redirect(url_for('dashboard_settings'))

    current_user.username = new_username
    db.session.commit()
    flash(f'Username berhasil diubah menjadi "{new_username}"!', 'success')
    return redirect(url_for('dashboard_settings'))

@app.route('/dashboard/skills/add', methods=['POST'])
@login_required
def add_skill():
    name = request.form.get('name')
    if name:
        skill = Skill(name=name)
        db.session.add(skill)
        db.session.commit()
        flash('Skill ditambahkan', 'success')
    return redirect(url_for('dashboard_profile'))

@app.route('/dashboard/skills/delete/<int:id>', methods=['POST'])
@login_required
def delete_skill(id):
    skill = Skill.query.get_or_404(id)
    db.session.delete(skill)
    db.session.commit()
    flash('Skill dihapus', 'success')
    return redirect(url_for('dashboard_profile'))

@app.route('/dashboard/messages')
@login_required
def dashboard_messages():
    messages = Message.query.order_by(Message.created_at.desc()).all()
    return render_template('dashboard/messages.html', messages=messages)

@app.route('/dashboard/messages/read/<int:id>', methods=['POST'])
@login_required
def read_message(id):
    msg = Message.query.get_or_404(id)
    msg.is_read = True
    db.session.commit()
    return redirect(url_for('dashboard_messages'))

@app.route('/dashboard/messages/delete/<int:id>', methods=['POST'])
@login_required
def delete_message(id):
    msg = Message.query.get_or_404(id)
    db.session.delete(msg)
    db.session.commit()
    flash('Pesan dihapus', 'success')
    return redirect(url_for('dashboard_messages'))

# ==========================================
# INISIALISASI DB & AKUN DEFAULT
# ==========================================
def setup_database():
    with app.app_context():
        db.create_all()
        # Buat user admin default jika belum ada
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
        
        # Buat profil default jika belum ada
        if not Profile.query.first():
            profile = Profile(name="Nama Anda", headline="Web Developer", about="Deskripsi portofolio Anda...")
            db.session.add(profile)
            
        db.session.commit()

if __name__ == '__main__':
    setup_database()
    app.run(debug=True)
