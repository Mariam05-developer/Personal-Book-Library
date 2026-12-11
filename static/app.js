// Note: user input is added with textContent (not innerHTML) so that
// nobody can inject HTML into the page.

const filterForm = document.getElementById("filters");
const bookForm = document.getElementById("book-form");
const dialog = document.getElementById("book-dialog");
const bookList = document.getElementById("books");
const message = document.getElementById("message");

const FIELDS = ["title", "author", "genre", "year", "status", "rating", "review"];

let editingId = null; // null means we are adding a new book

// Calls the API and returns the JSON response
async function api(url, method = "GET", data = null) {
  const options = { method };
  if (data) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(data);
  }

  const response = await fetch(url, options);
  if (!response.ok) {
    throw new Error(`Request failed (status ${response.status})`);
  }
  if (response.status === 204) {
    return null; // delete has no response body
  }
  return response.json();
}

async function loadBooks() {
  const params = new URLSearchParams(new FormData(filterForm));
  const books = await api(`/api/books?${params}`);

  bookList.replaceChildren();
  for (const book of books) {
    bookList.appendChild(createCard(book));
  }
  message.textContent = books.length === 0 ? "No books found." : "";
}

async function loadStats() {
  const stats = await api("/api/stats");
  for (const key in stats) {
    document.getElementById(`stat-${key}`).textContent = stats[key] ?? "-";
  }
}

async function loadGenres() {
  const genres = await api("/api/genres");
  const select = filterForm.elements.genre;
  const selected = select.value;

  select.replaceChildren(new Option("All genres", ""));
  for (const genre of genres) {
    select.add(new Option(genre));
  }
  select.value = genres.includes(selected) ? selected : "";
}

// Reloads everything after a book is added, changed or deleted
async function refresh() {
  await loadGenres();
  await loadStats();
  await loadBooks();
}

function createCard(book) {
  const template = document.getElementById("book-template");
  const card = template.content.firstElementChild.cloneNode(true);

  card.querySelector("h3").textContent = book.title;
  card.querySelector(".author").textContent = book.author;
  card.querySelector(".details").textContent = [book.genre, book.year].filter(Boolean).join(", ");
  card.querySelector(".review").textContent = book.review;
  card.querySelector(".rating").textContent = book.rating
    ? "★".repeat(book.rating) + "☆".repeat(5 - book.rating)
    : "Not rated";

  const status = card.querySelector(".status");
  status.value = book.status;
  status.addEventListener("change", async () => {
    await api(`/api/books/${book.id}`, "PUT", { ...book, status: status.value });
    refresh();
  });

  card.querySelector(".edit").addEventListener("click", () => openForm(book));
  card.querySelector(".delete").addEventListener("click", () => deleteBook(book));
  return card;
}

function openForm(book) {
  bookForm.reset();
  document.getElementById("form-error").textContent = "";

  if (book) {
    editingId = book.id;
    for (const field of FIELDS) {
      bookForm.elements[field].value = book[field] ?? "";
    }
  } else {
    editingId = null;
  }

  document.getElementById("dialog-title").textContent = book ? "Edit book" : "Add book";
  dialog.showModal();
}

async function saveBook(event) {
  event.preventDefault(); // stop the page from reloading

  const book = Object.fromEntries(new FormData(bookForm));
  // empty inputs are sent as null instead of ""
  book.year = book.year || null;
  book.rating = book.rating || null;

  try {
    if (editingId === null) {
      await api("/api/books", "POST", book);
    } else {
      await api(`/api/books/${editingId}`, "PUT", book);
    }
    dialog.close();
    refresh();
  } catch (error) {
    document.getElementById("form-error").textContent = "Could not save. Check your inputs.";
  }
}

async function deleteBook(book) {
  if (confirm(`Delete "${book.title}"?`)) {
    await api(`/api/books/${book.id}`, "DELETE");
    refresh();
  }
}

// Wait until the user stops typing before searching
let searchTimer;
filterForm.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadBooks, 300);
});
filterForm.addEventListener("submit", (event) => event.preventDefault());

bookForm.addEventListener("submit", saveBook);
document.getElementById("add-button").addEventListener("click", () => openForm(null));
document.getElementById("cancel-button").addEventListener("click", () => dialog.close());

refresh();
