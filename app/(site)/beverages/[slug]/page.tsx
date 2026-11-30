import { articleRoute } from "@/lib/article-route";

const route = articleRoute("beverage");
export const generateStaticParams = route.generateStaticParams;
export const generateMetadata = route.generateMetadata;
export const dynamicParams = true;
export default route.Page;
