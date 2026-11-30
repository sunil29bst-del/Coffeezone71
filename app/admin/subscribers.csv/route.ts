import { getSubscribers } from "@/lib/store";

// Protected by middleware (matches /admin/*).
export async function GET() {
  const subs = await getSubscribers();
  const csv = ["email,subscribed_at", ...subs.map((s) => `"${s.email.replace(/"/g, '""')}",${s.createdAt}`)].join("\n");
  return new Response(csv, {
    headers: { "Content-Type": "text/csv; charset=utf-8", "Content-Disposition": 'attachment; filename="coffeezone71-subscribers.csv"' },
  });
}
