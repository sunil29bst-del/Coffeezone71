import Image from "next/image";

// Article/video imagery with a warm fallback tone while loading.
export function Cover({
  src,
  alt,
  sizes,
  priority,
  className = "",
  imgClassName = "",
}: {
  src: string;
  alt: string;
  sizes: string;
  priority?: boolean;
  className?: string;
  imgClassName?: string;
}) {
  return (
    <div className={`relative overflow-hidden bg-[linear-gradient(135deg,#d8c3a5,#a8876a_60%,#3b2418)] ${className}`}>
      <Image src={src} alt={alt} fill sizes={sizes} priority={priority} className={`object-cover ${imgClassName}`} />
    </div>
  );
}
