// Small key/value store that never throws. Private browsing, blocked cookies or a full
// quota fall back to memory, so the app still works for the current visit.
function defaultBacking() {
  try {
    return globalThis.localStorage;
  } catch {
    return undefined;
  }
}

export function safeStorage(backing = defaultBacking()) {
  const memory = new Map();
  return {
    get(key) {
      if (memory.has(key)) return memory.get(key);
      try {
        return backing?.getItem(key) ?? null;
      } catch {
        return null;
      }
    },
    set(key, value) {
      const text = String(value);
      try {
        if (!backing) throw new Error("no storage");
        backing.setItem(key, text);
      } catch {
        memory.set(key, text);
      }
    },
  };
}
