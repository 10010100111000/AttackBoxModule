import {
  forgotPassword,
  getCurrentInvoice,
  getInvoices,
  getProfile,
  getUsage,
  GraphQLError,
  login,
  register,
  resetPassword,
  updateProfile,
  verifyTwoFactor,
  type AuthSession,
  type Invoice,
  type UserProfile,
} from "./api";
import "./styles.css";

const root = document.querySelector<HTMLDivElement>("#app");
if (!root) throw new Error("Missing #app mount point.");

const SESSION_KEY = "speednet.session";
const OTP_KEY = "speednet.pending-2fa";

type PendingOtp = { token: string; email: string };
type MailMessage = { id: string; from: string; to: string; subject: string; body: string; date: string };

function getSession(): AuthSession | null {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    return raw ? (JSON.parse(raw) as AuthSession) : null;
  } catch {
    return null;
  }
}

function setSession(session: AuthSession): void {
  localStorage.setItem(SESSION_KEY, JSON.stringify(session));
  sessionStorage.removeItem(OTP_KEY);
}

function clearSession(): void {
  localStorage.removeItem(SESSION_KEY);
  sessionStorage.removeItem(OTP_KEY);
}

function getPendingOtp(): PendingOtp | null {
  try {
    const raw = sessionStorage.getItem(OTP_KEY);
    return raw ? (JSON.parse(raw) as PendingOtp) : null;
  } catch {
    return null;
  }
}

function setPendingOtp(value: PendingOtp): void {
  sessionStorage.setItem(OTP_KEY, JSON.stringify(value));
}

function escapeHtml(value: unknown): string {
  const entities: Record<string, string> = {
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  };
  return String(value ?? "").replace(/[&<>"']/g, (char) => entities[char] ?? char);
}

function icon(name: "wifi" | "mail" | "lock" | "user" | "shield" | "receipt" | "chart" | "download" | "logout" | "arrow" | "check", size = 24): string {
  const paths: Record<string, string> = {
    wifi: '<path d="M5 12.55a11 11 0 0 1 14.08 0M1.42 9a16 16 0 0 1 21.16 0M8.53 16.11a6 6 0 0 1 6.95 0M12 20h.01"/>',
    mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    lock: '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M5 21v-1a7 7 0 0 1 14 0v1"/>',
    shield: '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="m9 12 2 2 4-4"/>',
    receipt: '<path d="M4 3h16v18l-4-2-4 2-4-2-4 2z"/><path d="M8 8h8M8 12h8M8 16h4"/>',
    chart: '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-5 5"/>',
    download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5M12 15V3"/>',
    logout: '<path d="M10 17l5-5-5-5M15 12H3"/><path d="M12 3h6a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-6"/>',
    arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    check: '<path d="m5 12 4 4L19 6"/>',
  };
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name]}</svg>`;
}

function navigate(path: string): void {
  history.pushState({}, "", path);
  void render();
}

function authHeading(title: string, subtitle: string): string {
  return `
    <div class="auth-heading">
      <div class="brand-mark">${icon("wifi", 42)}</div>
      <h1>${title}</h1>
      <p>${subtitle}</p>
    </div>`;
}

function authCard(content: string, extraClass = ""): string {
  return `
    <main class="auth-page">
      <div class="auth-wrap ${extraClass}">
        ${content}
      </div>
    </main>`;
}

function renderLogin(message = ""): void {
  root!.innerHTML = authCard(`
    ${authHeading("Sign in to your account", 'Or <a href="/register" data-link>create a new account</a>')}
    <form class="auth-card" data-action="login">
      ${message ? `<div class="notice notice-error">${escapeHtml(message)}</div>` : ""}
      <label class="field">
        <span>Email address</span>
        <div class="input-wrap"><input name="email" type="email" autocomplete="email" required />${icon("mail", 20)}</div>
      </label>
      <label class="field">
        <span>Password</span>
        <div class="input-wrap"><input name="password" type="password" autocomplete="current-password" required />${icon("lock", 20)}</div>
      </label>
      <div class="form-row">
        <label class="check-label"><input type="checkbox" name="remember" /> <span>Remember me</span></label>
        <a href="/forgot-password" data-link>Forgot your password?</a>
      </div>
      <button class="primary-button" type="submit">Sign in</button>
    </form>
  `);
}

function renderRegister(message = ""): void {
  root!.innerHTML = authCard(`
    ${authHeading("Create your account", 'Already have an account? <a href="/login" data-link>Sign in</a>')}
    <form class="auth-card" data-action="register">
      ${message ? `<div class="notice notice-error">${escapeHtml(message)}</div>` : ""}
      <div class="field-grid">
        <label class="field"><span>First name</span><input name="firstName" autocomplete="given-name" required /></label>
        <label class="field"><span>Last name</span><input name="lastName" autocomplete="family-name" required /></label>
      </div>
      <label class="field"><span>Email address</span><div class="input-wrap"><input name="email" type="email" autocomplete="email" required />${icon("mail", 20)}</div></label>
      <label class="field"><span>Password</span><div class="input-wrap"><input name="password" type="password" autocomplete="new-password" minlength="8" required />${icon("lock", 20)}</div></label>
      <button class="primary-button" type="submit">Create account</button>
    </form>
  `);
}

function renderForgot(message = ""): void {
  root!.innerHTML = authCard(`
    ${authHeading("Forgot your password?", "Enter the email address associated with your account.")}
    <form class="auth-card" data-action="forgot">
      ${message ? `<div class="notice notice-info">${escapeHtml(message)}</div>` : ""}
      <label class="field"><span>Email address</span><div class="input-wrap"><input name="email" type="email" autocomplete="email" required />${icon("mail", 20)}</div></label>
      <button class="primary-button" type="submit">Send reset instructions</button>
      <p class="auth-foot"><a href="/login" data-link>Back to sign in</a></p>
    </form>
  `);
}

function renderReset(message = ""): void {
  root!.innerHTML = authCard(`
    ${authHeading("Reset your password", "Choose a new password for your SpeedNet account.")}
    <form class="auth-card" data-action="reset">
      ${message ? `<div class="notice notice-error">${escapeHtml(message)}</div>` : ""}
      <label class="field"><span>New password</span><div class="input-wrap"><input name="password" type="password" minlength="8" autocomplete="new-password" required />${icon("lock", 20)}</div></label>
      <label class="field"><span>Confirm password</span><div class="input-wrap"><input name="confirmPassword" type="password" minlength="8" autocomplete="new-password" required />${icon("lock", 20)}</div></label>
      <button class="primary-button" type="submit">Reset password</button>
    </form>
  `);
}

function renderOtp(message = ""): void {
  const pending = getPendingOtp();
  if (!pending) {
    renderLogin("Your verification session has expired. Please sign in again.");
    return;
  }
  root!.innerHTML = authCard(`
    ${authHeading("Two-factor verification", "Enter the 4-digit code sent to your email address.")}
    <form class="auth-card" data-action="otp">
      ${message ? `<div class="notice notice-error">${escapeHtml(message)}</div>` : ""}
      <p class="muted-copy">Verification code sent for <strong>${escapeHtml(pending.email)}</strong>.</p>
      <label class="field"><span>Authentication code</span><input class="otp-input" name="otp" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" autocomplete="one-time-code" placeholder="0000" required /></label>
      <button class="primary-button" type="submit">Verify and sign in</button>
      <p class="auth-foot"><a href="/login" data-link>Back to sign in</a></p>
    </form>
  `);
}

function navLink(path: string, label: string, iconName: "user" | "receipt" | "chart"): string {
  const active = location.pathname === path ? "active" : "";
  return `<a class="nav-link ${active}" href="${path}" data-link>${icon(iconName, 18)}<span>${label}</span></a>`;
}

function portalShell(content: string, activeName: string): void {
  const session = getSession();
  const displayName = session?.user.firstName
    ? `${session.user.firstName} ${session.user.lastName}`
    : session?.user.email ?? "";
  root!.innerHTML = `
    <div class="portal">
      <header class="topbar">
        <a class="wordmark" href="/profile" data-link><span class="wordmark-icon">${icon("wifi", 23)}</span><span>SpeedNet</span></a>
        <nav class="main-nav">
          ${navLink("/profile", "Profile", "user")}
          ${navLink("/billing", "Billing", "receipt")}
          ${navLink("/usage", "Usage", "chart")}
        </nav>
        <div class="account-menu">
          <span class="account-name">${escapeHtml(displayName)}</span>
          <button class="text-button" type="button" data-action="logout">${icon("logout", 17)}<span>Sign out</span></button>
        </div>
      </header>
      <main class="portal-main">
        <div class="page-title">
          <div><span class="eyebrow">SPEEDNET CUSTOMER PORTAL</span><h1>${escapeHtml(activeName)}</h1></div>
        </div>
        ${content}
      </main>
    </div>`;
}

async function renderProfile(message = ""): Promise<void> {
  const session = getSession();
  if (!session) return renderLogin();
  portalShell('<div class="panel loading">Loading profile…</div>', "Profile");
  try {
    const profile = await getProfile(session.user.id, session.token);
    portalShell(`
      ${message ? `<div class="notice notice-error">${escapeHtml(message)}</div>` : ""}
      <section class="panel profile-panel">
        <h2 class="panel-title">${icon("user", 23)}<span>Profile Settings</span></h2>
        <form data-action="profile">
          <div class="profile-grid">
            <label class="field"><span>First Name</span><input name="firstName" value="${escapeHtml(profile.firstName)}" required /></label>
            <label class="field"><span>Last Name</span><input name="lastName" value="${escapeHtml(profile.lastName)}" required /></label>
            <label class="field"><span>Email</span><input name="email" type="email" value="${escapeHtml(profile.email)}" disabled /></label>
            <label class="field"><span>Phone</span><input name="phoneNumber" value="${escapeHtml(profile.phoneNumber)}" /></label>
            <label class="field field-wide"><span>Address</span><input name="address" value="${escapeHtml(profile.address)}" /></label>
          </div>
          <div class="profile-divider"></div>
          <div class="two-factor-row">
            <div class="two-factor-icon">${icon("shield", 22)}</div>
            <div class="two-factor-copy"><strong>Two-Factor Authentication</strong><span>Add an extra layer of security to your account</span></div>
            <label class="switch"><input type="checkbox" name="twoFactorAuthEnabled" ${profile.twoFactorAuthEnabled ? "checked" : ""} /><span class="switch-track"></span></label>
          </div>
          <div class="profile-actions"><button class="primary-button" type="submit">Save Changes</button></div>
        </form>
      </section>
    `, "Profile");
  } catch (error) {
    portalShell(`<div class="notice notice-error">${escapeHtml(error instanceof Error ? error.message : "Unable to load profile.")}</div>`, "Profile");
  }
}

function invoiceRows(invoices: Invoice[]): string {
  if (!invoices.length) return '<tr><td colspan="5" class="empty-cell">No invoices available.</td></tr>';
  return invoices.map((invoice) => `
    <tr>
      <td class="invoice-number">${escapeHtml(invoice.invoiceNumber)}</td>
      <td>${escapeHtml(invoice.date)}</td>
      <td class="amount-cell">${new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(invoice.amount)}</td>
      <td><span class="status-pill ${invoice.status.toLowerCase() === "paid" ? "paid" : "pending"}">${escapeHtml(invoice.status.toUpperCase())}</span></td>
      <td><button class="icon-button" type="button" title="Download invoice" data-download="${escapeHtml(invoice.id)}">${icon("download", 19)}</button></td>
    </tr>`).join("");
}

async function renderBilling(): Promise<void> {
  const session = getSession();
  if (!session) return renderLogin();
  portalShell('<div class="panel loading">Loading billing information…</div>', "Billing");
  try {
    const [current, invoices] = await Promise.all([
      getCurrentInvoice(session.token),
      getInvoices(session.token),
    ]);
    portalShell(`
      <section class="summary-grid">
        <article class="summary-card"><span class="summary-label">Current invoice</span><strong>${current ? escapeHtml(current.invoiceNumber) : "—"}</strong><span class="summary-sub">Latest billing statement</span></article>
        <article class="summary-card"><span class="summary-label">Amount due</span><strong>${current ? new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(current.amount) : "$0"}</strong><span class="summary-sub">Current billing period</span></article>
        <article class="summary-card"><span class="summary-label">Payment status</span><strong>${current ? escapeHtml(current.status) : "—"}</strong><span class="summary-sub">Current invoice status</span></article>
      </section>
      <section class="panel billing-panel">
        <div class="panel-heading"><div><h2>Invoice History</h2><p>Review and download your previous invoices.</p></div></div>
        <table class="data-table">
          <thead><tr><th>INVOICE NUMBER</th><th>DATE</th><th>AMOUNT</th><th>STATUS</th><th>DOWNLOAD</th></tr></thead>
          <tbody>${invoiceRows(invoices)}</tbody>
        </table>
      </section>
    `, "Billing");
  } catch (error) {
    portalShell(`<div class="notice notice-error">${escapeHtml(error instanceof Error ? error.message : "Unable to load billing information.")}</div>`, "Billing");
  }
}

async function renderUsage(): Promise<void> {
  const session = getSession();
  if (!session) return renderLogin();
  portalShell('<div class="panel loading">Loading usage information…</div>', "Usage");
  try {
    const stats = await getUsage(session.token);
    const percent = Math.max(0, Math.min(100, stats.percentage));
    portalShell(`
      <section class="panel usage-panel">
        <div class="panel-heading"><div><h2>Data Usage</h2><p>${escapeHtml(stats.period)}</p></div></div>
        <div class="usage-numbers"><strong>${stats.dataUsed.toFixed(1)} GB</strong><span>of ${stats.dataLimit.toFixed(1)} GB used</span></div>
        <div class="usage-track"><span style="width:${percent}%"></span></div>
        <div class="usage-footer"><span>${percent.toFixed(0)}% used</span><span>${(stats.dataLimit - stats.dataUsed).toFixed(1)} GB remaining</span></div>
      </section>
    `, "Usage");
  } catch (error) {
    portalShell(`<div class="notice notice-error">${escapeHtml(error instanceof Error ? error.message : "Unable to load usage information.")}</div>`, "Usage");
  }
}

async function renderEmails(): Promise<void> {
  let messages: MailMessage[] = [];
  let error = "";
  try {
    const response = await fetch("/emails/api/messages");
    if (!response.ok) throw new Error("Mailbox service is not available.");
    const payload = (await response.json()) as { messages?: MailMessage[] };
    messages = payload.messages ?? [];
  } catch (cause) {
    error = cause instanceof Error ? cause.message : "Mailbox service is not available.";
  }
  root!.innerHTML = `
    <main class="mail-page">
      <div class="mail-banner">Your email address is <strong>test@email.htb</strong></div>
      <section class="mail-content">
        <div class="mail-heading"><div><span class="eyebrow">SPEEDNET TEST MAILBOX</span><h1>Inbox</h1></div><a href="/login" data-link class="mail-back">Back to SpeedNet</a></div>
        ${error ? `<div class="notice notice-info">${escapeHtml(error)}</div>` : ""}
        <table class="data-table mail-table">
          <thead><tr><th>FROM</th><th>TO</th><th>SUBJECT</th><th>CONTENT</th><th>DATE</th></tr></thead>
          <tbody>${messages.length ? messages.map((mail) => `<tr><td>${escapeHtml(mail.from)}</td><td>${escapeHtml(mail.to)}</td><td>${escapeHtml(mail.subject)}</td><td>${escapeHtml(mail.body)}</td><td>${escapeHtml(mail.date)}</td></tr>`).join("") : '<tr><td colspan="5" class="empty-cell">No messages in this inbox.</td></tr>'}</tbody>
        </table>
      </section>
    </main>`;
}

async function render(): Promise<void> {
  const path = location.pathname;
  if (path === "/emails/" || path === "/emails") return renderEmails();
  if (path === "/register") return renderRegister();
  if (path === "/forgot-password") return renderForgot();
  if (path === "/reset-password") return renderReset();
  if (path === "/2fa" || path === "/two-factor") return renderOtp();
  if (path === "/billing") return renderBilling();
  if (path === "/usage") return renderUsage();
  if (path === "/profile" || path === "/") {
    if (!getSession()) return renderLogin();
    return renderProfile();
  }
  return renderLogin();
}

function formValues(form: HTMLFormElement): Record<string, FormDataEntryValue> {
  return Object.fromEntries(new FormData(form).entries());
}

document.addEventListener("click", (event) => {
  const target = event.target as HTMLElement;
  const link = target.closest<HTMLAnchorElement>("a[data-link]");
  if (link) {
    event.preventDefault();
    navigate(link.getAttribute("href") || "/");
    return;
  }

  const action = target.closest<HTMLElement>("[data-action]")?.dataset.action;
  if (action === "logout") {
    clearSession();
    navigate("/login");
    return;
  }

  const download = target.closest<HTMLButtonElement>("button[data-download]");
  if (download) {
    const session = getSession();
    if (!session) {
      navigate("/login");
      return;
    }
    const invoiceId = download.dataset.download || "";
    void (async () => {
      try {
        const response = await fetch("/api/invoices/" + encodeURIComponent(invoiceId) + "/download", {
          headers: { Authorization: session.token },
        });
        if (!response.ok) throw new Error("Unable to download this invoice.");
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const anchor = document.createElement("a");
        anchor.href = url;
        anchor.download = "invoice-" + invoiceId + ".csv";
        anchor.click();
        URL.revokeObjectURL(url);
      } catch (error) {
        window.alert(error instanceof Error ? error.message : "Invoice download failed.");
      }
    })();
  }
});

document.addEventListener("submit", async (event) => {
  const form = event.target;
  if (!(form instanceof HTMLFormElement) || !form.dataset.action) return;
  event.preventDefault();
  const action = form.dataset.action;
  const submit = form.querySelector<HTMLButtonElement>('button[type="submit"]');
  if (submit) {
    submit.disabled = true;
    submit.dataset.originalText = submit.textContent || "";
    submit.textContent = "Please wait…";
  }
  const values = formValues(form);
  const fail = (message: string) => {
    if (action === "login") renderLogin(message);
    else if (action === "register") renderRegister(message);
    else if (action === "forgot") renderForgot(message);
    else if (action === "reset") renderReset(message);
    else if (action === "otp") renderOtp(message);
    else if (action === "profile") void renderProfile(message);
  };

  try {
    if (action === "login") {
      const session = await login(String(values.email), String(values.password));
      setSession(session);
      navigate("/profile");
    } else if (action === "register") {
      const session = await register({
        email: String(values.email),
        password: String(values.password),
        firstName: String(values.firstName),
        lastName: String(values.lastName),
      });
      setSession(session);
      navigate("/profile");
    } else if (action === "forgot") {
      const message = await forgotPassword(String(values.email));
      renderForgot(message || "If an account exists, reset instructions have been sent.");
    } else if (action === "reset") {
      if (values.password !== values.confirmPassword) throw new Error("The passwords do not match.");
      const token = new URLSearchParams(location.search).get("token") || "";
      if (!token) throw new Error("The reset link is missing its token.");
      const message = await resetPassword(token, String(values.password));
      navigate("/login");
      renderLogin(message || "Your password has been reset. Sign in with your new password.");
    } else if (action === "otp") {
      const pending = getPendingOtp();
      if (!pending) throw new Error("Your verification session has expired.");
      const session = await verifyTwoFactor(pending.token, String(values.otp));
      setSession(session);
      navigate("/profile");
    } else if (action === "profile") {
      const session = getSession();
      if (!session) throw new Error("Your session has expired.");
      await updateProfile({
        firstName: String(values.firstName),
        lastName: String(values.lastName),
        address: String(values.address),
        phoneNumber: String(values.phoneNumber),
        twoFactorAuthEnabled: values.twoFactorAuthEnabled === "on",
      }, session.token);
      await renderProfile();
    }
  } catch (error) {
    if (action === "login" && error instanceof GraphQLError) {
      const required = error.graphQLErrors.map((item) => item.message).find((item) => item.includes("2FA_REQUIRED:"));
      if (required) {
        const token = required.split("2FA_REQUIRED:")[1]?.split(/[\s,}]/)[0];
        if (token) {
          setPendingOtp({ token, email: String(values.email) });
          navigate("/2fa");
          return;
        }
      }
    }
    fail(error instanceof Error ? error.message : "The request could not be completed.");
  } finally {
    if (submit?.isConnected) {
      submit.disabled = false;
      submit.textContent = submit.dataset.originalText || "Submit";
    }
  }
});

window.addEventListener("popstate", () => void render());
void render();
