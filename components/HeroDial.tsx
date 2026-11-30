import Image from "next/image";

// A cup seen from above, framed by an espresso scale dial that fills once on load.
export function HeroDial({ src, alt }: { src: string; alt: string }) {
  const R = 186;
  const ticks = Array.from({ length: 72 }, (_, i) => i * 5);
  const sweep = 290; // degrees: the "shot" filling the dial
  const len = ((2 * Math.PI * R) * sweep) / 360;
  const polar = (deg: number, r: number) => {
    const a = ((deg - 90) * Math.PI) / 180;
    return [200 + r * Math.cos(a), 200 + r * Math.sin(a)];
  };
  const [ex, ey] = polar(sweep, R);
  const arc = `M 200 ${200 - R} A ${R} ${R} 0 1 1 ${ex.toFixed(2)} ${ey.toFixed(2)}`;

  return (
    <div className="relative mx-auto aspect-square w-full max-w-[34rem]">
      <div className="absolute inset-[13%] overflow-hidden rounded-full bg-[radial-gradient(circle,#a8876a,#3b2418)] shadow-[0_30px_60px_-20px_rgb(59_36_24/0.45)]">
        <Image src={src} alt={alt} fill priority sizes="(min-width: 1024px) 34vw, 80vw" className="scale-[1.35] object-cover" />
      </div>
      <svg viewBox="0 0 400 400" className="absolute inset-0 h-full w-full text-espresso" aria-hidden="true">
        {ticks.map((d) => {
          const major = d % 30 === 0;
          const [x1, y1] = polar(d, major ? 196 : 193);
          const [x2, y2] = polar(d, 200);
          return (
            <line key={d} x1={x1} y1={y1} x2={x2} y2={y2} stroke="currentColor" strokeWidth={major ? 1.2 : 0.6} opacity={major ? 0.7 : 0.35} />
          );
        })}
        <circle cx="200" cy="200" r={R} fill="none" stroke="#d8c3a5" strokeWidth="1" />
        <path d={arc} fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" className="dial-arc" style={{ ["--len" as string]: len.toFixed(1) }} />
        <circle cx={ex} cy={ey} r="4" fill="currentColor" className="rise" style={{ animationDelay: "2.3s" }} />
      </svg>
      <p className="rise absolute bottom-[1%] left-0 rounded-full bg-cream/95 px-4 py-2 text-sm text-espresso shadow-sm sm:left-[2%]" style={{ animationDelay: "1.4s" }}>
        <span className="font-semibold">18 g in</span> <span className="text-roast">→</span> <span className="font-semibold">36 g out</span>
      </p>
      <p className="rise absolute right-0 top-[6%] rounded-full bg-espresso px-4 py-2 text-sm font-semibold text-cream sm:right-[3%]" style={{ animationDelay: "2s" }}>
        28 s
      </p>
    </div>
  );
}
