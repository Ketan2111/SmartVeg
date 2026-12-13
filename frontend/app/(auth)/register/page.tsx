"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { FirebaseError } from "firebase/app";
import {
  createUserWithEmailAndPassword,
  sendEmailVerification,
  signInWithEmailAndPassword,
  signOut,
  type User as FirebaseUser,
} from "firebase/auth";
import { UserPlus } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { useToast } from "@/components/ui/Toast";
import { OAuthButtons } from "@/components/auth/OAuthButtons";
import { Button, Card, Field, Input, Select } from "@/components/ui/primitives";
import { ApiError, api } from "@/lib/api";
import { getFirebaseAuth } from "@/lib/firebase";
import { ROLE_HOME } from "@/lib/roles";
import { marketService } from "@/services";
import { useAuthStore } from "@/store/auth";
import type { Market } from "@/types";

const schema = z
  .object({
    name: z.string().min(2, "Name is too short"),
    email: z.string().trim().email("Enter a valid email address"),
    phone: z.string().min(6, "Enter a valid phone number").max(20),
    role: z.enum(["distributor", "driver"]),
    password: z.string().min(8, "Password must be at least 8 characters"),
    confirm_password: z.string(),
    stall_number: z.string().optional(),
    market_id: z.string().optional(),
  })
  .refine((data) => data.password === data.confirm_password, {
    message: "Passwords do not match",
    path: ["confirm_password"],
  })
  .refine((data) => data.role !== "distributor" || (data.stall_number ?? "").trim().length > 0, {
    message: "Stall number is required for distributors",
    path: ["stall_number"],
  });

type FormValues = z.infer<typeof schema>;

export default function RegisterPage() {
  const router = useRouter();
  const { toast } = useToast();
  const login = useAuthStore((s) => s.login);
  const completeFirebaseEmailVerification = useAuthStore(
    (s) => s.completeFirebaseEmailVerification,
  );
  const [markets, setMarkets] = useState<Market[]>([]);
  const [marketsLoading, setMarketsLoading] = useState(true);
  const [marketsError, setMarketsError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const submittingRef = useRef(false);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: "",
      email: "",
      phone: "",
      role: "distributor",
      password: "",
      confirm_password: "",
      stall_number: "",
      market_id: "",
    },
  });

  const role = watch("role");
  const phone = watch("phone");
  const stallNumber = watch("stall_number");
  const marketId = watch("market_id");

  useEffect(() => {
    marketService
      .list()
      .then(setMarkets)
      .catch((error: unknown) => {
        setMarketsError(error instanceof Error ? error.message : "Unable to load markets");
      })
      .finally(() => setMarketsLoading(false));
  }, []);

  const onSubmit = async (values: FormValues) => {
    if (submittingRef.current) return;
    submittingRef.current = true;
    setSubmitting(true);
    const registrationEmail = values.email.trim().toLowerCase();
    const verificationUrl = `/verify-email?email=${encodeURIComponent(registrationEmail)}`;
    let profileSaved = false;
    try {
      const auth = getFirebaseAuth();
      if (auth.currentUser) await signOut(auth);

      let firebaseUser: FirebaseUser;
      try {
        firebaseUser = (
          await createUserWithEmailAndPassword(auth, registrationEmail, values.password)
        ).user;
      } catch (reason) {
        if (!(reason instanceof FirebaseError) || reason.code !== "auth/email-already-in-use") {
          throw reason;
        }
        firebaseUser = (
          await signInWithEmailAndPassword(auth, registrationEmail, values.password)
        ).user;
      }

      const idToken = await firebaseUser.getIdToken(true);
      await api.post(
        "/auth/register",
        {
          id_token: idToken,
          name: values.name,
          email: firebaseUser.email?.trim().toLowerCase() ?? registrationEmail,
          phone: values.phone,
          password: values.password,
          confirm_password: values.confirm_password,
          role: values.role,
          stall_number: values.role === "distributor" ? values.stall_number : undefined,
          market_id: values.market_id ? Number(values.market_id) : undefined,
        },
        { auth: false },
      );
      profileSaved = true;

      if (firebaseUser.emailVerified) {
        await completeFirebaseEmailVerification(await firebaseUser.getIdToken(true));
        const user = await login(registrationEmail, values.password);
        toast(`Welcome, ${user.name}`, "success");
        router.replace(ROLE_HOME[user.role]);
        return;
      }

      await sendEmailVerification(firebaseUser, {
        url: `${window.location.origin}${verificationUrl}`,
      });
      toast("Account created. Check your email for Firebase's verification link.", "success");
      router.replace(verificationUrl);
    } catch (error) {
      if (profileSaved) {
        toast(
          "Your account is saved, but Firebase could not send the verification email. Use Resend Verification Email to try again.",
          "error",
        );
        router.replace(verificationUrl);
        return;
      }
      toast(
        error instanceof ApiError || error instanceof FirebaseError
          ? error.message
          : "Unable to create the account. Check that Firebase and the backend are configured.",
        "error",
      );
    } finally {
      submittingRef.current = false;
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center px-4 py-12">
      <Card className="w-full max-w-md p-8">
        <h1 className="text-2xl font-bold text-ink">Create your account</h1>
        <p className="mt-1 text-sm text-muted">
          Distributors and collection drivers can self-register. Other roles are created by an
          administrator. Firebase will email you a secure verification link before you can sign in.
        </p>

        <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4">
          <Field label="Full name" error={errors.name?.message} required>
            <Input placeholder="e.g. Ravi Kumar" {...register("name")} />
          </Field>

        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Email" error={errors.email?.message} required>
            <Input type="email" placeholder="you@example.com" {...register("email")} />
          </Field>
          <Field label="Phone" error={errors.phone?.message} required>
            <Input placeholder="+91 90000 00000" {...register("phone")} />
          </Field>
        </div>

        <Field label="I am registering as" error={errors.role?.message} required>
          <Select {...register("role")}>
            <option value="distributor">Vegetable Distributor</option>
            <option value="driver">Collection Driver</option>
          </Select>
        </Field>

        {role === "distributor" && (
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Stall number" error={errors.stall_number?.message} required>
              <Input placeholder="e.g. A-14" {...register("stall_number")} />
            </Field>
            <Field label="Market" error={errors.market_id?.message}>
              <Select {...register("market_id")}>
                <option value="">
                  {marketsLoading ? "Loading markets…" : "Select a market"}
                </option>
                {markets.map((market) => (
                  <option key={market.id} value={market.id}>
                    {market.name}
                  </option>
                ))}
              </Select>
              {marketsError && <p className="mt-1 text-xs text-red-600">{marketsError}</p>}
            </Field>
          </div>
        )}

        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Password" error={errors.password?.message} required>
            <Input type="password" placeholder="At least 8 characters" {...register("password")} />
          </Field>
          <Field label="Confirm password" error={errors.confirm_password?.message} required>
            <Input type="password" placeholder="Repeat password" {...register("confirm_password")} />
          </Field>
        </div>

        <Button type="submit" className="w-full" loading={submitting}>
          <UserPlus className="h-4 w-4" /> Create account
        </Button>
        <OAuthButtons
          profile={{
            role,
            phone,
            stall_number: stallNumber,
            market_id: marketId ? Number(marketId) : undefined,
          }}
        />
        </form>

        <p className="mt-6 text-center text-sm text-muted">
          Already have an account?{" "}
          <Link href="/login" className="font-medium text-primary hover:underline">
            Sign in
          </Link>
        </p>
      </Card>
    </div>
  );
}
