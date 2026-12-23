# Hotel Booking Site

- hotel_frontend: guests see the bookings and book a room
- hotel_backend: the admin sees all bookings, changes dates and cancels bookings

Both apps use the same database.

## Run on your computer

1. Create the database hotel-2026 in pgAdmin with the tables room, guest and booking.
2. In hotel_frontend and in hotel_backend, copy .env.example to .env and put in your own password.

```
cp .env.example .env
```

3. Install the packages and start the frontend.

```
cd hotel_frontend
pip install -r requirements.txt
flask --app app run --port 5000
```

4. Start the backend in a second terminal.

```
cd hotel_backend
pip install -r requirements.txt
flask --app app run --port 5001
```

5. Open http://127.0.0.1:5000 (frontend) and http://127.0.0.1:5001 (backend) in the browser.

## Deployment

- Platform: Render (two Web Services, Free) with Render Postgres (Free), region Singapore
- Root Directory: `hotel_frontend` for the first Web Service, `hotel_backend` for the second
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Environment variables (both services): `DATABASE_URL`, `SECRET_KEY`

### Load the database

1. In pgAdmin, right-click the local database hotel-2026 and choose Backup. Format Plain, file hotel.sql. On the Data Options tab, do not save Owner and Privileges.
2. Connect pgAdmin to the Render database with the External Database URL (SSL mode require).
3. Right-click the database on the Render server and choose Restore with hotel.sql.
4. Check it in the Query Tool with `SELECT * FROM booking;`
