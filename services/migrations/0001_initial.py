import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name='ProviderProfile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('phone', models.CharField(max_length=20)),
                ('village', models.CharField(max_length=100)),
                ('service_type', models.CharField(choices=[('coolie', 'Coolie / Agricultural Workers'), ('tractor', 'Tractor Services'), ('jcb', 'JCB Services'), ('animal_doctor', 'Animal Doctor'), ('electrician', 'Electrician'), ('transport', 'Transport Services'), ('milk', 'Milk Orders'), ('plumber', 'Plumber'), ('carpenter', 'Carpenter'), ('bike_mechanic', 'Bike Mechanic')], max_length=30)),
                ('description', models.TextField(blank=True)),
                ('latitude', models.FloatField()),
                ('longitude', models.FloatField()),
                ('available_from', models.TimeField(default='06:00')),
                ('available_to', models.TimeField(default='18:00')),
                ('is_active', models.BooleanField(default=True)),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='Booking',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order_id', models.CharField(editable=False, max_length=12, unique=True)),
                ('service_type', models.CharField(choices=[('coolie', 'Coolie / Agricultural Workers'), ('tractor', 'Tractor Services'), ('jcb', 'JCB Services'), ('animal_doctor', 'Animal Doctor'), ('electrician', 'Electrician'), ('transport', 'Transport Services'), ('milk', 'Milk Orders'), ('plumber', 'Plumber'), ('carpenter', 'Carpenter'), ('bike_mechanic', 'Bike Mechanic')], max_length=30)),
                ('work_type', models.CharField(choices=[('rice_natu', 'Rice Natu (నాట్లు వేయడం)'), ('kalupu', 'Kalupu (కలుపు తీయడం)'), ('harvesting', 'Harvesting (కోతలు)'), ('other', 'Other agricultural work'), ('ploughing', 'Ploughing'), ('rotavator', 'Rotavator'), ('trolley', 'Trolley transport'), ('land_levelling', 'Land preparation / levelling'), ('digging', 'Digging'), ('pond_excavation', 'Pond excavation'), ('cow', 'Cow treatment'), ('buffalo', 'Buffalo treatment'), ('goat', 'Goat treatment'), ('sheep', 'Sheep treatment'), ('emergency_visit', 'Emergency visit'), ('house_wiring', 'House wiring'), ('motor_repair', 'Motor repair'), ('pump_repair', 'Pump set repair'), ('goat_transport', 'Goat / sheep transport'), ('goods_transport', 'Agricultural goods transport'), ('cow_milk', 'Cow milk'), ('buffalo_milk', 'Buffalo milk'), ('tap_leak', 'Tap / pipe leakage'), ('bathroom_repair', 'Bathroom / toilet repair'), ('water_tank', 'Water tank installation'), ('pipeline_repair', 'Water pipeline repair'), ('door_window', 'Door / window repair'), ('furniture_making', 'Furniture making'), ('furniture_repair', 'Cot / table / chair repair'), ('breakdown', 'Bike breakdown service'), ('puncture', 'Puncture repair'), ('battery_start', 'Battery / starting problem'), ('oil_service', 'Oil change / general service')], default='other', max_length=30)),
                ('details', models.TextField(blank=True)),
                ('village', models.CharField(max_length=100)),
                ('phone', models.CharField(max_length=20)),
                ('latitude', models.FloatField()),
                ('longitude', models.FloatField()),
                ('booking_date', models.DateField()),
                ('start_time', models.TimeField()),
                ('end_time', models.TimeField()),
                ('quantity', models.PositiveIntegerField(default=1, help_text='Workers, hours, or milk litres as appropriate')),
                ('status', models.CharField(choices=[('pending', 'Pending'), ('accepted', 'Accepted'), ('rejected', 'Rejected'), ('in_progress', 'In Progress'), ('completed', 'Completed'), ('cancelled', 'Cancelled')], default='pending', max_length=20)),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('customer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='customer_bookings', to=settings.AUTH_USER_MODEL)),
                ('provider', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='bookings', to='services.providerprofile')),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='BookingStatusLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('status', models.CharField(max_length=20)),
                ('note', models.CharField(blank=True, max_length=255)),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('booking', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='status_logs', to='services.booking')),
                ('updated_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['created_at']},
        ),
    ]
