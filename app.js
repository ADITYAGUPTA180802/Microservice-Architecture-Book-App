const API = ""; // same origin (Flask serves both UI and API)

const $ = (sel) => document.querySelector(sel);
const usersBody  = $("#usersBody");
const booksBody  = $("#booksBody");
const ordersBody = $("#ordersBody");
const healthBadge = $("#healthBadge");

async function getJSON(path, opts = {}) {
  const r = await fetch(`${API}${path}`, { ...opts, headers: { "Content-Type": "application/json", ...(opts.headers||{}) }});
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

async function refreshHealth() {
  try {
    const d = await getJSON("/health");
    healthBadge.textContent = `${d.service} • ${d.status}`;
    healthBadge.className = "badge bg-success";
  } catch {
    healthBadge.textContent = "Down";
    healthBadge.className = "badge bg-danger";
  }
}

async function loadUsers() {
  const data = await getJSON("/users");
  usersBody.innerHTML = data.map(u => `
    <tr><td>${u.id}</td><td>${u.name}</td><td>${u.email}</td></tr>
  `).join("");
}

async function loadBooks() {
  const data = await getJSON("/books");
  booksBody.innerHTML = data.map(b => `
    <tr><td>${b.id}</td><td>${b.title}</td><td>${b.author}</td><td>${b.price}</td></tr>
  `).join("");
}

async function loadOrders() {
  const data = await getJSON("/orders");
  ordersBody.innerHTML = data.map(o => `
    <tr>
      <td>${o.id}</td><td>${o.user}</td><td>${o.book}</td>
      <td>${o.quantity}</td><td>${o.total}</td><td>${o.created_at}</td>
    </tr>
  `).join("");
}

function handleForms() {
  // Add User
  $("#userForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await getJSON("/users", { method: "POST", body: JSON.stringify({ name: fd.get("name"), email: fd.get("email") }) });
    e.target.reset();
    loadUsers();
  });

  // Add Book
  $("#bookForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await getJSON("/books", { method: "POST", body: JSON.stringify({
      title: fd.get("title"),
      author: fd.get("author"),
      price_cents: Number(fd.get("price_cents"))
    })});
    e.target.reset();
    loadBooks();
  });

  // Create Order
  $("#orderForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await getJSON("/orders", { method: "POST", body: JSON.stringify({
      user_id: Number(fd.get("user_id")),
      book_id: Number(fd.get("book_id")),
      quantity: Number(fd.get("quantity") || 1)
    })});
    e.target.reset();
    loadOrders();
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  handleForms();
  await refreshHealth();
  await Promise.all([loadUsers(), loadBooks(), loadOrders()]);
});
