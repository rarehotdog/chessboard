import type { SignalActionDisplay, SignalActionInternal } from "@chessboard/contracts";

export function ActionBadge({
  displayAction,
  internalAction
}: {
  displayAction: SignalActionDisplay;
  internalAction?: SignalActionInternal;
}) {
  return (
    <div className="action-badge">
      <span className={`signal-pill signal-pill--${displayAction}`}>{displayAction}</span>
      {internalAction ? <span className="action-badge__detail">{internalAction}</span> : null}
    </div>
  );
}
