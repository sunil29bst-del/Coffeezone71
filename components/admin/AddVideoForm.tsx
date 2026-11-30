"use client";

import { useActionState, useEffect, useRef } from "react";
import { addVideoAction, type ActionState } from "@/app/admin/actions";

export function AddVideoForm() {
  const [state, action, pending] = useActionState<ActionState, FormData>(addVideoAction, null);
  const ref = useRef<HTMLFormElement>(null);
  useEffect(() => { if (state?.ok) ref.current?.reset(); }, [state]);

  return (
    <form ref={ref} action={action} className="mt-8 grid gap-4 rounded-md border border-line bg-white p-5 sm:grid-cols-2 lg:grid-cols-6">
      <div className="sm:col-span-2 lg:col-span-3">
        <label htmlFor="v-url" className="mb-1.5 block text-sm font-semibold text-espresso">YouTube link</label>
        <input id="v-url" name="url" required placeholder="https://youtube.com/shorts/…" className="field" />
      </div>
      <div className="sm:col-span-2 lg:col-span-3">
        <label htmlFor="v-title" className="mb-1.5 block text-sm font-semibold text-espresso">Title</label>
        <input id="v-title" name="title" required className="field" />
      </div>
      <div className="lg:col-span-2">
        <label htmlFor="v-cat" className="mb-1.5 block text-sm font-semibold text-espresso">Category</label>
        <select id="v-cat" name="category" className="field">
          {["Education", "Barista Tutorials", "Latte Art", "Coffee Culture", "Vlog"].map((c) => <option key={c}>{c}</option>)}
        </select>
      </div>
      <div>
        <label htmlFor="v-kind" className="mb-1.5 block text-sm font-semibold text-espresso">Format</label>
        <select id="v-kind" name="kind" className="field"><option value="long">Video</option><option value="short">Short</option></select>
      </div>
      <div>
        <label htmlFor="v-dur" className="mb-1.5 block text-sm font-semibold text-espresso">Length</label>
        <input id="v-dur" name="duration" placeholder="4:30" className="field" />
      </div>
      <label className="flex items-center gap-3 self-end pb-3 text-sm lg:col-span-1"><input type="checkbox" name="featured" className="h-4 w-4 accent-[#3b2418]" /> Featured</label>
      <div className="self-end lg:col-span-1">
        <button disabled={pending} className="btn btn-primary w-full disabled:opacity-60">{pending ? "Adding…" : "Add video"}</button>
      </div>
      {state && (
        <p role={state.ok ? "status" : "alert"} className={`text-sm sm:col-span-2 lg:col-span-6 ${state.ok ? "text-[#24502b]" : "text-red-800"}`}>{state.message}</p>
      )}
    </form>
  );
}
