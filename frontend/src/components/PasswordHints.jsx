import React from 'react';

/**
 * Real-time password policy checker.
 *
 * Mirrors the backend rules in `app/routes/auth.py:RegisterRequest`:
 *   - 12-128 characters
 *   - at least 3 of 4 categories: lowercase, uppercase, digit, symbol
 *
 * Renders a tiny ✓ / ✗ checklist under the password input so the user
 * sees immediately why their password is being rejected.
 */
export function checkPassword(pw) {
  const lengthOk = pw.length >= 12 && pw.length <= 128;
  const hasLower = /[a-z]/.test(pw);
  const hasUpper = /[A-Z]/.test(pw);
  const hasDigit = /[0-9]/.test(pw);
  const hasSymbol = /[^a-zA-Z0-9]/.test(pw);
  const categories = [hasLower, hasUpper, hasDigit, hasSymbol].filter(Boolean).length;
  const categoriesOk = categories >= 3;
  return {
    lengthOk,
    hasLower,
    hasUpper,
    hasDigit,
    hasSymbol,
    categoriesOk,
    categories,
    valid: lengthOk && categoriesOk,
  };
}

export default function PasswordHints({ password }) {
  if (!password) return null;
  const r = checkPassword(password);

  const Item = ({ ok, label }) => (
    <li className={`flex items-center gap-1.5 ${ok ? 'text-neon-green' : 'text-gray-500'}`}>
      <span className="font-mono">{ok ? '\u2713' : '\u00b7'}</span>
      <span>{label}</span>
    </li>
  );

  return (
    <ul className="mt-2 text-xs space-y-0.5 font-mono">
      <Item ok={r.lengthOk} label="12\u2013128 characters" />
      <Item ok={r.categoriesOk} label={`Mix at least 3 of: lowercase / uppercase / digit / symbol (have ${r.categories})`} />
    </ul>
  );
}
