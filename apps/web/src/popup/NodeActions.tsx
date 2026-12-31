import type { MessageDetail } from "../schema/message-detail-1.gen";
import { useTranslation } from "../ui/messages";
import { getByteRange, type TreeItem } from "./ie-tree";
import { readDraggedBytes, writeBranch, writeBytes } from "./node-text";
import { hasRealData, useCopying } from "./use-copying";

interface NodeActionsProps {
  detail: MessageDetail;
  selected: TreeItem | null;
  /** `null` when the node is not in an IE of the entry. */
  onShowInSpec: (() => void) | null;
}

/** What a person can do with the chosen node (table E4-10). */
export function NodeActions(props: NodeActionsProps) {
  const { detail, selected, onShowInSpec } = props;
  const { messages } = useTranslation();
  const { copy, notice } = useCopying();
  const content = { isRealData: hasRealData(detail) };
  const field = selected?.node.field;
  return (
    <div
      className="popup-actions"
      role="group"
      aria-label={messages.nodeActions}
      onMouseDown={(event) => {
        // A press on a button must not clear the bytes that a drag chose.
        event.preventDefault();
      }}
    >
      <button
        type="button"
        disabled={!selected}
        onClick={() => {
          copy(selected?.node.label ?? "", content);
        }}
      >
        {messages.copyLabel}
      </button>
      <button
        type="button"
        disabled={!selected}
        onClick={() => {
          copy(selected ? writeBranch(selected) : "", content);
        }}
      >
        {messages.copyBranch}
      </button>
      <button
        type="button"
        disabled={!field}
        onClick={() => {
          copy(field ?? "");
        }}
      >
        {messages.copyField}
      </button>
      <button
        type="button"
        onClick={() => {
          const dragged = readDraggedBytes();
          copy(
            dragged
              ? writeBytes(detail, dragged)
              : writeBytes(
                  detail,
                  // Without a node that has bytes, the whole message.
                  (selected && getByteRange(selected.node)) ?? detail.pdu,
                ),
            content,
          );
        }}
      >
        {messages.copyBytes}
      </button>
      <button
        type="button"
        disabled={onShowInSpec === null}
        onClick={() => {
          onShowInSpec?.();
        }}
      >
        {messages.showInSpec}
      </button>
      <span role="status">{notice}</span>
    </div>
  );
}
