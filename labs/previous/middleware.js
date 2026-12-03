// Protected routes intentionally rely on NextAuth middleware.
// Next.js 15.2.2 is pinned to reproduce CVE-2025-29927.
export { default } from "next-auth/middleware";

export const config = {
  matcher: ["/docs/:path*", "/api/download"]
};
