// Local development hook. In production, replace this with a token acquired by MSAL.
export function authHeaders(): Record<string, string> {
  const token = import.meta.env.VITE_ENTRA_ACCESS_TOKEN as string | undefined;
  return token ? { Authorization: `Bearer ${token}` } : {};
}
