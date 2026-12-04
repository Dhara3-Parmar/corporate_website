"use strict";

const form = document.getElementById("contact-form");

if (form) {
  const fields = form.querySelectorAll("input[required], textarea[required]");
  const message = document.getElementById("message");
  const counter = document.getElementById("char-count");

  const updateCount = () => { counter.textContent = message.value.length; };
  message.addEventListener("input", updateCount);
  updateCount();

  // Same length rules as the server, ignoring spaces at the start and end.
  const check = (field) => {
    const value = field.value.trim();
    let ok = value.length >= field.minLength && value.length <= field.maxLength;
    if (field.type === "email") {
      ok = ok && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value);
    }
    field.classList.toggle("is-invalid", !ok);
    return ok;
  };

  fields.forEach((field) => field.addEventListener("input", () => {
    if (field.classList.contains("is-invalid")) check(field);
  }));

  form.addEventListener("submit", (event) => {
    const invalid = Array.from(fields).filter((field) => !check(field));
    if (invalid.length) {
      event.preventDefault();
      invalid[0].focus();
    }
  });
}
