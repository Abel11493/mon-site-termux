from flask import Flask, render_template, request, flash, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'termux2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(100), nullable=False)
    contenu = db.Column(db.Text, nullable=False)
    date_poste = db.Column(db.DateTime, default=datetime.utcnow)

class Photo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(100))
    filename = db.Column(db.String(200))
    date = db.Column(db.DateTime, default=datetime.utcnow)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

with app.app_context():
    db.create_all()
    if Post.query.count() == 0:
        for p in [('🏠 Accueil', 'Site Flask Termux'), ('📱 Mobile', 'Python sur Android'), ('⚙️ Admin', 'Ajoutez vos posts')]:
            db.session.add(Post(titre=p[0], contenu=p[1]))
        db.session.commit()

@app.route('/')
def index():
    return render_template('index.html', posts=Post.query.order_by(Post.date_poste.desc()).all())

@app.route('/photos')
def photos():
    return render_template('photos.html', images=Photo.query.order_by(Photo.date.desc()).all())

@app.route('/admin/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        file = request.files['photo']
        titre = request.form['titre']
        if file:
            filename = f"img_{int(datetime.now().timestamp())}_{file.filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            db.session.add(Photo(titre=titre, filename=filename))
            db.session.commit()
            flash('✅ Photo uploadée !', 'success')
    return render_template('upload.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST': flash('✅ Message envoyé !', 'success'); return redirect('/')
    return render_template('contact.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        db.session.add(Post(titre=request.form['titre'], contenu=request.form['contenu']))
        db.session.commit()
        flash('✅ Post ajouté !', 'success')
        return redirect('/')
    return render_template('admin.html')

if __name__ == '__main__':
    print("🚀 Site: http://0.0.0.0:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
