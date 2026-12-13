"use client";

import {
  onAuthStateChanged,
  reload,
  sendEmailVerification,
  signInWithEmailAndPassword,
  type User as FirebaseUser,
} from "firebase/auth";
import { FirebaseError } from "firebase/app";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { Button, Card, Field, Input } from "@/components/ui/primitives";
import { ApiError } from "@/lib/api";
import { getFirebaseAuth } from "@/lib/firebase";
import { useAuthStore } from "@/store/auth";

export default function VerifyEmailPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [firebaseUser, setFirebaseUser] = useState<FirebaseUser | null>(null);
  const [isVerified, setIsVerified] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);
  const [checking, setChecking] = useState(false);
  const [signingIn, setSigningIn] = useState(false);
  const completeVerification = useAuthStore((state) => state.completeFirebaseEmailVerification);

  useEffect(() => {
    const address = new URLSearchParams(window.location.search).get("email") ?? "";
    setEmail(address);

    try {
      return onAuthStateChanged(getFirebaseAuth(), setFirebaseUser, (reason) => {
        setError(reason.message);
      });
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Firebase authentication is unavailable");
    }
  }, []);

  const syncVerifiedEmail = useCallback(
    async (user: FirebaseUser) => {
      await reload(user);
      if (!user.emailVerified) {
        setMessage("Your email is not verified yet. Open the link in Firebase's email, then check again.");
        return false;
      }

      await completeVerification(await user.getIdToken(true));
      setIsVerified(true);
      setMessage("Your email is verified. You can now sign in to SmartVeg.");
      return true;
    },
    [completeVerification],
  );

  useEffect(() => {
    if (
      !firebaseUser ||
      !email ||
      firebaseUser.email?.toLowerCase() !== email.toLowerCase()
    ) {
      return;
    }

    let active = true;
    setChecking(true);
    setError("");
    void syncVerifiedEmail(firebaseUser)
      .catch((reason: unknown) => {
        if (active) {
          setError(
            reason instanceof ApiError || reason instanceof FirebaseError
              ? reason.message
              : "Unable to check verification status. Please try again.",
          );
        }
      })
      .finally(() => {
        if (active) setChecking(false);
      });

    return () => {
      active = false;
    };
  }, [email, firebaseUser, syncVerifiedEmail]);

  const checkStatus = async () => {
    setChecking(true);
    setError("");
    setMessage("");
    try {
      const currentUser = getFirebaseAuth().currentUser;
      if (!currentUser) {
        setMessage("Sign in with the account you registered to check its verification status.");
        return;
      }
      if (email && currentUser.email?.toLowerCase() !== email.toLowerCase()) {
        setMessage("Sign in with the email address shown below to continue.");
        return;
      }
      await syncVerifiedEmail(currentUser);
    } catch (reason) {
      setError(
        reason instanceof ApiError || reason instanceof FirebaseError
          ? reason.message
          : "Unable to check verification status. Please try again.",
      );
    } finally {
      setChecking(false);
    }
  };

  const signIn = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSigningIn(true);
    setError("");
    setMessage("");
    try {
      const userCredential = await signInWithEmailAndPassword(getFirebaseAuth(), email, password);
      setFirebaseUser(userCredential.user);
      setMessage("Checking your Firebase verification status...");
    } catch (reason) {
      setError(
        reason instanceof ApiError || reason instanceof FirebaseError
          ? reason.message
          : "Unable to sign in to Firebase. Check your email and password.",
      );
    } finally {
      setSigningIn(false);
    }
  };

  const resendEmail = async () => {
    setSending(true);
    setError("");
    setMessage("");
    try {
      const currentUser = getFirebaseAuth().currentUser;
      if (!currentUser) {
        setMessage("Sign in with the account you registered to resend the verification email.");
        return;
      }
      if (email && currentUser.email?.toLowerCase() !== email.toLowerCase()) {
        setMessage("Sign in with the email address shown below to continue.");
        return;
      }
      await reload(currentUser);
      if (currentUser.emailVerified) {
        await syncVerifiedEmail(currentUser);
        return;
      }
      await sendEmailVerification(currentUser, {
        url: `${window.location.origin}/verify-email?email=${encodeURIComponent(currentUser.email ?? email)}`,
      });
      setMessage("Firebase sent a new verification link. Check your inbox and spam folder.");
    } catch (reason) {
      setError(
        reason instanceof FirebaseError
          ? reason.message
          : "Firebase could not send the verification email. Please try again.",
      );
    } finally {
      setSending(false);
    }
  };

  const hasMatchingFirebaseUser =
    !!firebaseUser && firebaseUser.email?.toLowerCase() === email.toLowerCase();

  return (
    <div className="flex min-h-screen items-center justify-center px-4 py-12">
      <Card className="w-full max-w-md p-8">
        <h1 className="text-2xl font-bold text-ink">
          {isVerified ? "Email verified" : "Verify your email"}
        </h1>
        <p className="mt-2 text-sm text-muted">
          {isVerified
            ? "Your SmartVeg account is ready. Sign in to continue."
            : "Firebase sent a secure verification link to your registered email address. Open that link, then check your status here."}
        </p>

        {!isVerified && !hasMatchingFirebaseUser && (
          <form onSubmit={signIn} className="mt-6 space-y-4">
            <Field label="Email address" required>
              <Input
                type="email"
                autoComplete="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                required
              />
            </Field>
            <Field label="Password" required>
              <Input
                type="password"
                autoComplete="current-password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
              />
            </Field>
            <Button type="submit" className="w-full" loading={signingIn}>
              Continue with email
            </Button>
          </form>
        )}

        {message && <p className="mt-4 text-sm text-muted" role="status">{message}</p>}
        {error && <p className="mt-4 text-sm text-red-600" role="alert">{error}</p>}

        {!isVerified && (
          <div className="mt-6 grid gap-3">
            <Button type="button" className="w-full" loading={checking} onClick={() => void checkStatus()}>
              Check Verification Status
            </Button>
            <Button
              type="button"
              variant="secondary"
              className="w-full"
              loading={sending}
              onClick={() => void resendEmail()}
            >
              Resend Verification Email
            </Button>
          </div>
        )}

        <Link
          href="/login"
          className="mt-6 block text-center text-sm font-medium text-primary hover:underline"
        >
          {isVerified ? "Sign in to SmartVeg" : "Back to sign in"}
        </Link>
      </Card>
    </div>
  );
}
