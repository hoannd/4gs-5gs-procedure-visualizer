import { useMutation } from "@tanstack/react-query";
import { useState } from "react";

import type { ApiClient } from "../data/api-client";
import { returnBindingSet } from "../data/studio-api";
import type { JobView } from "../schema/api.gen";
import { ApiProblem } from "./ApiProblem";
import { useReviewMessages } from "./review-messages";

interface ReturnFormProps {
  api: ApiClient;
  bindingSetId: string;
  /** A return withdraws the pack that nobody published yet. */
  hasPack: boolean;
  onDecided: (job: JobView) => void;
}

/** Send the bindings back. The person who prepared them needs a reason. */
export function ReturnForm(props: ReturnFormProps) {
  const { api, bindingSetId, hasPack, onDecided } = props;
  const messages = useReviewMessages();
  const [comment, setComment] = useState("");
  const giveBack = useMutation({
    mutationFn: () => returnBindingSet(api, bindingSetId, comment.trim()),
    onSuccess: onDecided,
  });
  return (
    <section className="panel" aria-labelledby="return-title">
      <h2 id="return-title">{messages.returnTitle}</h2>
      {hasPack && <p>{messages.returnClosesPack}</p>}
      <label>
        {messages.comment}
        <textarea
          rows={3}
          maxLength={500}
          value={comment}
          onChange={(event) => {
            setComment(event.target.value);
          }}
        />
      </label>
      {giveBack.error && <ApiProblem error={giveBack.error} />}
      <button
        type="button"
        disabled={comment.trim() === "" || giveBack.isPending}
        onClick={() => {
          giveBack.mutate();
        }}
      >
        {messages.returnBindings}
      </button>
    </section>
  );
}
