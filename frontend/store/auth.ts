"use client";

import { create } from "zustand";

import { api } from "@/lib/api";
import { clearTokens, setTokens } from "@/lib/auth";
import type { TokenPair, User } from "@/types";

interface OAuthProfile {
  role?: string;
  phone?: string;
  stall_number?: string;
  market_id?: number;
}

interface AuthState {
  user: User | null;
  loading: boolean;
  initialized: boolean;
  login: (email: string, password: string) => Promise<User>;
  loginWithOAuth: (
    provider: "google" | "github",
    code: string,
    state: string,
    profile?: OAuthProfile,
  ) => Promise<User>;
  loginWithFirebase: (idToken: string, profile?: OAuthProfile) => Promise<User>;
  completeFirebaseEmailVerification: (idToken: string) => Promise<void>;
  logout: () => void;
  fetchMe: () => Promise<User | null>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  loading: false,
  initialized: false,

  login: async (email, password) => {
    const tokens = await api.post<TokenPair>("/auth/login", { email, password }, { auth: false });
    setTokens(tokens);
    const user = await api.get<User>("/auth/me");
    set({ user, initialized: true });
    return user;
  },

  loginWithOAuth: async (provider, code, state, profile) => {
    const tokens = await api.post<TokenPair>(
      `/auth/oauth/${provider}/callback`,
      { code, state, ...profile },
      { auth: false },
    );
    setTokens(tokens);
    const user = await api.get<User>("/auth/me");
    set({ user, initialized: true });
    return user;
  },

  loginWithFirebase: async (idToken, profile) => {
    const tokens = await api.post<TokenPair>(
      "/auth/firebase/google",
      { id_token: idToken, ...profile },
      { auth: false },
    );
    setTokens(tokens);
    const user = await api.get<User>("/auth/me");
    set({ user, initialized: true });
    return user;
  },

  completeFirebaseEmailVerification: async (idToken) => {
    await api.post<{ detail: string }>(
      "/auth/firebase/email/verify",
      { id_token: idToken },
      { auth: false },
    );
  },

  logout: () => {
    clearTokens();
    set({ user: null });
  },

  fetchMe: async () => {
    set({ loading: true });
    try {
      const user = await api.get<User>("/auth/me");
      set({ user, initialized: true, loading: false });
      return user;
    } catch {
      set({ user: null, initialized: true, loading: false });
      return null;
    }
  },
}));
