import os
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from models import SessionLocal, init_db, User, Book, Order

# Load .env (PORT, SERVICE_NAME, DATABASE_URL, etc.)
load_dotenv()

# Serve files directly from the repo root
# - admin.html will be rendered as the home page
# - style.css and app.js are served at /style.css and /app.js
app = Flask(__name__, template_folder=".", static_folder=".", static_url_path="")

CORS(app)
init_db()


# -------------------- UI --------------------
@app.get("/")
def home():
    return send_file(os.path.join(os.path.dirname(__file__), "admin.html"))


# -------------------- HEALTH --------------------
@app.get("/health")
def health():
    service_name = os.getenv("SERVICE_NAME", "Book App")
    return jsonify(status="ok", service=service_name)


# -------------------- USERS --------------------
@app.post("/users")
def add_user():
    data = request.get_json(force=True)
    name = data.get("name")
    email = data.get("email")
    if not name or not email:
        return jsonify(error="Name and email required"), 400

    db = SessionLocal()
    try:
        u = User(name=name, email=email)
        db.add(u)
        db.commit()
        db.refresh(u)
        return jsonify(id=u.id, name=u.name, email=u.email), 201
    except Exception as e:
        db.rollback()
        return jsonify(error=str(e)), 400
    finally:
        db.close()


@app.get("/users")
def list_users():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        out = [{"id": u.id, "name": u.name, "email": u.email} for u in users]
        return jsonify(out)
    finally:
        db.close()


# -------------------- BOOKS --------------------
@app.get("/books")
def list_books():
    db = SessionLocal()
    try:
        books = db.query(Book).all()
        out = [
            {
                "id": b.id,
                "title": b.title,
                "author": b.author,
                "price": f"{b.price_cents/100:.2f}",
            }
            for b in books
        ]
        return jsonify(out)
    finally:
        db.close()


@app.post("/books")
def add_book():
    data = request.get_json(force=True)
    title = data.get("title")
    author = data.get("author")
    price_cents = data.get("price_cents")

    if not title or not author or not isinstance(price_cents, int):
        return jsonify(error="title, author, and integer price_cents required"), 400

    db = SessionLocal()
    try:
        b = Book(title=title, author=author, price_cents=price_cents)
        db.add(b)
        db.commit()
        db.refresh(b)
        return (
            jsonify(
                id=b.id,
                title=b.title,
                author=b.author,
                price_cents=b.price_cents,
            ),
            201,
        )
    except Exception as e:
        db.rollback()
        return jsonify(error=str(e)), 400
    finally:
        db.close()


# -------------------- ORDERS --------------------
@app.post("/orders")
def create_order():
    data = request.get_json(force=True)
    user_id = data.get("user_id")
    book_id = data.get("book_id")
    quantity = int(data.get("quantity", 1) or 1)

    if not user_id or not book_id:
        return jsonify(error="user_id and book_id required"), 400

    db = SessionLocal()
    try:
        u = db.query(User).filter_by(id=user_id).first()
        b = db.query(Book).filter_by(id=book_id).first()
        if not u:
            return jsonify(error="User not found"), 404
        if not b:
            return jsonify(error="Book not found"), 404

        o = Order(user_id=u.id, book_id=b.id, quantity=quantity)
        db.add(o)
        db.commit()
        db.refresh(o)

        return (
            jsonify(
                id=o.id,
                user=u.name,
                book=b.title,
                quantity=o.quantity,
                total=f"{(b.price_cents * o.quantity) / 100:.2f}",
            ),
            201,
        )
    except Exception as e:
        db.rollback()
        return jsonify(error=str(e)), 400
    finally:
        db.close()


@app.get("/orders")
def list_orders():
    db = SessionLocal()
    try:
        orders = db.query(Order).all()
        out = [
            {
                "id": o.id,
                "user": o.user.name,
                "book": o.book.title,
                "quantity": o.quantity,
                "total": f"{(o.book.price_cents * o.quantity) / 100:.2f}",
                "created_at": o.created_at.isoformat(),
            }
            for o in orders
        ]
        return jsonify(out)
    finally:
        db.close()


# -------------------- MAIN --------------------
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
