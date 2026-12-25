export interface UserProfile {
  id: number;
  email: string;
  firstName: string;
  lastName: string;
  address: string;
  phoneNumber: string;
  twoFactorAuthEnabled: boolean;
}

export interface AuthUser {
  id: number;
  email: string;
  firstName: string;
  lastName: string;
}

export interface AuthSession {
  token: string;
  user: AuthUser;
}

export interface Invoice {
  id: string;
  invoiceNumber: string;
  date: string;
  amount: number;
  status: string;
}

export interface UsageStats {
  period: string;
  dataUsed: number;
  dataLimit: number;
  percentage: number;
}

interface GraphQLResponse<T> {
  data?: T;
  errors?: Array<{ message: string }>;
}

export class GraphQLError extends Error {
  readonly graphQLErrors: Array<{ message: string }>;

  constructor(errors: Array<{ message: string }>) {
    super(errors.map((error) => error.message).join("; "));
    this.name = "GraphQLError";
    this.graphQLErrors = errors;
  }
}

export async function graphql<T>(
  query: string,
  variables: Record<string, unknown> = {},
  token?: string,
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };

  if (token) headers.Authorization = token;

  const response = await fetch("/graphql", {
    method: "POST",
    headers,
    body: JSON.stringify({ query, variables }),
  });

  let payload: GraphQLResponse<T>;
  try {
    payload = (await response.json()) as GraphQLResponse<T>;
  } catch {
    throw new Error(`The server returned an invalid response (${response.status}).`);
  }

  if (!response.ok) {
    throw new Error(`Request failed with HTTP ${response.status}.`);
  }
  if (payload.errors?.length) throw new GraphQLError(payload.errors);
  if (!payload.data) throw new Error("The server returned no data.");
  return payload.data;
}

export async function login(email: string, password: string): Promise<AuthSession> {
  const data = await graphql<{ login: AuthSession }>(
    `mutation Login($email: String!, $password: String!) {
      login(email: $email, password: $password) {
        token
        user { id email firstName lastName }
      }
    }`,
    { email, password },
  );
  return data.login;
}

export async function register(input: {
  email: string;
  password: string;
  firstName: string;
  lastName: string;
}): Promise<AuthSession> {
  const data = await graphql<{ register: AuthSession }>(
    `mutation Register(
      $email: String!
      $password: String!
      $firstName: String!
      $lastName: String!
    ) {
      register(
        email: $email
        password: $password
        firstName: $firstName
        lastName: $lastName
      ) {
        token
        user { id email firstName lastName }
      }
    }`,
    input,
  );
  return data.register;
}

export async function verifyTwoFactor(token: string, otp: string): Promise<AuthSession> {
  const data = await graphql<{ verifyTwoFactor: AuthSession }>(
    `mutation VerifyTwoFactor($token: String!, $otp: String!) {
      verifyTwoFactor(token: $token, otp: $otp) {
        token
        user { id email firstName lastName }
      }
    }`,
    { token, otp },
  );
  return data.verifyTwoFactor;
}

export async function getProfile(userId: number, token: string): Promise<UserProfile> {
  const data = await graphql<{ userProfile: UserProfile }>(
    `query GetUserProfile($userId: Int!) {
      userProfile(userId: $userId) {
        id email firstName lastName address phoneNumber twoFactorAuthEnabled
      }
    }`,
    { userId },
    token,
  );
  return data.userProfile;
}

export async function updateProfile(
  input: Pick<UserProfile, "firstName" | "lastName" | "address" | "phoneNumber" | "twoFactorAuthEnabled">,
  token: string,
): Promise<UserProfile> {
  const data = await graphql<{ updateProfile: UserProfile }>(
    `mutation UpdateProfile($input: ProfileInput!) {
      updateProfile(input: $input) {
        id email firstName lastName address phoneNumber twoFactorAuthEnabled
      }
    }`,
    { input },
    token,
  );
  return data.updateProfile;
}

export async function getInvoices(token: string): Promise<Invoice[]> {
  const data = await graphql<{ invoiceHistory: Invoice[] }>(
    `query InvoiceHistory {
      invoiceHistory { id invoiceNumber date amount status }
    }`,
    {},
    token,
  );
  return data.invoiceHistory;
}

export async function getCurrentInvoice(token: string): Promise<Invoice | null> {
  const data = await graphql<{ currentInvoice: Invoice | null }>(
    `query CurrentInvoice {
      currentInvoice { id invoiceNumber date amount status }
    }`,
    {},
    token,
  );
  return data.currentInvoice;
}

export async function getUsage(token: string): Promise<UsageStats> {
  const data = await graphql<{ dataUsageStats: UsageStats }>(
    `query DataUsageStats {
      dataUsageStats { period dataUsed dataLimit percentage }
    }`,
    {},
    token,
  );
  return data.dataUsageStats;
}

export async function forgotPassword(email: string): Promise<string> {
  const data = await graphql<{ forgotPassword: string }>(
    `mutation ForgotPassword($email: String!) {
      forgotPassword(email: $email)
    }`,
    { email },
  );
  return data.forgotPassword;
}

export async function resetPassword(token: string, newPassword: string): Promise<string> {
  const data = await graphql<{ resetPassword: string }>(
    `mutation ResetPassword($token: String!, $newPassword: String!) {
      resetPassword(token: $token, newPassword: $newPassword)
    }`,
    { token, newPassword },
  );
  return data.resetPassword;
}
