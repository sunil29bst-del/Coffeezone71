"use server";

import { addMessage, addSubscriber } from "@/lib/store";

export type FormState = { ok: boolean; message: string; values?: Record<string, string> } | null;

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export async function subscribe(_: FormState, form: FormData): Promise<FormState> {
  if (form.get("company")) return { ok: true, message: "You're subscribed." }; // honeypot
  const email = String(form.get("email") || "").trim();
  if (!EMAIL.test(email)) return { ok: false, message: "Enter a valid email address, like name@example.com.", values: { email } };
  const added = await addSubscriber(email);
  return {
    ok: true,
    message: added ? "You're subscribed. The next coffee lesson is on its way." : "You're already subscribed with this email.",
  };
}

export async function sendMessage(_: FormState, form: FormData): Promise<FormState> {
  if (form.get("company")) return { ok: true, message: "Message sent." };
  const name = String(form.get("name") || "").trim();
  const email = String(form.get("email") || "").trim();
  const topic = String(form.get("topic") || "General").trim();
  const message = String(form.get("message") || "").trim();
  const values = { name, email, topic, message };
  if (!name) return { ok: false, message: "Add your name so Sunil knows who to reply to.", values };
  if (!EMAIL.test(email)) return { ok: false, message: "Enter a valid email address so Sunil can reply.", values };
  if (message.length < 10) return { ok: false, message: "Your message is a little short. Add a few more details.", values };
  await addMessage({ name: name.slice(0, 120), email: email.slice(0, 200), topic: topic.slice(0, 60), message: message.slice(0, 5000) });
  return { ok: true, message: `Thanks, ${name.split(" ")[0]}. Your message has been sent and Sunil will reply by email.` };
}
