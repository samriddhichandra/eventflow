from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import Event


_CITY_OFFSET = timezone(timedelta(hours=5, minutes=30))
def _event(
    *,
    title: str,
    description: str,
    venue: str,
    city: str,
    category: str,
    month: int,
    day: int,
    hour: int,
    minute: int,
    price: str,
    seats: int,
) -> dict[str, object]:
    return {
        "title": title,
        "description": description,
        "venue": f"{venue}, {city}",
        "category": category,
        "starts_at": datetime(2027, month, day, hour, minute, tzinfo=_CITY_OFFSET),
        "ticket_price": Decimal(price),
        "total_seats": seats,
    }


SAMPLE_EVENTS = (
    _event(
        title="India Applied AI Summit 2027",
        description="A practical summit for product teams, researchers, and founders exploring reliable generative AI. Hear case studies on evaluation, responsible deployment, and multimodal systems, then join curated roundtables with practitioners.",
        venue="Bangalore International Exhibition Centre",
        city="Bengaluru",
        category="Technology",
        month=3,
        day=14,
        hour=9,
        minute=0,
        price="3499.00",
        seats=850,
    ),
    _event(
        title="Build Bengaluru: 24-Hour Civic Tech Hackathon",
        description="Bring a team or meet one on site for a focused build sprint around urban mobility, climate resilience, and public services. Includes mentor clinics, meals, demo time, and prizes judged by local engineers and civic leaders.",
        venue="The Hub, Church Street",
        city="Bengaluru",
        category="Technology",
        month=4,
        day=10,
        hour=18,
        minute=0,
        price="499.00",
        seats=180,
    ),
    _event(
        title="Deccan Developer Conference",
        description="A full day of engineering talks on cloud-native architecture, developer experience, security, and modern data platforms. The schedule includes hands-on sessions, open-source maintainer conversations, and an evening community mixer.",
        venue="Hyderabad International Convention Centre",
        city="Hyderabad",
        category="Technology",
        month=5,
        day=22,
        hour=9,
        minute=30,
        price="2499.00",
        seats=700,
    ),
    _event(
        title="Monsoon Indie Fields Festival",
        description="An open-air celebration of independent Indian music with emerging bands, intimate acoustic sets, local food stalls, and a sunset headliner. Gates open early for a relaxed afternoon on the lawns; the programme runs rain or shine.",
        venue="Nesco Open Grounds, Goregaon",
        city="Mumbai",
        category="Music",
        month=6,
        day=9,
        hour=16,
        minute=0,
        price="1899.00",
        seats=1000,
    ),
    _event(
        title="Blue Note Live: An Evening of Modern Jazz",
        description="Settle in for a candlelit night of contemporary jazz led by a celebrated quintet, with original compositions and fresh takes on standards. Doors open an hour before the performance, with table seating available throughout the hall.",
        venue="Kamani Auditorium, Mandi House",
        city="Delhi",
        category="Music",
        month=3,
        day=24,
        hour=19,
        minute=30,
        price="1299.00",
        seats=420,
    ),
    _event(
        title="Pulse City: Electronic Nights",
        description="A high-energy indoor electronic music showcase featuring three touring DJs and a locally curated opening set. Expect immersive production, accessible chill-out areas, and a late-night set designed for dance music fans.",
        venue="Phoenix Marketcity Live Arena, Velachery",
        city="Chennai",
        category="Music",
        month=5,
        day=21,
        hour=20,
        minute=0,
        price="2799.00",
        seats=900,
    ),
    _event(
        title="Mumbai Founders & Makers Exchange",
        description="A welcoming evening for early-stage founders, independent makers, and operators to share lessons and find collaborators. Short founder stories are followed by guided introductions, open networking, and refreshments from local businesses.",
        venue="Jio World Convention Centre, BKC",
        city="Mumbai",
        category="Business",
        month=3,
        day=27,
        hour=17,
        minute=30,
        price="799.00",
        seats=260,
    ),
    _event(
        title="India Entrepreneurship & Growth Forum",
        description="A practical forum for business owners and aspiring entrepreneurs focused on customer discovery, sustainable finance, hiring, and expansion. Expert panels pair candid founder experiences with actionable workshops and peer discussion.",
        venue="Pune International Exhibition and Convention Centre",
        city="Pune",
        category="Business",
        month=6,
        day=8,
        hour=9,
        minute=0,
        price="3299.00",
        seats=600,
    ),
    _event(
        title="Frames of the City: Contemporary Photography",
        description="A carefully curated exhibition documenting everyday life across India's changing cities. Meet exhibiting photographers during the opening weekend and explore artist notes, archival prints, and a quiet reading corner inside the gallery.",
        venue="National Gallery of Modern Art, Jaipur House",
        city="Delhi",
        category="Art",
        month=4,
        day=25,
        hour=11,
        minute=0,
        price="299.00",
        seats=140,
    ),
    _event(
        title="Colour & Clay: A Hands-On Creative Workshop",
        description="Spend a relaxed afternoon experimenting with mixed media, hand-built clay forms, and colour. A working artist guides small groups through approachable techniques; all materials are supplied and every participant takes home a finished piece.",
        venue="Kalakshetra Foundation Studio, Thiruvanmiyur",
        city="Chennai",
        category="Art",
        month=5,
        day=9,
        hour=14,
        minute=0,
        price="1199.00",
        seats=50,
    ),
    _event(
        title="Bengaluru Green Miles Half Marathon",
        description="A professionally timed city run with 5K, 10K, and half-marathon waves, clear course support, hydration stations, and a finisher medal. Proceeds support neighbourhood tree-planting and accessible running programmes.",
        venue="Kanteerava Stadium, Cubbon Road",
        city="Bengaluru",
        category="Sports",
        month=5,
        day=3,
        hour=5,
        minute=30,
        price="699.00",
        seats=1000,
    ),
    _event(
        title="Hyderabad Monsoon Football Cup",
        description="A spirited weekend tournament bringing together local amateur clubs for group-stage and knockout matches. Spectators can enjoy family seating, community food counters, and a lively final under the stadium lights.",
        venue="Gachibowli Stadium",
        city="Hyderabad",
        category="Sports",
        month=6,
        day=5,
        hour=16,
        minute=0,
        price="399.00",
        seats=950,
    ),
    _event(
        title="Data Science in Practice: From Notebook to Product",
        description="A hands-on learning day for analysts and software engineers covering data preparation, model evaluation, and responsible deployment. Bring a laptop for guided exercises and leave with a small end-to-end project and a practical checklist.",
        venue="Pune Knowledge Cluster, Hinjawadi",
        city="Pune",
        category="Education",
        month=6,
        day=20,
        hour=9,
        minute=30,
        price="1599.00",
        seats=120,
    ),
    _event(
        title="Career Compass: Skills, Portfolios & Interviews",
        description="A supportive seminar for students and professionals planning their next career step. Hiring managers and mentors cover portfolio storytelling, interview practice, career pivots, and building a sustainable learning plan.",
        venue="India Habitat Centre, Lodhi Road",
        city="Delhi",
        category="Education",
        month=3,
        day=15,
        hour=10,
        minute=0,
        price="199.00",
        seats=300,
    ),
    _event(
        title="Streetside Stories: Indian Street Food Festival",
        description="Taste regional street-food favourites from carefully selected independent vendors, with live demonstrations, vegetarian and vegan options, and family-friendly seating. One ticket includes entry; dishes are purchased directly from vendors.",
        venue="Dharamshala Grounds, Mahalaxmi",
        city="Mumbai",
        category="Food",
        month=4,
        day=2,
        hour=12,
        minute=0,
        price="499.00",
        seats=1000,
    ),
)


def seed_sample_events(session: Session) -> tuple[int, int]:
    """Add missing sample records without changing existing events or bookings."""
    created = 0
    skipped = 0
    try:
        for event_data in SAMPLE_EVENTS:
            existing = session.scalar(
                select(Event.id).where(Event.title == event_data["title"])
            )
            if existing is not None:
                skipped += 1
                continue
            session.add(
                Event(
                    **event_data,
                    available_seats=event_data["total_seats"],
                )
            )
            created += 1
        session.commit()
    except Exception:
        session.rollback()
        raise
    return created, skipped
