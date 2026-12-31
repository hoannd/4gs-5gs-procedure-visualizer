import { useInfiniteQuery } from "@tanstack/react-query";
import { Link } from "react-router";

import type { ApiClient } from "../data/api-client";
import { listBindingSets } from "../data/studio-api";
import { describeOutcome } from "../ui/outcome";
import { useFormats } from "./format";
import { MoreButton, Waiting } from "./ListParts";
import { useReviewMessages } from "./review-messages";
import { buildBindingSetLink } from "./studio-links";

/** The bindings that wait for the reviewer, the oldest first (E.5.6). */
export function ReviewListPage({ api }: { api: ApiClient }) {
  const messages = useReviewMessages();
  const formats = useFormats();
  const reviews = useInfiniteQuery({
    queryKey: ["reviews"],
    queryFn: ({ pageParam }) => listBindingSets(api, pageParam),
    initialPageParam: null as string | null,
    getNextPageParam: (page) => page.next_cursor,
  });
  const lines = reviews.data?.pages.flatMap((page) => page.items);
  return (
    <div className="studio">
      <title>{`${messages.reviewsTitle} · PSIM Studio`}</title>
      <h1 id="reviews-title">{messages.reviewsTitle}</h1>
      {!lines ? (
        <Waiting error={reviews.error} refetch={reviews.refetch} />
      ) : lines.length === 0 ? (
        <p>{messages.noReviews}</p>
      ) : (
        <div className="table-box">
          <table aria-labelledby="reviews-title">
            <thead>
              <tr>
                <th>{messages.variant}</th>
                <th>{messages.outcome}</th>
                <th>{messages.preparedBy}</th>
                <th>{messages.waitsSince}</th>
                <th className="number">{messages.weakSteps}</th>
              </tr>
            </thead>
            <tbody>
              {lines.map((line) => (
                <tr key={line.binding_set_id}>
                  <td>
                    <Link to={buildBindingSetLink(line.binding_set_id)}>
                      {line.variant_key}
                    </Link>
                    <div className="muted">
                      <code>{line.binding_set_id}</code>
                    </div>
                  </td>
                  <td>{describeOutcome(line.outcome, messages)}</td>
                  <td>
                    {line.review.prepared_by.name ??
                      line.review.prepared_by.subject}
                  </td>
                  <td>{formats.time(line.review.submitted_at)}</td>
                  <td className="number">
                    {formats.number(line.steps_to_confirm)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <MoreButton {...reviews} />
    </div>
  );
}
