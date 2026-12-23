from datetime import datetime

from models import RestaurantTable, Staff, Supplier
from services.table_service import assign_token_if_missing


DEFAULT_TABLE_LAYOUT = [
    (1, "Table 1", 4, "Dining Room"),
    (2, "Table 2", 4, "Dining Room"),
    (3, "Table 3", 4, "Dining Room"),
    (4, "Table 4", 6, "Dining Room"),
    (5, "Table 5", 6, "Dining Room"),
    (6, "Table 6", 2, "Dining Room"),
    (7, "Table 7", 2, "Dining Room"),
    (8, "Table 8", 2, "Dining Room"),
    (9, "Table 9", 4, "Dining Room"),
    (10, "Table 10", 4, "Terrace"),
    (11, "Table 11", 6, "Terrace"),
    (12, "Table 12", 8, "Private Room"),
]


def seed_demo_operations(db):
    changed = False

    if db.query(Supplier).count() == 0:
        db.add_all(
            [
                Supplier(
                    name="Sri Vegetables",
                    contact_person="Manager",
                    phone="9876543210",
                    email="sri@supply.com",
                    category="Vegetable",
                    address="Chennai",
                ),
                Supplier(
                    name="Anand Meat Supply",
                    contact_person="Manager",
                    phone="9876543210",
                    email="anand@supply.com",
                    category="Meat",
                    address="Chennai",
                ),
                Supplier(
                    name="Krishna Dairy",
                    contact_person="Manager",
                    phone="9876543210",
                    email="krishna@supply.com",
                    category="Dairy",
                    address="Chennai",
                ),
            ]
        )
        changed = True

    if db.query(Staff).count() == 0:
        today = datetime.utcnow().date()
        db.add_all(
            [
                Staff(
                    name="Ramesh",
                    role="Head Chef",
                    phone="9000000000",
                    email="ramesh@restaurant.com",
                    shift="Morning",
                    salary=35000,
                    active=True,
                    joined_on=today,
                ),
                Staff(
                    name="Suresh",
                    role="Chef",
                    phone="9000000000",
                    email="suresh@restaurant.com",
                    shift="Evening",
                    salary=25000,
                    active=True,
                    joined_on=today,
                ),
                Staff(
                    name="Lakshmi",
                    role="Waiter",
                    phone="9000000000",
                    email="lakshmi@restaurant.com",
                    shift="Morning",
                    salary=15000,
                    active=True,
                    joined_on=today,
                ),
                Staff(
                    name="Vijay",
                    role="Cashier",
                    phone="9000000000",
                    email="vijay@restaurant.com",
                    shift="Evening",
                    salary=18000,
                    active=True,
                    joined_on=today,
                ),
            ]
        )
        changed = True

    existing_tables = {
        table.table_number: table
        for table in db.query(RestaurantTable).all()
    }

    for number, name, capacity, section in DEFAULT_TABLE_LAYOUT:
        table = existing_tables.get(number)

        if table is None:
            table = RestaurantTable(
                table_number=number,
                table_name=name,
                capacity=capacity,
                section=section,
                is_active=True,
            )
            db.add(table)
            changed = True

        if assign_token_if_missing(db, table):
            changed = True

    if changed:
        db.commit()
