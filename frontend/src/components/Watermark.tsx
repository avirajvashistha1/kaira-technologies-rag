const WATERMARK_TEXT = 'Kaira Technologies Pvt Ltd.';
const TILE_COUNT = 48;

function Watermark() {
  return (
    <div className="pointer-events-none fixed inset-0 z-0 overflow-hidden select-none">
      <div
        className="absolute left-1/2 top-1/2 grid -translate-x-1/2 -translate-y-1/2 -rotate-[30deg] grid-cols-4 gap-x-20 gap-y-16"
        style={{ width: '200vw', height: '200vh' }}
      >
        {Array.from({ length: TILE_COUNT }).map((_, index) => (
          <span
            key={index}
            className="flex items-center justify-center whitespace-nowrap text-2xl font-bold uppercase tracking-widest text-white/[0.04]"
          >
            {WATERMARK_TEXT}
          </span>
        ))}
      </div>
    </div>
  );
}

export default Watermark;
