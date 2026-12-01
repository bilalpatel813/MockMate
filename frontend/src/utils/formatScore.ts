export function formatScore(score: number): string {
  const clamped = Math.max(0, Math.min(100, Math.round(score)));
  return `${clamped}%`;
}