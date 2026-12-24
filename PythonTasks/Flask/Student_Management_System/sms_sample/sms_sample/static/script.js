const API = "http://127.0.0.1:8000/students";
const FIELDS = ["id", "name", "email", "course", "age"];

const $ = (id) => document.getElementById(id);
let students = [];
let editingId = null;

function showMessage(text, isError = false) {
  $("message").textContent = text;
  $("message").className = isError ? "error" : "success";
}

async function request(url, options = {}) {
  let response;
  try {
    response = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
  } catch {
    throw new Error("Cannot reach the API. Is server.py running on port 8000?");
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = Array.isArray(body.detail)
      ? body.detail.map((e) => `${e.loc.at(-1)}: ${e.msg}`).join(", ")
      : body.detail;
    throw new Error(detail || "Request failed");
  }
  return body;
}

function render() {
  const term = $("search").value.trim().toLowerCase();
  const visible = students.filter((s) =>
    [s.name, s.email, s.course].some((v) => v.toLowerCase().includes(term))
  );

  $("count").textContent = visible.length;
  $("student-rows").replaceChildren(
    ...visible.map((student) => {
      const row = document.createElement("tr");
      // textContent keeps user input from being run as HTML
      FIELDS.forEach((f) => (row.insertCell().textContent = student[f]));

      const actions = row.insertCell();
      actions.append(
        button("Edit", "secondary", () => startEdit(student)),
        button("Delete", "danger", () => remove(student))
      );
      return row;
    })
  );
}

function button(label, className, onClick) {
  const el = document.createElement("button");
  el.textContent = label;
  el.className = className;
  el.addEventListener("click", onClick);
  return el;
}

async function load() {
  try {
    students = (await request(API)).data;
    render();
  } catch (err) {
    showMessage(err.message, true);
  }
}

function startEdit(student) {
  editingId = student.id;
  FIELDS.forEach((f) => ($(f).value = student[f]));
  $("id").disabled = true;
  $("form-title").textContent = "Edit student";
  $("submit-btn").textContent = "Save changes";
  $("cancel-btn").hidden = false;
  $("name").focus();
}

function resetForm() {
  editingId = null;
  $("student-form").reset();
  $("id").disabled = false;
  $("form-title").textContent = "Add student";
  $("submit-btn").textContent = "Add student";
  $("cancel-btn").hidden = true;
}

async function remove(student) {
  if (!confirm(`Delete ${student.name}?`)) return;
  try {
    await request(`${API}/${student.id}`, { method: "DELETE" });
    if (editingId === student.id) resetForm();
    showMessage("Student deleted");
    await load();
  } catch (err) {
    showMessage(err.message, true);
  }
}

$("student-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const student = {
    id: Number($("id").value),
    name: $("name").value,
    email: $("email").value,
    course: $("course").value,
    age: Number($("age").value),
  };
  const isEdit = editingId !== null;

  try {
    await request(isEdit ? `${API}/${editingId}` : API, {
      method: isEdit ? "PUT" : "POST",
      body: JSON.stringify(student),
    });
    resetForm();
    showMessage(isEdit ? "Student updated" : "Student added");
    await load();
  } catch (err) {
    showMessage(err.message, true);
  }
});

$("cancel-btn").addEventListener("click", resetForm);
$("search").addEventListener("input", render);
load();
