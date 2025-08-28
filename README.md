# Row Level Security POC - Hotel Management System

A multi-tenant hotel management system built with FastAPI and PostgreSQL, implementing Row Level Security (RLS) for tenant isolation.

This RLS implementation makes use of [local variables](https://www.postgresql.org/docs/7.3/sql-set.html). 
The variation with different connections per tenants will produce the same result, the implementation only difers in
that we'll have different db users and connections strings for every tenant on [app/core/auth.py](app/core/auth.py).

## Features

- **Multi-tenant Architecture**: Organizations are isolated using PostgreSQL Row Level Security
- **Authentication**: JWT-based authentication with FastAPI
- **CRUD Operations**: Complete CRUD for reservations, guests, and other entities
- **Row Level Security**: Automatic tenant isolation at the database level
- **Docker Support**: Easy deployment with Docker Compose


## start the app

 - `docker compose up`

 - docker bash into the api container `docker exec -it <container> bash`

 - run the migrations `python3 migrate.py`

 - populate the db with sample data `python3 populate_data.py`


## Test RLS

The API will be available at: http://localhost:8000

API Documentation: http://localhost:8000/docs

After running the populate script, you can use these sample credentials:

**Hotel Paradise:**
- user1@hotelparadise.com / admin
- user2@hotelparadise.com / admin
- user3@hotelparadise.com / admin

**Ocean View Resort:**
- user1@oceanviewresort.com / admin
- user2@oceanviewresort.com / admin
- user3@oceanviewresort.com / admin

(And similarly for other organizations)

1. **Login with a user from Organization A and check that you only see data from org A**:
```
curl -X POST "http://localhost:8000/auth/login" \
      -H "Content-Type: application/json" \
      -d '{"email": "user1@hotelparadise.com", "password": "admin"}'
   ```

2. **Use the returned token to access data**:

```
curl -X GET "http://localhost:8000/reservations/" \
      -H "Authorization: Bearer YOUR_TOKEN_HERE"
   ```

3. **Login with a user from Organization B** and verify you only see data from Organization B.


Alternatively you can also login directly within the database `postgresql://app_user:apppass@localhost:5432/hotel_db`, 
and then try to query:

 - `select * from reservations;` you should see nothing at first (no organization id, everything filtered out)

 - `SET app.current_organization_id = 1;` 

 - `select * from reservations;` now you'll see all reservations from tenant/organization `1`

 - and then you can `SET` to other org IDs to test.

If you log in using the admin/owner `postgres:admin` user, RLS won't be applied.

## RLS workings

1. **Authentication**: When users login, their `organization_id` is embedded in the JWT token
   - check [app/core/auth.py](app/core/auth.py)

2. **Session Context**: On each request, the middleware sets `app.current_organization_id` in the PostgreSQL session
   - see [`get_current_user` app/core/auth.py](app/core/auth.py)

3. **RLS Policies**: PostgreSQL automatically filters all queries using the RLS policies:
   ```sql
   CREATE POLICY table_organization_policy ON table_name
       FOR ALL TO PUBLIC
       USING (organization_id = current_user_organization_id());
   ```
      - see end of [migrate.py](migrate.py)


## Database Schema

The system includes these main entities:
- **Organizations**: Top-level tenant isolation
- **Users**: Belong to one organization
- **Reservations**: Hotel reservations
- **Guests**: Guest information
- **Food & Beverage Orders**: Restaurant orders
- **Program Activities**: Hotel activities and bookings
- **Spaces**: Hotel rooms and facilities
- **Rates**: Pricing information
- **Inventory**: Stock management
- **Department Activity Logs**: Operational logs

All entities (**except organizations and users**) have RLS policies for tenant isolation.
