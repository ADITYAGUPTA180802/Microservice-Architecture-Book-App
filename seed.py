from models import SessionLocal, init_db, User, Book
init_db()
with SessionLocal() as db:
    def up_user(name,email):
        u = db.query(User).filter_by(email=email).first()
        if not u: db.add(User(name=name, email=email))
    def up_book(t,a,pc):
        b = db.query(Book).filter_by(title=t, author=a).first()
        if not b: db.add(Book(title=t, author=a, price_cents=pc))
    up_user("Aditya","aditya123@example.com")
    up_user("roshan","roshan2356@example.com")
    up_user("arya","arya2605@example.com")
    up_user("shiva","shiva2467@example.com")
    up_book("Clean Code","Robert C. Martin",2999)
    up_book("Python Crash Course","Eric Matthes",2499)
    up_book("Atomic Habits","James Clear",1799)
    db.commit()
print("? Seeded (idempotent)")
