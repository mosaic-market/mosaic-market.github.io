// A form with data-whole treats an error as one about all its fields, such as wrong sign-in
// details. In any other form an error belongs to one field.

/** Shows a message in an error box. */
export function showError(box, message) {
  (box.querySelector("span") || box).textContent = message;
  box.hidden = false;
}

/** Shows a form's error and marks the wrong field, or every field of a whole form. */
export function fail(form, message, field) {
  const wrong = "whole" in form.dataset ? form.querySelectorAll("input") : [field].filter(Boolean);
  for (const input of wrong) input.setAttribute("aria-invalid", "true");
  showError(form.querySelector("[data-error]"), message);
}

/** Closes the error box a button sits in. */
export function dismissError(button) {
  button.closest("[data-error]").hidden = true;
  if ("whole" in button.form.dataset) unmark(button.form);
}

/** Takes the marks off all fields. */
function unmark(form) {
  for (const input of form.querySelectorAll("input")) input.removeAttribute("aria-invalid");
}

/** What was typed, without spaces around it. A password is kept as it is. */
function typedIn(field) {
  return field.type === "password" ? field.value : field.value.trim();
}

/** Points at the first field that must be filled in and is not. */
function askFor(field, form) {
  fail(form, field.dataset.required, field);
  if (!("whole" in form.dataset)) field.focus();
}

/** Hands a complete form to the action it names. An incomplete one shows what is missing. */
export function sendForm(form, actions) {
  const fields = [...form.querySelectorAll("input")];
  const empty = fields.find((field) => field.dataset.required && !typedIn(field));
  if (!("whole" in form.dataset)) unmark(form);
  if (empty) return askFor(empty, form);
  const details = Object.fromEntries(fields.map((field) => [field.name, typedIn(field)]));
  return actions[form.dataset.form](form, details);
}
