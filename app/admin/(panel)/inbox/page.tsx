import { deleteMessageAction } from "@/app/admin/actions";
import { formatDate } from "@/lib/content";
import { getMessages, getSubscribers } from "@/lib/store";

export const dynamic = "force-dynamic";

export default async function Inbox() {
  const [msgs, subs] = await Promise.all([getMessages(), getSubscribers()]);
  return (
    <div className="grid gap-12 lg:grid-cols-[1fr_20rem]">
      <section>
        <h1 className="text-4xl">Messages</h1>
        {msgs.length === 0 ? (
          <p className="mt-6 rounded-md border border-dashed border-line p-8 text-center text-roast">No messages yet. Messages sent from the Contact page will appear here.</p>
        ) : (
          <ul className="mt-6 space-y-4">
            {msgs.map((m) => (
              <li key={m.id} className="rounded-md border border-line bg-white p-5">
                <div className="flex flex-wrap items-baseline justify-between gap-2">
                  <p className="font-semibold text-espresso">{m.name} <span className="font-normal text-roast">&lt;{m.email}&gt;</span></p>
                  <p className="text-xs text-roast">{formatDate(m.createdAt)}</p>
                </div>
                <p className="mt-1 text-sm font-medium text-roast">{m.topic}</p>
                <p className="mt-3 whitespace-pre-wrap text-[0.95rem]">{m.message}</p>
                <div className="mt-4 flex gap-3">
                  <a href={`mailto:${m.email}?subject=${encodeURIComponent(`Re: ${m.topic}`)}`} className="btn btn-primary !min-h-9 !px-4 text-sm">Reply by email</a>
                  <form action={deleteMessageAction}>
                    <input type="hidden" name="id" value={m.id} />
                    <button className="btn !min-h-9 !px-4 text-sm text-[#7a2614] hover:bg-[#f7e1dc]">Delete</button>
                  </form>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>
      <section>
        <div className="flex items-baseline justify-between">
          <h2 className="text-3xl">Subscribers</h2>
          <span className="text-roast">{subs.length}</span>
        </div>
        <a href="/admin/subscribers.csv" className="btn btn-ghost mt-4 w-full text-sm">Download CSV</a>
        <ul className="mt-4 divide-y divide-line rounded-md border border-line bg-white text-sm">
          {subs.length === 0 && <li className="p-4 text-roast">No subscribers yet.</li>}
          {subs.slice().reverse().map((s) => (
            <li key={s.email} className="flex justify-between gap-3 p-3"><span className="truncate">{s.email}</span><span className="shrink-0 text-roast">{formatDate(s.createdAt)}</span></li>
          ))}
        </ul>
      </section>
    </div>
  );
}
