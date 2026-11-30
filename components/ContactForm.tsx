"use client";

import { useSearchParams } from "next/navigation";
import { useActionState } from "react";
import { sendMessage, type FormState } from "@/app/actions";

export const topics = ["General question", "Business inquiry", "Collaboration", "Barista training", "Media & press"];

export function ContactForm() {
  const params = useSearchParams();
  const initialTopic = topics.find((t) => t.toLowerCase().startsWith((params.get("topic") || "").toLowerCase().split(" ")[0])) ?? topics[0];
  const [state, action, pending] = useActionState<FormState, FormData>(sendMessage, null);

  const v = state?.values;

  if (state?.ok) {
    return (
      <div role="status" className="rounded-[4px] border border-line bg-white p-8">
        <p className="font-display text-3xl text-espresso">Message sent</p>
        <p className="mt-3 text-charcoal/80">{state.message}</p>
      </div>
    );
  }

  return (
    <form action={action} className="grid gap-5 sm:grid-cols-2" noValidate>
      <div>
        <label htmlFor="c-name" className="mb-2 block text-sm font-semibold text-espresso">Name</label>
        <input id="c-name" name="name" required autoComplete="name" defaultValue={v?.name} className="field" />
      </div>
      <div>
        <label htmlFor="c-email" className="mb-2 block text-sm font-semibold text-espresso">Email</label>
        <input id="c-email" name="email" type="email" required autoComplete="email" defaultValue={v?.email} className="field" />
      </div>
      <div className="sm:col-span-2">
        <label htmlFor="c-topic" className="mb-2 block text-sm font-semibold text-espresso">What is it about?</label>
        <select id="c-topic" name="topic" defaultValue={v?.topic ?? initialTopic} className="field">
          {topics.map((t) => <option key={t}>{t}</option>)}
        </select>
      </div>
      <div className="sm:col-span-2">
        <label htmlFor="c-msg" className="mb-2 block text-sm font-semibold text-espresso">Message</label>
        <textarea id="c-msg" name="message" required rows={6} defaultValue={v?.message} className="field resize-y" placeholder="Tell me a little about your idea, timing and where you're based." />
      </div>
      <input type="text" name="company" tabIndex={-1} autoComplete="off" className="hidden" aria-hidden="true" />
      {state && !state.ok && <p role="alert" className="text-sm text-red-800 sm:col-span-2">{state.message}</p>}
      <div className="sm:col-span-2">
        <button type="submit" disabled={pending} className="btn btn-primary w-full disabled:opacity-60 sm:w-auto">
          {pending ? "Sending…" : "Send message"}
        </button>
      </div>
    </form>
  );
}
