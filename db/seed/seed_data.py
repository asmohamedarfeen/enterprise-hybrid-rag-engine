"""
Database initialization and seed script with full RBAC accounts for all tenants.
"""
from backend.core.database import Base, engine, SessionLocal
from backend.core.security import hash_password
from backend.tenants.models.tenant import Tenant
from backend.auth.models.user import User


def seed_database():
    """
    Creates tables and seeds default tenants and users across all roles.
    """
    print("Creating all database tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # 1. Tenants
        acme = db.query(Tenant).filter(Tenant.slug == "acme").first()
        if not acme:
            acme = Tenant(
                id="tenant-acme-uuid-001",
                name="Acme Corporation",
                slug="acme"
            )
            db.add(acme)

        globex = db.query(Tenant).filter(Tenant.slug == "globex").first()
        if not globex:
            globex = Tenant(
                id="tenant-globex-uuid-002",
                name="Globex Industries",
                slug="globex"
            )
            db.add(globex)

        db.commit()

        # 2. Complete matrix of users across roles for both tenants
        test_users = [
            # Acme Corp
            ("admin@acme.com", "Acme Admin", "admin", "tenant-acme-uuid-001"),
            ("engineering@acme.com", "Acme Lead Engineer", "engineering", "tenant-acme-uuid-001"),
            ("eng@acme.com", "Acme Lead Engineer", "engineering", "tenant-acme-uuid-001"),
            ("finance@acme.com", "Acme CFO", "finance", "tenant-acme-uuid-001"),
            ("hr@acme.com", "Acme HR Director", "hr", "tenant-acme-uuid-001"),

            # Globex Industries
            ("admin@globex.com", "Globex Admin", "admin", "tenant-globex-uuid-002"),
            ("engineering@globex.com", "Globex Lead Engineer", "engineering", "tenant-globex-uuid-002"),
            ("eng@globex.com", "Globex Lead Engineer", "engineering", "tenant-globex-uuid-002"),
            ("finance@globex.com", "Globex CFO", "finance", "tenant-globex-uuid-002"),
            ("hr@globex.com", "Globex HR Director", "hr", "tenant-globex-uuid-002"),
        ]

        default_pw_hash = hash_password("Password123!")

        for email, full_name, role, tenant_id in test_users:
            existing = db.query(User).filter(User.email == email).first()
            if not existing:
                user = User(
                    email=email,
                    full_name=full_name,
                    role=role,
                    tenant_id=tenant_id,
                    hashed_password=default_pw_hash,
                    is_active=True
                )
                db.add(user)

        db.commit()
        print("Database seeded successfully with all tenant RBAC users.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
