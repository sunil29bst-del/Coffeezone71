"use client";

import { useActionState } from "react";
import { subscribe, type FormState } from "@/app/actions";

export function NewsletterForm({ tone = "light", className = "" }: { tone?: "light" | "dark"; className?: string }) {
  const [state, action, pending] = useActionState<FormState, FormData>(subscribe, null);
  const dark = tone === "dark";

  if (state?.ok) {
    return (
      <p role="status" className={`${className} rounded-lg px-5 py-4 ${dark ? "bg-cream/10 text-cream" : "bg-white text-espresso"}`}>
        {state.message}
      </p>
    );
  }

  return (
    <form action={action} className={className} noValidate>
      <label htmlFor={`nl-${tone}`} className="sr-only">Email address</label>
      <div className="flex flex-col gap-3 sm:flex-row">
        <input
          id={`nl-${tone}`}
          name="email"
          type="email"
          required
          autoComplete="email"
          placeholder="Your email address"
          defaultValue={state?.values?.email}
          aria-invalid={state?.ok === false || undefined}
          aria-describedby={state ? `nl-msg-${tone}` : undefined}
          className={`field flex-1 ${dark ? "!border-cream/20 !bg-cream/10 !text-cream placeholder:text-cream/50 focus:!border-cream" : ""}`}
        />
        <input type="text" name="company" tabIndex={-1} autoComplete="off" className="hidden" aria-hidden="true" />
        <button type="submit" disabled={pending} className={`btn ${dark ? "btn-light" : "btn-primary"} disabled:opacity-60`}>
          {pending ? "Subscribing…" : "Subscribe"}
        </button>
      </div>
      {state && (
        <p id={`nl-msg-${tone}`} role="alert" className={`mt-3 text-sm ${dark ? "text-beige" : "text-red-800"}`}>
          {state.message}
        </p>
      )}
    </form>
  );
}
