import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, DateField, SelectField
from wtforms.validators import DataRequired
from flask_sqlalchemy import SQLAlchemy
import psycopg2
from datetime import date

load_dotenv()  # reads .env on your computer
app = Flask(__name__)
DATABASE_URL = os.environ["DATABASE_URL"]
app.config['SECRET_KEY'] = os.environ["SECRET_KEY"]
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL.replace('postgresql://', 'postgresql+psycopg2://', 1)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Example room data (in a real application, this would come from a database)
rooms = [
    ('101', 'Single Room'),
    ('102', 'Double Room'),
    ('103', 'Deluxe Room')
]

class Guest(db.Model):
    guest_id = db.Column(db.Integer, primary_key=True)
    guest_name = db.Column(db.String(255), nullable=False)
    contact_info = db.Column(db.String(255))

class Room(db.Model):
    room_number = db.Column(db.String(10), primary_key=True)
    # other room fields...

class Booking(db.Model):
    booking_id = db.Column(db.Integer, primary_key=True)
    guest_id = db.Column(db.Integer, db.ForeignKey('guest.guest_id'), nullable=False)
    room_number = db.Column(db.String(10), db.ForeignKey('room.room_number'), nullable=False)
    check_in_date = db.Column(db.Date, nullable=False)
    check_out_date = db.Column(db.Date, nullable=False)
    # other booking fields...

class BookingForm(FlaskForm):
    guest_name = StringField('Guest Name', validators=[DataRequired()])
    room_number = SelectField('Room Number', choices=rooms, validators=[DataRequired()])
    check_in_date = DateField('Check-In Date', format='%Y-%m-%d', validators=[DataRequired()])
    check_out_date = DateField('Check-Out Date', format='%Y-%m-%d', validators=[DataRequired()])
    contact_info = StringField('Contact Information', validators=[DataRequired()])
    submit = SubmitField('Book Now')

@app.route('/')
def index():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    cur.execute('SELECT booking.booking_id, guest.guest_name, booking.room_number, booking.check_in_date, booking.check_out_date '
                'FROM booking JOIN guest ON booking.guest_id = guest.guest_id ORDER BY booking.booking_id')
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('index.html', data=data, today=date.today())

@app.route('/booking', methods=['GET', 'POST'])
def booking():
    form = BookingForm()
    error = None
    if form.validate_on_submit():
        if form.check_out_date.data <= form.check_in_date.data:
            error = 'The check-out date must be later than the check-in date.'
        else:
            new_guest = Guest(guest_name=form.guest_name.data, contact_info=form.contact_info.data)
            db.session.add(new_guest)
            db.session.flush()  # Flush to get the ID of the new guest

            new_booking = Booking(
                guest_id = new_guest.guest_id,
                room_number = form.room_number.data,
                check_in_date = form.check_in_date.data,
                check_out_date = form.check_out_date.data
            )
            db.session.add(new_booking)
            db.session.commit()

            return redirect(url_for('index'))

    return render_template('booking.html', form=form, error=error)

@app.route('/admin')
def admin():
    booking_id = request.args.get('booking_id')
    name = request.args.get('name')
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')

    query = ('SELECT booking.booking_id, booking.room_number, guest.guest_name, guest.contact_info, booking.check_in_date, booking.check_out_date '
             'FROM booking JOIN guest ON booking.guest_id = guest.guest_id WHERE TRUE')
    params = []
    if booking_id:
        query += ' AND booking.booking_id = %s'
        params.append(booking_id)
    if name:
        query += ' AND guest.guest_name ILIKE %s'
        params.append(f'%{name}%')
    if date_from:
        query += ' AND booking.check_in_date >= %s'
        params.append(date_from)
    if date_to:
        query += ' AND booking.check_out_date <= %s'
        params.append(date_to)
    query += ' ORDER BY booking.booking_id'

    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    cur.execute(query, params)
    bookings = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('admin.html', bookings=bookings)

if __name__ == '__main__':
    app.run(debug=True)
