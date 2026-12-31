import { useInfiniteQuery } from "@tanstack/react-query";
import { Link } from "react-router";

import type { ApiClient } from "../data/api-client";
import { listPacks } from "../data/studio-api";
import { describeOutcome } from "../ui/outcome";
import { useFormats } from "./format";
import { MoreButton, Waiting } from "./ListParts";
import { useReviewMessages } from "./review-messages";
import { buildPackLink } from "./studio-links";

/** All packs that the person may know, also those without a publication. */
export function PackListPage({ api }: { api: ApiClient }) {
  const messages = useReviewMessages();
  const formats = useFormats();
  const packs = useInfiniteQuery({
    queryKey: ["packs"],
    queryFn: ({ pageParam }) => listPacks(api, null, pageParam),
    initialPageParam: null as string | null,
    getNextPageParam: (page) => page.next_cursor,
  });
  const lines = packs.data?.pages.flatMap((page) => page.items);
  return (
    <div className="studio">
      <title>{`${messages.packsTitle} · PSIM Studio`}</title>
      <h1 id="packs-title">{messages.packsTitle}</h1>
      {!lines ? (
        <Waiting error={packs.error} refetch={packs.refetch} />
      ) : lines.length === 0 ? (
        <p>{messages.noPacks}</p>
      ) : (
        <div className="table-box">
          <table aria-labelledby="packs-title">
            <thead>
              <tr>
                <th>{messages.pack}</th>
                <th>{messages.variant}</th>
                <th>{messages.outcome}</th>
                <th>{messages.label}</th>
                <th>{messages.packStatus}</th>
                <th>{messages.preparedBy}</th>
                <th>{messages.approvedBy}</th>
                <th>{messages.approvedAt}</th>
              </tr>
            </thead>
            <tbody>
              {lines.map((line) => (
                <tr key={line.pack.pack_id}>
                  <td>
                    <Link to={buildPackLink(line.pack.pack_id)}>
                      {line.pack.pack_id}
                    </Link>
                  </td>
                  <td>{line.variant_key ?? messages.unknownVariant}</td>
                  <td>
                    {line.outcome && describeOutcome(line.outcome, messages)}
                  </td>
                  <td>{line.label}</td>
                  <td>
                    {messages[`pack${line.pack.status}`]}{" "}
                    {line.is_default && (
                      <span className="tag">{messages.isDefault}</span>
                    )}
                    {line.pack.privacy_profile === "raw" && (
                      <div data-warning>{messages.profileraw}</div>
                    )}
                  </td>
                  <td>{line.pack.prepared_by}</td>
                  <td>{line.pack.approved_by}</td>
                  <td>{formats.time(line.pack.approved_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <MoreButton {...packs} />
    </div>
  );
}
