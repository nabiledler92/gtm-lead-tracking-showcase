// GTM Custom JavaScript variable "CJS - Submitted Form Email" (v23).
// Returns the trimmed, lower-cased email from the form that was submitted; feeds User-Provided Data (manual).
function() {
  var f = {{Form Element}};
  if (!f || !f.querySelector) return undefined;
  var i = f.querySelector('input[type="email"]');
  var v = (i && i.value) ? i.value.trim().toLowerCase() : '';
  return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v) ? v : undefined;
}
