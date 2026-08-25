export function WatermarkedPlayer({
  src,
  showWatermark,
}: {
  src: string | null;
  showWatermark: boolean;
}) {
  return (
    <div className="card group relative aspect-video overflow-hidden shadow-glow">
      {src ? (
        <video src={src} controls className="h-full w-full object-contain" />
      ) : (
        <div className="flex h-full w-full items-center justify-center text-muted">Preview not ready yet</div>
      )}

      {showWatermark && (
        <div className="pointer-events-none absolute inset-0 flex select-none items-center justify-center">
          <span className="rotate-[-24deg] text-2xl font-bold uppercase tracking-widest text-white/20 md:text-4xl">
            RelocAI Preview
          </span>
        </div>
      )}
    </div>
  );
}
