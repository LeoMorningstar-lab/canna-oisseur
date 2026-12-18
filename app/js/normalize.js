// Matching key for a strain name. Must give the same result as key_of() in build/normalize.py.
export function keyOf(text) {
  return String(text ?? "")
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");
}
