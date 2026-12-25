// All data operations go through the FastAPI backend.
const API = "http://localhost:8000/students";
const $ = (id) => document.getElementById(id);
const form = $("form");
let editingId = null;   // null means "adding"
let latest = 0;         // ignores slow, out-of-date search replies
let timer;

async function loadStudents() {
  const ticket = ++latest;
  try {
    const res = await fetch(`${API}?search=${encodeURIComponent($("search").value)}`);
    if (!res.ok) throw new Error();
    const students = await res.json();
    if (ticket !== latest) return;
    render(students);
    $("status").textContent = students.length ? `${students.length} student(s)` : "No students found.";
  } catch {
    $("status").textContent = "Cannot reach the API. Start FastAPI on port 8000.";
  }
}

// textContent keeps typed values from being run as HTML.
function render(students) {
  $("rows").replaceChildren(...students.map((s) => {
    const tr = document.createElement("tr");
    [`${s.first_name} ${s.last_name}`, s.email, s.age, s.gender, s.department, s.class_group, s.languages]
      .forEach((value) => (tr.insertCell().textContent = value));
    const cell = tr.insertCell();
    cell.append(button("Edit", () => openModal(s)), button("Delete", () => removeStudent(s)));
    return tr;
  }));
}

function button(label, onClick) {
  const b = document.createElement("button");
  b.className = "btn ghost";
  b.textContent = label;
  b.onclick = onClick;
  return b;
}

function openModal(student) {
  form.reset();
  $("error").textContent = "";
  editingId = student ? student.id : null;
  $("modalTitle").textContent = student ? "Edit student" : "Add student";
  if (student) {
    for (const [key, value] of Object.entries(student)) {
      if (form.elements[key]) form.elements[key].value = value;
    }
  }
  $("modal").showModal();
}

async function saveStudent(allowSameName = false) {
  const url = (editingId ? `${API}/${editingId}` : API) + `?allow_same_name=${allowSameName}`;
  try {
    const res = await fetch(url, {
      method: editingId ? "PUT" : "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    if (res.ok) {
      $("modal").close();
      return loadStudents();
    }
    const { detail } = await res.json();
    // Same name is fine only if the user confirms it is a different person.
    if (detail.code === "name" && confirm(`${detail.message} Save as a different person with this email?`)) {
      return saveStudent(true);
    }
    $("error").textContent = Array.isArray(detail)
      ? detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join("; ")
      : detail.message || detail;
  } catch {
    $("error").textContent = "Could not save. Check that the API is running.";
  }
}

async function removeStudent(s) {
  if (!confirm(`Delete ${s.first_name} ${s.last_name}?`)) return;
  try {
    const res = await fetch(`${API}/${s.id}`, { method: "DELETE" });
    if (!res.ok) throw new Error();
    loadStudents();
  } catch {
    $("status").textContent = "Could not delete the student.";
  }
}

$("addBtn").onclick = () => openModal();
$("cancelBtn").onclick = () => $("modal").close();
form.onsubmit = (e) => { e.preventDefault(); saveStudent(); };
$("search").oninput = () => { clearTimeout(timer); timer = setTimeout(loadStudents, 300); };
loadStudents();
