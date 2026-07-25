from datetime import UTC, datetime, timedelta
from sqlalchemy import select

from app.core.security import hash_password
from app.db import Base, SessionLocal, engine
from app.models import (
    Booking, Branch, MaintenanceTicket, OperationalRecord, Organization, Payment,
    SupportTicket, User, Vehicle, VehicleCategory,
)

DEMO_PASSWORD = "Demo@123"


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        org = db.scalar(select(Organization).where(Organization.name == "MathTech Mobility"))
        if org:
            print("Seed data already exists.")
            return
        org = Organization(name="MathTech Mobility")
        db.add(org)
        db.flush()

        branches = [
            Branch(organization_id=org.id, name="Dehradun Central", city="Dehradun", address="Rajpur Road", phone="+91 70000 00001"),
            Branch(organization_id=org.id, name="Delhi Airport", city="New Delhi", address="IGI Airport Zone", phone="+91 70000 00002"),
            Branch(organization_id=org.id, name="Rishikesh Hub", city="Rishikesh", address="Tapovan", phone="+91 70000 00003"),
        ]
        db.add_all(branches)
        db.flush()

        user_specs = [
            ("System Administrator", "admin@rental.local", "system_admin", branches[0].id),
            ("Branch Manager", "branch@rental.local", "branch_manager", branches[0].id),
            ("Reservation Agent", "agent@rental.local", "reservation_agent", branches[0].id),
            ("Fleet Manager", "fleet@rental.local", "fleet_manager", branches[0].id),
            ("Inspection Officer", "inspection@rental.local", "inspection_officer", branches[0].id),
            ("Maintenance Technician", "maintenance@rental.local", "maintenance_technician", branches[0].id),
            ("Finance Officer", "finance@rental.local", "finance_officer", branches[0].id),
            ("Support Agent", "support@rental.local", "support_agent", branches[0].id),
            ("Demo Driver", "driver@rental.local", "driver", branches[0].id),
            ("Fleet Partner", "owner@rental.local", "vehicle_owner", branches[0].id),
            ("Corporate Administrator", "corporate@rental.local", "corporate_admin", branches[1].id),
            ("Demo Customer", "customer@rental.local", "customer", branches[0].id),
            ("Internal Auditor", "auditor@rental.local", "auditor", branches[0].id),
        ]
        users = {}
        for name, email, role, branch_id in user_specs:
            user = User(
                organization_id=org.id, branch_id=branch_id, full_name=name, email=email,
                password_hash=hash_password(DEMO_PASSWORD), role=role, phone="+91 90000 00000"
            )
            db.add(user)
            db.flush()
            users[role] = user

        categories_data = [
            ("City Bicycle", "bicycle", 1, 250, 500, False),
            ("Electric Scooter", "electric_scooter", 2, 650, 1500, False),
            ("Premium Motorcycle", "motorcycle", 2, 1800, 5000, True),
            ("Compact Hatchback", "car", 5, 2500, 8000, False),
            ("Executive Sedan", "car", 5, 4200, 12000, False),
            ("Luxury SUV", "luxury_car", 7, 9500, 30000, False),
            ("Cargo Van", "commercial_van", 2, 5200, 18000, True),
            ("Heavy Truck", "truck", 2, 14000, 50000, True),
            ("Tourist Bus", "bus", 40, 22000, 60000, True),
            ("Excavator", "construction_equipment", 1, 30000, 100000, True),
            ("Agricultural Tractor", "agricultural_vehicle", 1, 9000, 30000, True),
            ("Camper Van", "recreational_vehicle", 5, 12000, 40000, False),
        ]
        categories = []
        for name, vt, seats, rate, deposit, special in categories_data:
            c = VehicleCategory(
                organization_id=org.id, name=name, vehicle_type=vt, seats=seats,
                base_daily_rate=rate, deposit_amount=deposit, requires_special_licence=special
            )
            db.add(c); db.flush(); categories.append(c)

        vehicles_data = [
            (0, "UK07-BI-1001", "Hero", "Urban Cycle", 2025, "human", "single", 260),
            (1, "UK07-EV-2001", "Ather", "450X", 2025, "electric", "automatic", 700),
            (2, "UK07-BK-3001", "Royal Enfield", "Himalayan", 2024, "petrol", "manual", 1950),
            (3, "UK07-CA-4001", "Maruti", "Baleno", 2025, "petrol", "manual", 2650),
            (4, "DL01-CA-5001", "Hyundai", "Verna", 2025, "petrol", "automatic", 4500),
            (5, "DL01-LX-6001", "Toyota", "Fortuner", 2024, "diesel", "automatic", 9900),
            (6, "UK07-CV-7001", "Tata", "Winger Cargo", 2023, "diesel", "manual", 5600),
            (7, "DL01-TR-8001", "Ashok Leyland", "AVTR", 2023, "diesel", "manual", 14500),
            (8, "UK07-BS-9001", "Volvo", "9400 Coach", 2023, "diesel", "automatic", 23500),
            (9, "UK07-EX-10001", "JCB", "3DX", 2022, "diesel", "manual", 32000),
            (10, "UK07-AG-11001", "Mahindra", "575 DI", 2024, "diesel", "manual", 9200),
            (11, "UK07-RV-12001", "Force", "Traveller Camper", 2024, "diesel", "manual", 12500),
        ]
        vehicles = []
        for idx, reg, make, model, year, fuel, transmission, rate in vehicles_data:
            vehicle = Vehicle(
                organization_id=org.id, branch_id=branches[idx % len(branches)].id,
                category_id=categories[idx].id, owner_id=users["vehicle_owner"].id if idx in {5, 11} else None,
                registration_number=reg, make=make, model=model, year=year, fuel_type=fuel,
                transmission=transmission, daily_rate=rate, odometer_km=1200 + idx * 750,
                fuel_or_charge_level=75 + idx % 4 * 5, status="available"
            )
            db.add(vehicle); db.flush(); vehicles.append(vehicle)

        start = datetime.now(UTC) + timedelta(days=2)
        booking = Booking(
            organization_id=org.id, customer_id=users["customer"].id, branch_id=branches[0].id,
            category_id=categories[3].id, vehicle_id=vehicles[3].id, rental_model="self_drive",
            start_at=start, end_at=start + timedelta(days=3), pickup_location="Dehradun Central",
            return_location="Dehradun Central", status="confirmed", base_amount=7500,
            tax_amount=1350, deposit_amount=8000, total_amount=8850, notes="Seeded demonstration booking"
        )
        db.add(booking); db.flush()
        vehicles[3].status = "reserved"
        db.add(Payment(
            organization_id=org.id, booking_id=booking.id, payment_type="rental", amount=8850,
            method="card", status="completed", transaction_reference="DEMO-TXN-001"
        ))
        db.add(MaintenanceTicket(
            organization_id=org.id, vehicle_id=vehicles[6].id, assigned_to_id=users["maintenance_technician"].id,
            title="Scheduled brake inspection", priority="high", status="open",
            description="Inspect brake pads and hydraulic pressure", estimated_cost=6500
        ))
        db.add(SupportTicket(
            organization_id=org.id, booking_id=booking.id, customer_id=users["customer"].id,
            assigned_to_id=users["support_agent"].id, category="booking", priority="medium",
            status="open", subject="Add an additional driver", description="Customer requested an additional verified driver."
        ))

        operational_seed = [
            ("drivers", "DRV-001", "Driver licence and duty profile", "verified", users["driver"].id, {"licenceClass": "LMV", "rating": 4.8, "availability": "available"}),
            ("vehicle-owners", "OWN-001", "Fleet partner onboarding", "active", users["vehicle_owner"].id, {"commissionPercent": 15, "bankVerified": True}),
            ("corporate-accounts", "CORP-001", "TechNova corporate mobility", "active", users["corporate_admin"].id, {"creditLimit": 500000, "billingCycle": "monthly"}),
            ("dispatch", "DSP-001", "Airport chauffeur assignment", "scheduled", users["driver"].id, {"pickup": "IGI Airport", "etaMinutes": 25}),
            ("insurance-claims", "CLM-001", "Minor bumper damage review", "under_review", None, {"estimatedDamage": 18000, "deductible": 5000}),
            ("fines-tolls", "FINE-001", "Expressway toll reconciliation", "pending", None, {"amount": 450, "bookingId": booking.id}),
            ("roadside-assistance", "RSA-001", "Battery jump-start request", "resolved", None, {"arrivalMinutes": 22}),
            ("documents", "DOC-001", "Vehicle insurance renewal", "expiry_alert", None, {"expiresInDays": 28}),
            ("compliance", "CMP-001", "Commercial permit verification", "compliant", None, {"region": "Uttarakhand"}),
            ("fuel-charging", "FUEL-001", "EV charging session", "completed", None, {"kWh": 24.5, "cost": 420}),
            ("notifications", "NTF-001", "Pickup reminder campaign", "sent", None, {"channel": "sms", "recipients": 18}),
            ("loyalty-coupons", "LOY-001", "Weekend explorer offer", "active", None, {"discountPercent": 12}),
            ("gps-telematics", "GPS-001", "Geofence monitoring policy", "active", None, {"speedAlert": 100}),
            ("resale-retirement", "RET-001", "High-mileage vehicle assessment", "review", None, {"odometerKm": 198000}),
        ]
        for domain, reference, title, status, owner, payload in operational_seed:
            db.add(OperationalRecord(
                organization_id=org.id, domain=domain, reference=reference, title=title,
                status=status, owner_user_id=owner, payload=payload
            ))

        db.commit()
        print("Seed completed.")
        print("Demo password:", DEMO_PASSWORD)
    finally:
        db.close()


if __name__ == "__main__":
    seed()
