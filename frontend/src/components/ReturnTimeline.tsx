const STEPS = ["REQUESTED","LABEL_ISSUED","ITEM_RECEIVED","REFUND_INITIATED","REFUND_COMPLETED"];

export function ReturnTimeline({ currentStatus }: { currentStatus: string }) {
  const idx = STEPS.indexOf(currentStatus);
  return (
    <div className="flex items-center gap-2 w-full">
      {STEPS.map((step, i) => (
        <div key={step} className="flex items-center gap-2 flex-1">
          <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold
            ${i <= idx ? "bg-emerald-500 text-white" : "bg-zinc-700 text-zinc-400"}`}>
            {i + 1}
          </div>
          <span className={`text-xs hidden sm:block ${i <= idx ? "text-emerald-400" : "text-zinc-500"}`}>
            {step.replace(/_/g, " ")}
          </span>
          {i < STEPS.length - 1 && (
            <div className={`h-0.5 flex-1 ${i < idx ? "bg-emerald-500" : "bg-zinc-700"}`} />
          )}
        </div>
      ))}
    </div>
  );
}