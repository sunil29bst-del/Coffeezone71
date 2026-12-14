import type { Metadata } from "next";
import { Suspense } from "react";
import { ContactForm } from "@/components/ContactForm";
import { PageIntro } from "@/components/PageIntro";
import { SocialLinks } from "@/components/Social";

export const metadata: Metadata = {
  title: "Contact",
  description: "Contact Sunil at Coffeezone71 for business inquiries, brand collaborations, barista training and media.",
  alternates: { canonical: "/contact" },
};

const ways = [
  { title: "Business inquiries", text: "Coffee shops, roasters and equipment brands: consulting, menu development and content." },
  { title: "Collaborations", text: "Sponsored videos, product reviews, YouTube, Instagram and TikTok partnerships, and creator collabs." },
  { title: "Barista training", text: "One-to-one or team sessions on espresso, milk, latte art and bar workflow." },
];

export default function ContactPage() {
  return (
    <>
      <PageIntro title="Let's talk coffee." lede="Questions, collaborations or training: send a message and I'll reply by email, usually within two working days." />
      <section className="wrap grid gap-16 pb-24 lg:grid-cols-12">
        <div className="lg:col-span-7">
          <Suspense>
            <ContactForm />
          </Suspense>
        </div>
        <aside className="lg:col-span-4 lg:col-start-9">
          <ul className="space-y-8">
            {ways.map((w) => (
              <li key={w.title} className="border-t border-line pt-6">
                <h2 className="text-2xl">{w.title}</h2>
                <p className="mt-2 text-charcoal/75">{w.text}</p>
              </li>
            ))}
          </ul>
          <div className="mt-10 border-t border-line pt-6">
            <h2 className="text-2xl">Follow along</h2>
            <SocialLinks withHandles className="mt-4 text-espresso" />
          </div>
        </aside>
      </section>
    </>
  );
}
