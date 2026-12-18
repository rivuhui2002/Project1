
from app import app, db, User
from sqlalchemy import text


with app.app_context():

    print("\n========== FOODBRIDGE DATABASE MIGRATION ==========\n")

    # STEP 1: Check existing database columns

    with db.engine.begin() as connection:

        columns = [
            row[1]
            for row in connection.exec_driver_sql(
                "PRAGMA table_info(donation)"
            ).fetchall()
        ]

        if not columns:
            raise RuntimeError("Donation table was not found.")

        # STEP 2: Add donor_id if missing

        if "donor_id" not in columns:

            connection.exec_driver_sql("""
                ALTER TABLE donation
                ADD COLUMN donor_id INTEGER REFERENCES user(id)
            """)

            print("Added donor_id column.")

        else:
            print("donor_id column already exists.")

        # STEP 3: Add claimed_by_id if missing

        if "claimed_by_id" not in columns:

            connection.exec_driver_sql("""
                ALTER TABLE donation
                ADD COLUMN claimed_by_id INTEGER REFERENCES user(id)
            """)

            print("Added claimed_by_id column.")

        else:
            print("claimed_by_id column already exists.")

        # STEP 4: Match existing donors using unique names

        connection.exec_driver_sql("""
            UPDATE donation
            SET donor_id = (
                SELECT MIN(u.id)
                FROM user u
                WHERE u.name = donation.donor_name
                AND u.role = 'donor'
            )
            WHERE donor_id IS NULL
            AND (
                SELECT COUNT(*)
                FROM user u
                WHERE u.name = donation.donor_name
                AND u.role = 'donor'
            ) = 1
        """)

        # STEP 5: Match existing NGOs using unique names

        connection.exec_driver_sql("""
            UPDATE donation
            SET claimed_by_id = (
                SELECT MIN(u.id)
                FROM user u
                WHERE u.name = donation.claimed_by
                AND u.role = 'ngo'
            )
            WHERE claimed_by_id IS NULL
            AND claimed_by IS NOT NULL
            AND (
                SELECT COUNT(*)
                FROM user u
                WHERE u.name = donation.claimed_by
                AND u.role = 'ngo'
            ) = 1
        """)

    print("\nDatabase migration completed!")


    # STEP 6: Display all registered users

    print("\n========== REGISTERED USERS ==========\n")

    users = User.query.order_by(User.id).all()

    for user in users:

        print(
            "ID:", user.id,
            "| Name:", user.name,
            "| Email:", user.email,
            "| Role:", user.role
        )


    # STEP 7: Display unmatched donations

    print("\n========== UNMATCHED DONATIONS ==========\n")

    unmatched = db.session.execute(text("""
        SELECT id, donor_name, claimed_by, status,
               donor_id, claimed_by_id
        FROM donation
        WHERE donor_id IS NULL
        OR (
            claimed_by IS NOT NULL
            AND claimed_by_id IS NULL
        )
    """)).fetchall()

    if unmatched:

        for donation in unmatched:
            print(donation)

    else:
        print("All donations successfully matched!")


    # STEP 8: Display migration summary

    total = Donation_count = db.session.execute(
        text("SELECT COUNT(*) FROM donation")
    ).scalar()

    unmatched_donors = db.session.execute(text("""
        SELECT COUNT(*)
        FROM donation
        WHERE donor_id IS NULL
    """)).scalar()

    unmatched_ngos = db.session.execute(text("""
        SELECT COUNT(*)
        FROM donation
        WHERE claimed_by IS NOT NULL
        AND claimed_by_id IS NULL
    """)).scalar()

    print("\n========== MIGRATION SUMMARY ==========")

    print("Total donations:", total)
    print("Unmatched donors:", unmatched_donors)
    print("Unmatched NGOs:", unmatched_ngos)

    print("\n========== END ==========")
from sqlalchemy import text

with app.app_context():
    with db.engine.begin() as connection:
        connection.execute(
            text("""
                UPDATE donation
                SET donor_id = 2,
                    claimed_by_id = 1
                WHERE id = 1
            """)
        )

    print("Donation ID 1 linked successfully!")