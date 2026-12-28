"use client";

import { Suspense, useEffect, useState } from "react";
import type { FormEvent } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";

import { ApiError, getPasswordSetupInfo, setPasswordRequest } from "@/utils/api";

type PageState = "loading" | "ready" | "invalid" | "done";

function AuthRegContent() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token") ?? "";

  const [state, setState] = useState<PageState>("loading");
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) {
      setError("This link has no token. Open the full link from your email.");
      setState("invalid");
      return;
    }

    let cancelled = false;

    getPasswordSetupInfo(token)
      .then((info) => {
        if (cancelled) return;
        setEmail(info.email);
        setRole(info.role);
        setState("ready");
      })
      .catch((caught) => {
        if (cancelled) return;
        setError(caught instanceof ApiError ? caught.message : "Could not check this setup link.");
        setState("invalid");
      });

    return () => {
      cancelled = true;
    };
  }, [token]);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);

    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setSubmitting(true);

    try {
      await setPasswordRequest(token, password, confirmPassword);
      setPassword("");
      setConfirmPassword("");
      setState("done");
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : "Could not save the password. Try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const backToSignIn = (
    <Link
      href="/login"
      className="btn btn-primary"
      style={{ width: "100%", padding: "11px 16px", textAlign: "center", display: "block" }}
    >
      Go to sign in
    </Link>
  );

  return (
    <div className="login-page">
      <section className="login-hero">
        <div>
          <div className="brand" style={{ padding: 0 }}>
            <div className="brand-mark">SUTS</div>
            <div>
              <div className="brand-name">Smart University Timetable System</div>
              <div className="brand-sub">Set your password</div>
            </div>
          </div>

          <h1>
            Set your password.
            <br />
            Then sign in.
          </h1>
          <p>
            Your administrator created an account for your email. Save a password on this page. After that, sign in
            with your email and the new password.
          </p>

          <div className="login-roles">
            <div className="login-role">
              <span aria-hidden>🔗</span>
              <div>
                <strong>One-time link</strong>
                <span>The link in your email sets your password one time. Then it stops working.</span>
              </div>
            </div>
            <div className="login-role">
              <span aria-hidden>🔒</span>
              <div>
                <strong>Your password</strong>
                <span>Use at least 8 characters. Only you know this password.</span>
              </div>
            </div>
          </div>
        </div>

        <div style={{ color: "#94a3b8", fontSize: 12.5 }}>University Timetable Management System · v1.0</div>
      </section>

      <section className="login-form-side">
        <div className="login-card">
          {state === "loading" ? (
            <>
              <h2>Checking your link</h2>
              <p className="muted">Please wait…</p>
            </>
          ) : state === "invalid" ? (
            <>
              <h2>Link not valid</h2>
              <div className="form-error" role="alert">
                {error ?? "This setup link is invalid."}
              </div>
              <p className="muted">Ask an administrator to create a new link, then open the new email.</p>
              {backToSignIn}
            </>
          ) : state === "done" ? (
            <>
              <h2>Password saved</h2>
              <p className="muted">
                Your password is saved for <strong>{email}</strong>. You can now sign in with this email and your new
                password.
              </p>
              {backToSignIn}
            </>
          ) : (
            <>
              <h2>Set your password</h2>
              <p className="muted">
                Account email: <strong>{email}</strong>
                {role ? ` (${role})` : ""}
              </p>

              <form className="login-form" onSubmit={handleSubmit} noValidate>
                {error ? (
                  <div className="form-error" role="alert">
                    {error}
                  </div>
                ) : null}

                <div className="field">
                  <label htmlFor="setup-email">Email</label>
                  <input id="setup-email" type="email" value={email} readOnly disabled />
                </div>

                <div className="field">
                  <label htmlFor="new-password">New password</label>
                  <input
                    id="new-password"
                    type="password"
                    autoComplete="new-password"
                    placeholder="At least 8 characters"
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    required
                  />
                </div>

                <div className="field">
                  <label htmlFor="confirm-password">Confirm password</label>
                  <input
                    id="confirm-password"
                    type="password"
                    autoComplete="new-password"
                    placeholder="Repeat the password"
                    value={confirmPassword}
                    onChange={(event) => setConfirmPassword(event.target.value)}
                    required
                  />
                </div>

                <button
                  type="submit"
                  className="btn btn-primary"
                  style={{ width: "100%", padding: "11px 16px" }}
                  disabled={submitting}
                >
                  {submitting ? "Saving…" : "Save password"}
                </button>
              </form>
            </>
          )}
        </div>
      </section>
    </div>
  );
}

export default function AuthRegPage() {
  return (
    <Suspense
      fallback={
        <div className="full-page-loading">
          <div className="spinner" />
        </div>
      }
    >
      <AuthRegContent />
    </Suspense>
  );
}
