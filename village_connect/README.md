# Village Connect — Django local services booking platform

A starter Django application for a village-based booking platform. It includes 10 separate service categories, service-specific booking forms, customer accounts, provider profiles, provider request management, customer order tracking, status history, and a map view.

## Included services
1. Coolie / Agricultural Workers
2. Tractor Services
3. JCB Services
4. Animal Doctor
5. Electrician
6. Transport Services
7. Milk Orders
8. Plumber
9. Carpenter
10. Bike Mechanic

Each service card opens its own booking page, so its work-options list is limited to that service.

## Windows PowerShell setup

Open PowerShell in the folder containing `manage.py`:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

If you already have a virtual environment, activate it and run `pip install -r requirements.txt` followed by `python manage.py migrate`.

## Main pages
- `/` — home and service list
- `/register/` — customer registration
- `/accounts/login/` — login
- `/dashboard/` — customer bookings and account dashboard
- `/provider/register/` — create or edit provider profile
- `/provider/orders/` — provider dashboard and assigned requests
- `/booking/VCXXXXXXXX/` — booking details and status timeline
- `/admin/` — Django administration

Example service booking URLs:
- `/book/coolie/`
- `/book/tractor/`
- `/book/jcb/`
- `/book/animal_doctor/`
- `/book/electrician/`
- `/book/transport/`
- `/book/milk/`
- `/book/plumber/`
- `/book/carpenter/`
- `/book/bike_mechanic/`

## Important configuration
Edit `config/settings.py` and replace these placeholders with your actual village-centre details:

```python
MAIN_VILLAGE_NAME = "Your Village"
MAIN_VILLAGE_LATITUDE = 15.0000
MAIN_VILLAGE_LONGITUDE = 80.0000
SERVICE_RADIUS_KM = 20
```

The sample coordinates are placeholders, not your real village location. The current starter uses the configured radius for provider matching; a production deployment should additionally validate that both customer and provider coordinates are inside the central village boundary.

## Provider workflow
1. Register/login as a user.
2. Open Provider Registration and enter service type, phone, village, coordinates and working hours.
3. A customer creates a booking from a specific service card.
4. The system assigns the nearest active provider for that service within the configured distance from the customer location, if found.
5. The provider opens Provider Orders and accepts/rejects the request, starts work, or marks it completed.
6. The customer can track the status and status-update timeline from their dashboard/order page. Customers can cancel pending bookings.

## Database migrations
This project includes `services/migrations/0001_initial.py`, which creates the provider, booking and booking-status-history tables. Run `python manage.py migrate` after extracting the project. Do not delete `db.sqlite3` to fix a migration issue; back it up first if you are changing database files.

## Production notes
This is a learning/starter project, not yet production-ready. Before public launch, configure a secure `SECRET_KEY`, `DEBUG=False`, correct `ALLOWED_HOSTS`, PostgreSQL, HTTPS, proper customer/provider geofence validation, booking-slot conflict checks, provider verification, rate limiting, privacy controls, and real SMS/WhatsApp/payment integrations. Do not expose customer phone/location details beyond the assigned provider and authorized admins.
