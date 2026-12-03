import NextAuth from "next-auth";
import CredentialsProvider from "next-auth/providers/credentials";

export const authOptions = {
  providers: [
    CredentialsProvider({
      name: "PreviousJS Account",
      credentials: {
        username: { label: "Username", type: "text" },
        password: { label: "Password", type: "password" }
      },
      async authorize(credentials) {
        const expectedPassword = process.env.ADMIN_SECRET ?? "MyNameIsJeremyAndILovePancakes";
        if (credentials?.username === "jeremy" && credentials?.password === expectedPassword) {
          return { id: "1", name: "Jeremy", username: "jeremy" };
        }
        return null;
      }
    })
  ],
  session: { strategy: "jwt" },
  secret: process.env.NEXTAUTH_SECRET,
  pages: { signIn: "/signin" }
};

export default NextAuth(authOptions);
