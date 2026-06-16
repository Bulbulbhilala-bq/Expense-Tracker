from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
import os

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', os.urandom(24))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///spendwise.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class User(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    email    = db.Column(db.String(150), unique=True, nullable=False)
    username = db.Column(db.String(80), nullable=False)
    password = db.Column(db.String(200), nullable=False)
    expenses = db.relationship('Expense', backref='owner', lazy=True)

class Expense(db.Model):
    id         = db.Column(db.Integer, primary_key=True)
    title      = db.Column(db.String(200), nullable=False)
    amount     = db.Column(db.Float, nullable=False)
    category   = db.Column(db.String(50), default='Other')
    date       = db.Column(db.String(20), nullable=False)
    note       = db.Column(db.String(500), default='')
    created_at = db.Column(db.String(50), default=datetime.now().isoformat)
    user_id    = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

@app.route('/', methods=['GET', 'POST'])
def login():

    error = None

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()

        user = User.query.filter_by(email=email).first()

        print("Entered Password:", password)

        if user:
            print("Stored Password:", user.password)

            password_match = check_password_hash(user.password, password)

            print("Password Match:", password_match)

            if password_match:
                session['user_id'] = user.id
                session['username'] = user.username

                return redirect(url_for('expenses'))

        error = 'Invalid email or password.'

    return render_template('login.html', error=error)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('expenses'))
    error = None
    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm  = request.form.get('confirm', '').strip()

        if not email or not username or not password:
            error = 'Saare fields fill karo.'
        elif password != confirm:
            error = 'Passwords match nahi kar rahe.'
        elif len(password) < 6:
            error = 'Password kam se kam 6 characters ka hona chahiye.'
        elif User.query.filter_by(email=email).first():
            error = 'Ye email already registered hai.'
        else:
            new_user = User(
                email    = email,
                username = username,
                password = generate_password_hash(password)
            )
            db.session.add(new_user)
            db.session.commit()
            flash('Account ban gaya! Ab login karo.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/expenses')
@login_required
def expenses():
    user_expenses = Expense.query.filter_by(user_id=session['user_id'])\
                                 .order_by(Expense.date.desc()).all()
    total = sum(e.amount for e in user_expenses)
    return render_template('expenses.html', expenses=user_expenses, total=total)

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_expense():
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash('Valid amount daalo.', 'error')
            return render_template('add_expense.html')

        expense = Expense(
            title    = request.form.get('title', '').strip(),
            amount   = amount,
            category = request.form.get('category', 'Other'),
            date     = request.form.get('date', datetime.now().strftime('%Y-%m-%d')),
            note     = request.form.get('note', '').strip(),
            user_id  = session['user_id']
        )
        db.session.add(expense)
        db.session.commit()
        flash('Expense add ho gaya!', 'success')
        return redirect(url_for('expenses'))
    return render_template('add_expense.html')

@app.route('/edit/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=session['user_id']).first()
    if not expense:
        flash('Expense nahi mila.', 'error')
        return redirect(url_for('expenses'))
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash('Valid amount daalo.', 'error')
            return render_template('add_expense.html', expense=expense, editing=True)

        expense.title    = request.form.get('title', '').strip()
        expense.amount   = amount
        expense.category = request.form.get('category', 'Other')
        expense.date     = request.form.get('date', expense.date)
        expense.note     = request.form.get('note', '').strip()
        db.session.commit()
        flash('Expense update ho gaya!', 'success')
        return redirect(url_for('expenses'))
    return render_template('add_expense.html', expense=expense, editing=True)

@app.route('/delete/<int:expense_id>', methods=['POST'])
@login_required
def delete_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=session['user_id']).first()
    if expense:
        db.session.delete(expense)
        db.session.commit()
        flash('Expense delete ho gaya.', 'success')
    return redirect(url_for('expenses'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)