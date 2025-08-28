#!/usr/bin/env python3

import asyncio
import random
from datetime import datetime, timedelta
from decimal import Decimal
from faker import Faker
import asyncpg
from app.core.config import settings
from app.core.security import get_password_hash

fake = Faker()


async def populate_data():
    database_url = settings.database_url.replace("+asyncpg", "")
    conn = await asyncpg.connect(database_url)

    print("Starting data population...")

    # Create organizations
    organizations = []
    org_names = [
        "Hotel Paradise",
        "Ocean View Resort",
        "Mountain Lodge",
        "City Center Hotel",
        "Beach Resort",
    ]

    for org_name in org_names:
        org_id = await conn.fetchval(
            "INSERT INTO organizations (name) VALUES ($1) RETURNING id", org_name
        )
        organizations.append({"id": org_id, "name": org_name})
        print(f"Created organization: {org_name} (ID: {org_id})")

    # Create users
    print("\nCreated users:")
    users = []
    password_hash = get_password_hash("admin")

    for org in organizations:
        for i in range(3):  # 3 users per organization
            email = f"user{i + 1}@{org['name'].lower().replace(' ', '')}.com"
            user_id = await conn.fetchval(
                """INSERT INTO users (email, hashed_password, organization_id) 
                   VALUES ($1, $2, $3) RETURNING id""",
                email,
                password_hash,
                org["id"],
            )
            users.append({"id": user_id, "email": email, "organization_id": org["id"]})
            print(f"Email: {email} | Password: admin | Organization: {org['name']}")

    # Create reservations
    print(f"\nCreating reservations...")
    reservations = []
    for org in organizations:
        for _ in range(random.randint(10, 20)):
            checkin = fake.date_time_between(start_date="-30d", end_date="+30d")
            checkout = checkin + timedelta(days=random.randint(1, 14))

            reservation_data = {
                "organization_id": org["id"],
                "external_id": fake.uuid4(),
                "checkin_at": checkin,
                "checkout_at": checkout if random.choice([True, False]) else None,
                "scheduled_checkin_at": checkin,
                "scheduled_checkout_at": checkout,
                "stay_length_in_days": (checkout - checkin).days,
                "total_spend": Decimal(str(random.uniform(100, 2000))),
                "payment_method": random.choice(
                    ["credit_card", "cash", "bank_transfer"]
                ),
                "guests_quantity": random.randint(1, 4),
                "guests_countries": '["US", "CA", "UK"]'
                if random.choice([True, False])
                else None,
                "guests_names": '["John Doe", "Jane Smith"]'
                if random.choice([True, False])
                else None,
                "guests": "[]",
                "rooms": '["101", "102"]' if random.choice([True, False]) else "[]",
                "raw_data": None,
            }

            reservation_id = await conn.fetchval(
                """INSERT INTO reservations 
                   (organization_id, external_id, checkin_at, checkout_at, scheduled_checkin_at, 
                    scheduled_checkout_at, stay_length_in_days, total_spend, payment_method, 
                    guests_quantity, guests_countries, guests_names, guests, rooms, raw_data) 
                   VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15) RETURNING id""",
                *reservation_data.values(),
            )
            reservations.append({"id": reservation_id, "organization_id": org["id"]})

    print(f"Created {len(reservations)} reservations")

    # Create guests
    print("Creating guests...")
    guests = []
    for org in organizations:
        for _ in range(random.randint(20, 40)):
            guest_data = {
                "organization_id": org["id"],
                "email": fake.email(),
                "birth_date": fake.date_of_birth(minimum_age=18, maximum_age=80),
                "external_id": fake.uuid4(),
                "first_name": fake.first_name(),
                "last_name": fake.last_name(),
                "gender": random.choice(["M", "F", "Other"]),
                "is_checked_in": random.choice([True, False]),
                "is_checked_out": random.choice([True, False]),
                "is_card_swiped": random.choice([True, False]),
                "language": random.choice(["English", "Spanish", "French", "German"]),
                "nationality": fake.country(),
                "phone": fake.phone_number(),
                "documents": "[]",
                "raw_data": None,
            }

            guest_id = await conn.fetchval(
                """INSERT INTO guests 
                   (organization_id, email, birth_date, external_id, first_name, last_name, 
                    gender, is_checked_in, is_checked_out, is_card_swiped, language, 
                    nationality, phone, documents, raw_data) 
                   VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15) RETURNING id""",
                *guest_data.values(),
            )
            guests.append({"id": guest_id, "organization_id": org["id"]})

    print(f"Created {len(guests)} guests")

    # Create food and beverage orders
    print("Creating food and beverage orders...")
    food_orders = []
    for org in organizations:
        org_reservations = [
            r for r in reservations if r["organization_id"] == org["id"]
        ]
        org_guests = [g for g in guests if g["organization_id"] == org["id"]]

        for _ in range(random.randint(30, 60)):
            reservation = random.choice(org_reservations) if org_reservations else None
            guest = random.choice(org_guests) if org_guests else None

            order_data = {
                "organization_id": org["id"],
                "reservation_id": reservation["id"] if reservation else None,
                "guest_id": guest["id"] if guest else None,
                "guest_name": fake.name(),
                "item_name": random.choice(
                    ["Coffee", "Breakfast", "Lunch", "Dinner", "Wine", "Beer"]
                ),
                "quantity": random.randint(1, 5),
                "total_value": Decimal(str(random.uniform(10, 150))),
            }

            await conn.execute(
                """INSERT INTO food_beverages_orders 
                   (organization_id, reservation_id, guest_id, guest_name, item_name, quantity, total_value) 
                   VALUES ($1, $2, $3, $4, $5, $6, $7)""",
                *order_data.values(),
            )
            food_orders.append(order_data)

    print(f"Created {len(food_orders)} food and beverage orders")

    # Create program activities
    print("Creating program activities...")
    activities = []
    activity_names = [
        "Yoga Class",
        "Pool Party",
        "Beach Volleyball",
        "Cooking Class",
        "Wine Tasting",
        "Spa Treatment",
    ]

    for org in organizations:
        for activity_name in activity_names:
            activity_data = {
                "organization_id": org["id"],
                "program_code": f"{activity_name.upper().replace(' ', '_')}_{org['id']}",
                "name": activity_name,
                "category": random.choice(
                    ["Wellness", "Recreation", "Culinary", "Entertainment"]
                ),
                "description": fake.text(max_nb_chars=200),
                "duration_in_mins": random.choice([30, 45, 60, 90, 120]),
                "physical_intensity_level": random.choice(["Low", "Medium", "High"]),
                "min_age_requirement": random.choice([None, 12, 16, 18, 21]),
                "max_group_size": random.randint(5, 25),
                "program_cost": Decimal(str(random.uniform(25, 200))),
                "languages_offered": '["English", "Spanish"]',
            }

            activity_id = await conn.fetchval(
                """INSERT INTO program_activities 
                   (organization_id, program_code, name, category, description, duration_in_mins, 
                    physical_intensity_level, min_age_requirement, max_group_size, program_cost, languages_offered) 
                   VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11) RETURNING id""",
                *activity_data.values(),
            )
            activities.append(
                {"id": activity_id, "organization_id": org["id"], "name": activity_name}
            )

    print(f"Created {len(activities)} program activities")

    # Create spaces
    print("Creating spaces...")
    space_types = ["Room", "Conference Room", "Restaurant", "Spa", "Pool Area", "Gym"]

    for org in organizations:
        for i, space_type in enumerate(space_types):
            space_data = {
                "organization_id": org["id"],
                "external_id": f"{space_type.upper().replace(' ', '_')}_{org['id']}_{i}",
                "name": f"{space_type} {i + 1}",
                "type": space_type,
                "is_active": random.choice([True, False]),
                "descriptions": "{}",
                "lock_details": "{}",
            }

            await conn.execute(
                """INSERT INTO spaces 
                   (organization_id, external_id, name, type, is_active, descriptions, lock_details) 
                   VALUES ($1, $2, $3, $4, $5, $6, $7)""",
                *space_data.values(),
            )

    print(f"Created spaces for all organizations")

    # Create rates
    print("Creating rates...")
    rate_types = ["Standard", "Premium", "Deluxe", "Suite"]

    for org in organizations:
        for rate_type in rate_types:
            rate_data = {
                "organization_id": org["id"],
                "external_id": f"{rate_type.upper()}_{org['id']}",
                "name": f"{rate_type} Rate",
                "is_active": True,
                "is_enabled": True,
                "is_public": True,
                "type": rate_type,
                "pricing": '{"base_rate": 100, "currency": "USD"}',
                "raw_data": None,
            }

            await conn.execute(
                """INSERT INTO rates 
                   (organization_id, external_id, name, is_active, is_enabled, is_public, type, pricing, raw_data) 
                   VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)""",
                *rate_data.values(),
            )

    print(f"Created rates for all organizations")

    # Create inventory
    print("Creating inventory...")
    products = ["Towels", "Shampoo", "Soap", "Wine", "Beer", "Coffee", "Tea"]

    for org in organizations:
        for product in products:
            inventory_data = {
                "organization_id": org["id"],
                "product_uuid": f"{product.upper()}_{org['id']}_{fake.uuid4()}",
                "product_code": f"{product.upper()}_CODE_{org['id']}",
                "count": random.randint(10, 500),
            }

            await conn.execute(
                """INSERT INTO inventory 
                   (organization_id, product_uuid, product_code, count) 
                   VALUES ($1, $2, $3, $4)""",
                *inventory_data.values(),
            )

    print(f"Created inventory for all organizations")

    await conn.close()
    print("\nData population completed successfully!")


if __name__ == "__main__":
    asyncio.run(populate_data())
