/**
 * Format an error caught from an Axios call into a single readable string.
 *
 * Handles three response shapes:
 *   1. Pydantic 422 — `detail` is an Array<{loc, msg, type}>.
 *      We join each msg with the dotted field path so the user sees
 *      "password: Password must be at least 12 characters" instead of
 *      a blank box (which is what happened when React tried to render
 *      the raw array as a child).
 *   2. FastAPI HTTPException — `detail` is a string.
 *   3. Network errors / no response — fall back to err.message or a
 *      generic fallback.
 *
 * Always returns a string, never an array or object — safe to render
 * directly inside JSX.
 */
export function formatApiError(err, fallback = 'Request failed.') {
  const data = err?.response?.data;

  if (data && Array.isArray(data.detail)) {
    return data.detail
      .map((d) => {
        // d.loc is like ["body", "password"] — show just the field
        const field = Array.isArray(d.loc) && d.loc.length > 1 ? d.loc.slice(1).join('.') : null;
        const msg = d.msg || JSON.stringify(d);
        // Strip the leading "Value error, " that pydantic prepends to
        // ValueError messages from custom validators.
        const cleaned = msg.replace(/^Value error,\s*/, '');
        return field ? `${field}: ${cleaned}` : cleaned;
      })
      .join(' \u2022 ');
  }

  if (data && typeof data.detail === 'string') {
    return data.detail;
  }

  if (data && typeof data === 'string') {
    return data;
  }

  return err?.message || fallback;
}
