export type Section = "blog" | "knowledge" | "academy" | "beverage";
export type Level = "Beginner" | "Intermediate" | "Advanced";

export interface BeverageInfo {
  ingredients: string[];
  ratio?: string;
  cup?: string;
  time?: string;
  facts: string[];
}

export interface Article {
  id: string;
  slug: string;
  section: Section;
  title: string;
  excerpt: string;
  body: string; // Markdown
  category: string;
  cover: string;
  coverAlt?: string;
  videoId?: string;
  level?: Level;
  order?: number; // position within knowledge/academy sequences
  tags: string[];
  featured?: boolean;
  trending?: boolean;
  status: "published" | "draft";
  publishedAt: string; // ISO date
  updatedAt: string;
  beverage?: BeverageInfo;
}

export interface Video {
  id: string; // YouTube video id
  title: string;
  kind: "long" | "short";
  category: "Education" | "Barista Tutorials" | "Latte Art" | "Coffee Culture" | "Vlog";
  publishedAt: string;
  duration?: string;
  featured?: boolean;
}

export interface Subscriber {
  email: string;
  createdAt: string;
}

export interface Message {
  id: string;
  name: string;
  email: string;
  topic: string;
  message: string;
  createdAt: string;
}
