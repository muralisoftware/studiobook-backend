import asyncio
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import get_password_hash
from app.models import (
    User, Role, Customer, Staff,
    StudioProfile, StudioResource, BusinessHour,
    ServiceCategory, Service, Package, PackageFeature
)

async def seed_database(db: AsyncSession):
    # 1. Check if owner exists
    result = await db.execute(select(User).where(User.email == "admin@studiobook.com"))
    existing_owner = result.scalars().first()
    if existing_owner:
        return # Already seeded

    # 2. Seed Roles
    roles = [
        Role(name="owner", description="Complete studio business control"),
        Role(name="admin", description="Studio operations & day-to-day management"),
        Role(name="staff", description="Photographer & creative staff"),
        Role(name="customer", description="Registered customer access"),
    ]
    db.add_all(roles)
    await db.flush()

    # 3. Seed Owner Account
    owner_user = User(
        name="Alexandre Laurent (Studio Owner)",
        email="admin@studiobook.com",
        phone="+33 6 12 34 56 78",
        password_hash=get_password_hash("StudioAdmin@2026"),
        role="owner",
        status="active"
    )
    db.add(owner_user)

    # 4. Seed Staff Photographers
    staff_user1 = User(
        name="Lucas Moreau",
        email="photographer1@studiobook.com",
        phone="+33 6 98 76 54 32",
        password_hash=get_password_hash("StaffUser@2026"),
        role="staff",
        status="active"
    )
    db.add(staff_user1)
    await db.flush()

    staff_profile1 = Staff(
        user_id=staff_user1.id,
        employee_code="STAFF-001",
        designation="Lead Editorial Photographer",
        specialization="Fashion & Editorial"
    )
    db.add(staff_profile1)

    # 5. Seed Customer Account
    cust_user = User(
        name="Sarah Jenkins",
        email="customer@studiobook.com",
        phone="+33 7 45 67 89 01",
        password_hash=get_password_hash("Customer@2026"),
        role="customer",
        status="active"
    )
    db.add(cust_user)
    await db.flush()

    cust_profile = Customer(
        user_id=cust_user.id,
        address="45 Rue de Rivoli, Paris",
        notes="Prefers natural daylight setups and black-and-white portraits."
    )
    db.add(cust_profile)

    # 6. Seed Studio Profile
    profile = StudioProfile(
        name="StudioBook – Atelier Photography Paris",
        tagline="100m² High-End Photographic Space with Professional Cyclorama & Broncolor Lighting",
        description="Exclusive private photography studio dedicated to luxury portraits, high-fashion editorials, commercial product shoots, and private client sessions.",
        address="12 Avenue Montaigne, 75008 Paris, France",
        phone="+33 1 42 68 55 00",
        email="contact@studiobook.com",
        currency="₹",
        tax_percent=18,
        advance_percent=30
    )
    db.add(profile)

    # 7. Seed Resources (Studio Rooms)
    main_studio = StudioResource(
        name="Main Studio A (100m² White Cyclorama)",
        description="Spacious continuous infinity cove with overhead lighting grid, private hair & makeup dressing room, client lounge, and sound system.",
        capacity=20,
        hourly_rate=2500.0,
        active=True
    )
    studio_b = StudioResource(
        name="Studio B (Textured Editorial Loft)",
        description="Intimate studio with exposed raw brick walls, large north-facing daylight windows, vintage designer props, and seamless paper backdrops.",
        capacity=10,
        hourly_rate=1800.0,
        active=True
    )
    db.add_all([main_studio, studio_b])
    await db.flush()

    # 8. Seed Business Hours (Monday to Sunday 09:00 - 19:00)
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    hours = [
        BusinessHour(
            weekday=i,
            weekday_name=day,
            opening_time="09:00:00",
            closing_time="19:00:00",
            is_closed=(i == 6) # Sunday closed by default or open on request
        )
        for i, day in enumerate(weekdays)
    ]
    db.add_all(hours)

    # 9. Seed Service Categories & Services
    cat_portrait = ServiceCategory(
        name="Portrait & Personal Branding",
        slug="portrait-personal-branding",
        description="Artistic, cinematic, and professional portraits for executives, artists, and personal brands.",
        icon="UserCheck",
        display_order=1
    )
    cat_fashion = ServiceCategory(
        name="Fashion & Editorial",
        slug="fashion-editorial",
        description="Lookbooks, magazine editorials, model agency portfolios, and campaign campaigns.",
        icon="Sparkles",
        display_order=2
    )
    cat_commercial = ServiceCategory(
        name="Commercial & Product",
        slug="commercial-product",
        description="High-resolution e-commerce catalog, macro jewelry, and brand advertising imagery.",
        icon="Layers",
        display_order=3
    )
    db.add_all([cat_portrait, cat_fashion, cat_commercial])
    await db.flush()

    # Services
    srv_executive = Service(
        category_id=cat_portrait.id,
        name="Executive & Personal Brand Portrait",
        slug="executive-personal-brand-portrait",
        description="Craft a commanding digital presence with magazine-quality studio lighting and bespoke styling.",
        base_price=8000.0
    )
    srv_editorial = Service(
        category_id=cat_fashion.id,
        name="Editorial Lookbook & Campaign",
        slug="editorial-lookbook-campaign",
        description="Complete fashion production on our signature 100m² cyclorama.",
        base_price=25000.0
    )
    db.add_all([srv_executive, srv_editorial])
    await db.flush()

    # 10. Seed Packages
    pkg1 = Package(
        service_id=srv_executive.id,
        name="Executive Signature",
        slug="executive-signature",
        subtitle="Ideal for CEOs, founders, consultants, and artists",
        description="Comprehensive 2-hour studio portrait session with multiple lighting styles and outfit changes.",
        price=8500.0,
        duration_hours=2.0,
        booking_type="hourly",
        edited_photos_count=15,
        raw_photos_included=True,
        popular=False,
        active=True
    )
    pkg2 = Package(
        service_id=srv_executive.id,
        name="Master Personal Brand",
        slug="master-personal-brand",
        subtitle="Our most sought-after full portfolio session",
        description="Half-day deep dive session including professional hair & makeup styling, 4 outfit changes, and digital asset pack.",
        price=18000.0,
        duration_hours=4.0,
        booking_type="half_day",
        edited_photos_count=35,
        raw_photos_included=True,
        popular=True,
        active=True
    )
    pkg3 = Package(
        service_id=srv_editorial.id,
        name="Full-Day Editorial Campaign",
        slug="full-day-editorial-campaign",
        subtitle="Complete production for fashion brands, agencies & designers",
        description="Full access to the 100m² Main Studio cyclorama from 9 AM to 6 PM with dedicated digital tech, lighting assistant, and tethered capture monitor.",
        price=38000.0,
        duration_hours=9.0,
        booking_type="full_day",
        edited_photos_count=75,
        raw_photos_included=True,
        popular=False,
        active=True
    )
    db.add_all([pkg1, pkg2, pkg3])
    await db.flush()

    # Features
    features_pkg1 = [
        PackageFeature(package_id=pkg1.id, feature_text="2-Hour Dedicated Studio Time"),
        PackageFeature(package_id=pkg1.id, feature_text="2 Look / Wardrobe Changes"),
        PackageFeature(package_id=pkg1.id, feature_text="15 Master Retouched High-Res Images"),
        PackageFeature(package_id=pkg1.id, feature_text="Full Digital Raw Archive Delivery"),
        PackageFeature(package_id=pkg1.id, feature_text="Private Cloud Gallery Access with 1-Year Hosting"),
    ]
    features_pkg2 = [
        PackageFeature(package_id=pkg2.id, feature_text="4-Hour Half-Day Studio Session"),
        PackageFeature(package_id=pkg2.id, feature_text="In-House Professional Hair & Makeup Artist"),
        PackageFeature(package_id=pkg2.id, feature_text="4 Distinct Lighting Setups & Backgrounds"),
        PackageFeature(package_id=pkg2.id, feature_text="35 Master Retouched Magazine-Grade Files"),
        PackageFeature(package_id=pkg2.id, feature_text="Express 48-Hour Delivery Preview"),
        PackageFeature(package_id=pkg2.id, feature_text="Commercial Image Licensing Included"),
    ]
    features_pkg3 = [
        PackageFeature(package_id=pkg3.id, feature_text="Full-Day 9 AM–6 PM Studio Access"),
        PackageFeature(package_id=pkg3.id, feature_text="Full 100m² Cyclorama + Studio B Loft Area"),
        PackageFeature(package_id=pkg3.id, feature_text="Dedicated Assistant & Digital Tech On-Set"),
        PackageFeature(package_id=pkg3.id, feature_text="75 Fully Retouched Editorial & Commercial Files"),
        PackageFeature(package_id=pkg3.id, feature_text="Tethered 4K Live-View Client Monitor Station"),
        PackageFeature(package_id=pkg3.id, feature_text="Coffee, Refreshments & Catering Lounge Access"),
    ]
    db.add_all(features_pkg1 + features_pkg2 + features_pkg3)

    await db.commit()
    print(">>> StudioBook Database Seed Completed Successfully!")
