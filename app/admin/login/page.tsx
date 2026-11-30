"use client";

import { useSearchParams } from "next/navigation";
import { Suspense, useActionState } from "react";
import { Logo } from "@/components/Logo";
import { login, type ActionState } from "../actions";

function LoginForm() {
  const next = useSearchParams().get("next") || "/admin";
  const [state, action, pending] = useActionState<ActionState, FormData>(login, null);
  return (
    <form action={action} className="mt-8 space-y-4">
      <input type="hidden" name="next" value={next} />
      <div>
        <label htmlFor="pw" className="mb-2 block text-sm font-semibold text-espresso">Admin password</label>
        <input id="pw" name="password" type="password" required autoFocus autoComplete="current-password" className="field" />
      </div>
      {state && !state.ok && <p role="alert" className="text-sm text-red-800">{state.message}</p>}
      <button disabled={pending} className="btn btn-primary w-full disabled:opacity-60">{pending ? "Signing in…" : "Sign in"}</button>
    </form>
  );
}

export default function LoginPage() {
  return (
    <main className="grid min-h-dvh place-items-center bg-cream px-4">
      <div className="w-full max-w-sm rounded-[6px] border border-line bg-white p-8 shadow-sm">
        <Logo />
        <h1 className="mt-8 text-3xl">Sign in to publish</h1>
        <p className="mt-2 text-sm text-roast">Manage articles, videos and messages.</p>
        <Suspense>
          <LoginForm />
        </Suspense>
      </div>
    </main>
  );
}
