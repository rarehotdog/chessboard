export function Sparkline({ points }: { points: number[] }) {
  const max = Math.max(...points);
  const min = Math.min(...points);
  const range = max - min || 1;
  const coordinates = points
    .map((point, index) => {
      const x = (index / (points.length - 1)) * 100;
      const y = 100 - ((point - min) / range) * 100;
      return `${x},${y}`;
    })
    .join(" ");

  return (
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="sparkline" aria-hidden="true">
      <defs>
        <linearGradient id="spark-fill" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor="rgba(228, 145, 72, 0.6)" />
          <stop offset="100%" stopColor="rgba(228, 145, 72, 0.05)" />
        </linearGradient>
      </defs>
      <polyline fill="none" points={coordinates} stroke="currentColor" strokeWidth="3" />
    </svg>
  );
}
