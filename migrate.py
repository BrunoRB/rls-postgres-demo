#!/usr/bin/env python3

import asyncio
import asyncpg
from app.core.config import settings


async def create_database_and_tables():
    database_url = settings.database_url.replace("+asyncpg", "")

    # Connect without specifying database to create it
    base_url = database_url.rsplit("/", 1)[0]
    db_name = database_url.rsplit("/", 1)[1]

    conn = await asyncpg.connect(base_url + "/postgres")

    # Check if database exists, create if not
    result = await conn.fetchval(
        "SELECT 1 FROM pg_database WHERE datname = $1", db_name
    )
    if not result:
        await conn.execute(f'CREATE DATABASE "{db_name}"')
        print(f"Created database: {db_name}")

    await conn.close()

    # Now connect to the target database
    conn = await asyncpg.connect(database_url)

    # Create organizations table first (referenced by others)
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS organizations (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
    """)

    # Create users table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            hashed_password VARCHAR(255) NOT NULL,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
        CREATE INDEX IF NOT EXISTS idx_users_organization_id ON users(organization_id);
    """)

    # Create reservations table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            external_id VARCHAR(255) UNIQUE,
            checkin_at TIMESTAMPTZ,
            checkout_at TIMESTAMPTZ NULL,
            guests_countries JSONB,
            guests_names JSONB,
            scheduled_checkin_at TIMESTAMPTZ,
            scheduled_checkout_at TIMESTAMPTZ,
            stay_length_in_days INT,
            total_spend DECIMAL(12, 2),
            payment_method VARCHAR(50),
            guests_quantity INT,
            guests JSONB,
            rooms JSONB,
            raw_data JSONB NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_reservations_organization_id ON reservations(organization_id);
    """)

    # Create guests table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS guests (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            email VARCHAR(255),
            birth_date DATE,
            external_id VARCHAR(255) UNIQUE,
            first_name VARCHAR(255),
            last_name VARCHAR(255),
            gender VARCHAR(10),
            is_checked_in BOOLEAN,
            is_checked_out BOOLEAN,
            is_card_swiped BOOLEAN,
            language VARCHAR(255),
            nationality VARCHAR(255),
            phone VARCHAR(255),
            documents JSONB,
            raw_data JSONB,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_guests_organization_id ON guests(organization_id);
    """)

    # Create food_beverages_orders table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS food_beverages_orders (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            reservation_id INT REFERENCES reservations(id),
            guest_id INT REFERENCES guests(id),
            guest_name VARCHAR(255),
            item_name VARCHAR(255) NOT NULL,
            quantity INT NOT NULL,
            total_value DECIMAL(10, 2) NOT NULL,
            ordered_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_food_beverages_orders_organization_id ON food_beverages_orders(organization_id);
    """)

    # Create program_activities table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS program_activities (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            program_code VARCHAR(50) UNIQUE NOT NULL,
            name VARCHAR(255) NOT NULL,
            category VARCHAR(255),
            description TEXT,
            duration_in_mins INT,
            physical_intensity_level VARCHAR(50),
            min_age_requirement INT,
            max_group_size INT,
            program_cost DECIMAL(10, 2),
            languages_offered JSONB,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_program_activities_organization_id ON program_activities(organization_id);
    """)

    # Create program_activities_slots table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS program_activities_slots (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            program_activity_id INT REFERENCES program_activities(id),
            program_activity_name VARCHAR(255),
            scheduled_datetime TIMESTAMPTZ NOT NULL,
            capacity INT,
            booked INT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_program_activities_slots_organization_id ON program_activities_slots(organization_id);
    """)

    # Create program_activities_bookings table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS program_activities_bookings (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            reservation_id INT REFERENCES reservations(id),
            guest_id INT REFERENCES guests(id),
            guest_name VARCHAR(255),
            num_guests INT,
            program_activity_id INT REFERENCES program_activities(id),
            program_activity_name VARCHAR(255),
            booking_datetime TIMESTAMPTZ,
            booking_cost DECIMAL(10, 2),
            payment_status VARCHAR(50),
            booking_status VARCHAR(50),
            guest_review TEXT,
            guest_sentiment_score DECIMAL(4, 3),
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_program_activities_bookings_organization_id ON program_activities_bookings(organization_id);
    """)

    # Create spaces table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS spaces (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            external_id VARCHAR(255) UNIQUE,
            name VARCHAR(255) NOT NULL,
            type VARCHAR(50),
            is_active BOOLEAN,
            descriptions JSONB,
            lock_details JSONB,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_spaces_organization_id ON spaces(organization_id);
    """)

    # Create rates table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS rates (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            external_id VARCHAR(255) UNIQUE,
            name VARCHAR(255) NOT NULL,
            is_active BOOLEAN,
            is_enabled BOOLEAN,
            is_public BOOLEAN,
            type VARCHAR(50),
            pricing JSONB,
            raw_data JSONB,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_rates_organization_id ON rates(organization_id);
    """)

    # Create inventory table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            product_uuid VARCHAR(255) UNIQUE NOT NULL,
            product_code VARCHAR(255),
            count INT NOT NULL,
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_inventory_organization_id ON inventory(organization_id);
    """)

    # Create inventory_outbound_logs table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS inventory_outbound_logs (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            product_uuid VARCHAR(255) REFERENCES inventory(product_uuid),
            logged_at TIMESTAMPTZ DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_inventory_outbound_logs_organization_id ON inventory_outbound_logs(organization_id);
    """)

    # Create department_activity_logs table
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS department_activity_logs (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER NOT NULL REFERENCES organizations(id),
            user_id VARCHAR(255),
            user_name VARCHAR(255),
            department VARCHAR(255),
            task VARCHAR(255),
            notes TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_department_activity_logs_organization_id ON department_activity_logs(organization_id);
    """)

    print("All tables created successfully!")

    # Now implement Row Level Security policies
    await setup_row_level_security(conn)

    await conn.close()


async def setup_row_level_security(conn):
    """Set up Row Level Security policies for multi-tenant isolation"""
    print("Setting up Row Level Security policies...")

    # Create a function to get current user's organization_id
    await conn.execute("""
        CREATE OR REPLACE FUNCTION current_user_organization_id()
        RETURNS INTEGER AS $$
        BEGIN
            RETURN current_setting('app.current_organization_id')::INTEGER;
        EXCEPTION
            WHEN OTHERS THEN
                RETURN NULL;
        END;
        $$ LANGUAGE plpgsql STABLE;
    """)

    # List of tables that need RLS (all except organizations and users)
    tables_with_rls = [
        "reservations",
        "guests",
        "food_beverages_orders",
        "program_activities",
        "program_activities_slots",
        "program_activities_bookings",
        "spaces",
        "rates",
        "inventory",
        "inventory_outbound_logs",
        "department_activity_logs",
    ]

    # Enable RLS and create policies for each table
    for table in tables_with_rls:
        # Enable RLS and force it even for table owners
        await conn.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;")
        await conn.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY;")

        # Drop existing policies if they exist
        await conn.execute(f"""
            DROP POLICY IF EXISTS {table}_organization_policy ON {table};
        """)

        # Create policy to restrict access to same organization
        await conn.execute(f"""
            CREATE POLICY {table}_organization_policy ON {table}
                FOR ALL
                TO PUBLIC
                USING (organization_id = current_user_organization_id());
        """)

        print(f"RLS enabled for {table}")

    print("Row Level Security setup completed!")


if __name__ == "__main__":
    asyncio.run(create_database_and_tables())
