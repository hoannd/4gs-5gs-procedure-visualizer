import { useQuery } from "@tanstack/react-query";

import { usePublication } from "../data/publication";
import { useTranslation } from "../ui/messages";
import { makeAnnotationsQuery } from "./message-queries";

interface PackNotesProps {
  packId: string;
  /** The full key of the step, such as `4g/3a/main/s2`. */
  step: string;
  messageKey: string | null;
}

/** What people wrote about this step or this message of the trace (E.4.8). */
export function PackNotes({ packId, step, messageKey }: PackNotesProps) {
  const { source } = usePublication();
  const { messages } = useTranslation();
  const { data } = useQuery(makeAnnotationsQuery(source, packId));
  const targets = [`step:${step}`, `message:${messageKey ?? ""}`];
  const notes = (data ?? []).filter((item) => targets.includes(item.target));
  if (notes.length === 0) {
    return null;
  }
  return (
    <section className="popup-notes">
      <h4>{messages.packNotes}</h4>
      {notes.map((note, index) => (
        <blockquote key={index}>
          <p>{note.text}</p>
          <footer>
            {note.author}
            {note.origin === "ai_draft" &&
              `, ${messages.notedByAI.replace("{}", note.accepted_by ?? "")}`}
          </footer>
        </blockquote>
      ))}
    </section>
  );
}
