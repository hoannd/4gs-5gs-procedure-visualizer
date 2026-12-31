import { useInfiniteQuery, useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { Link, useNavigate } from "react-router";

import type { ApiClient } from "../data/api-client";
import type { StaticDataSource } from "../data/static-data-source";
import { createInstance, listTimeline } from "../data/studio-api";
import type { MessageRecord } from "../schema/api.gen";
import { useTranslation } from "../ui/messages";
import { OUTCOME_CLASSES, type OutcomeClass } from "../ui/outcome";
import { ApiProblem } from "./ApiProblem";
import { useFormats } from "./format";
import { MoreButton, Waiting } from "./ListParts";
import { widenRange } from "./outcome";
import { useReviewMessages } from "./review-messages";
import { useActiveVariants } from "./ScenarioFrame";
import {
  buildInstanceLink,
  buildManifestLink,
  getNumber,
} from "./studio-links";
import { fillIn } from "./studio-messages";
import { getMessageKey, TimelineTable } from "./TimelineTable";

interface UEPageProps {
  api: ApiClient;
  files: StaticDataSource;
  manifestId: string;
  ueId: string;
  isCustodian: boolean;
}

interface MessageRange {
  start: MessageRecord | null;
  end: MessageRecord | null;
}

/** The timeline of one UE, and the way to make an instance by hand. */
export function UEPage(props: UEPageProps) {
  const { api, files, manifestId, ueId, isCustodian } = props;
  const messages = useReviewMessages();
  const [name, setName] = useState("");
  const [range, setRange] = useState<MessageRange>({ start: null, end: null });
  // The names of the interfaces come from the messages that are here.
  const [names, setNames] = useState<readonly string[]>([]);
  const timeline = useInfiniteQuery({
    queryKey: ["timeline", ueId, name],
    queryFn: ({ pageParam }) =>
      listTimeline(
        api,
        ueId,
        { interface: name, start: null, end: null },
        pageParam,
      ),
    initialPageParam: null as string | null,
    getNextPageParam: (page) => page.next_cursor,
    placeholderData: (previous) => previous,
  });
  const items = timeline.data?.pages.flatMap((page) => page.items);
  const found = new Set([
    ...names,
    ...(items ?? []).flatMap(({ message }) => message.interface ?? []),
  ]);
  if (found.size > names.length) {
    setNames([...found].toSorted());
  }
  return (
    <div className="studio">
      <title>{`UE ${getNumber(ueId)} · PSIM Studio`}</title>
      <Link to={buildManifestLink(manifestId)}>{messages.backToManifest}</Link>
      <h1>{`UE ${getNumber(ueId)}`}</h1>
      {isCustodian && (
        <ManualInstanceForm
          api={api}
          files={files}
          manifestId={manifestId}
          ueId={ueId}
          range={range}
        />
      )}
      <section aria-labelledby="timeline-title">
        <h2 id="timeline-title">{messages.timelineTitle}</h2>
        <div className="filters">
          <label>
            {messages.interface}
            <select
              value={name}
              onChange={(event) => {
                setName(event.target.value);
              }}
            >
              <option value="">{messages.anyInterface}</option>
              {names.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>
          </label>
        </div>
        {items ? (
          <TimelineTable
            titleId="timeline-title"
            items={items}
            {...(isCustodian && {
              renderActions: (message: MessageRecord) => (
                <RangeButtons
                  message={message}
                  range={range}
                  onChange={setRange}
                />
              ),
            })}
          />
        ) : (
          <Waiting error={timeline.error} refetch={timeline.refetch} />
        )}
        <MoreButton {...timeline} />
      </section>
    </div>
  );
}

interface RangeButtonsProps {
  message: MessageRecord;
  range: MessageRange;
  onChange: (range: MessageRange) => void;
}

function RangeButtons({ message, range, onChange }: RangeButtonsProps) {
  const messages = useReviewMessages();
  const key = getMessageKey(message);
  const isChosen = (item: MessageRecord | null) =>
    item !== null && getMessageKey(item) === key;
  return (
    <span className="range-buttons">
      <button
        type="button"
        aria-pressed={isChosen(range.start)}
        aria-label={fillIn(messages.setStartOf, key)}
        onClick={() => {
          onChange({ ...range, start: message });
        }}
      >
        {messages.setStart}
      </button>
      <button
        type="button"
        aria-pressed={isChosen(range.end)}
        aria-label={fillIn(messages.setEndOf, key)}
        onClick={() => {
          onChange({ ...range, end: message });
        }}
      >
        {messages.setEnd}
      </button>
    </span>
  );
}

interface ManualInstanceFormProps {
  api: ApiClient;
  files: StaticDataSource;
  manifestId: string;
  ueId: string;
  range: MessageRange;
}

/** For a procedure that S6 did not find (E.5.3). */
function ManualInstanceForm(props: ManualInstanceFormProps) {
  const { api, files, manifestId, ueId, range } = props;
  const messages = useReviewMessages();
  const { pickText } = useTranslation();
  const formats = useFormats();
  const navigate = useNavigate();
  const [variantKey, setVariantKey] = useState("");
  const [outcome, setOutcome] = useState<OutcomeClass>("success");
  const [detail, setDetail] = useState("normal");
  const variants = useActiveVariants(files);
  const create = useMutation({
    mutationFn: (chosen: { start: number; end: number }) => {
      const { start, end } = widenRange(chosen.start, chosen.end);
      return createInstance(api, {
        ue_id: ueId,
        variant_key: variantKey,
        t_start: start,
        t_end: end,
        outcome: `${outcome}::${detail.trim()}`,
      });
    },
    onSuccess: (instance) =>
      navigate(buildInstanceLink(manifestId, instance.instance_id)),
  });
  const { start, end } = range;
  const isWrongRange = start !== null && end !== null && end.ts < start.ts;
  const isReady =
    start !== null &&
    end !== null &&
    !isWrongRange &&
    variantKey !== "" &&
    detail.trim() !== "";
  const describe = (message: MessageRecord | null) =>
    message === null
      ? messages.notChosen
      : `${getMessageKey(message)} ${message.msg_name ?? message.msg_type}, ${formats.clock(message.ts)}`;
  return (
    <details className="panel">
      <summary>{messages.manualTitle}</summary>
      <p className="muted">{messages.manualHint}</p>
      <ul>
        <li>{fillIn(messages.startsAt, describe(start))}</li>
        <li>{fillIn(messages.endsAt, describe(end))}</li>
      </ul>
      {isWrongRange && <p className="notice">{messages.wrongRange}</p>}
      <div className="filters">
        <label>
          {messages.variant}
          <select
            value={variantKey}
            onChange={(event) => {
              setVariantKey(event.target.value);
            }}
          >
            <option value="" />
            {variants.data?.map((item) => (
              <option key={item.variant} value={item.variant}>
                {`${item.variant} ${pickText(item.title)}`}
              </option>
            ))}
          </select>
        </label>
        <label>
          {messages.outcome}
          <select
            value={outcome}
            onChange={(event) => {
              setOutcome(event.target.value as OutcomeClass);
            }}
          >
            {OUTCOME_CLASSES.map((item) => (
              <option key={item} value={item}>
                {messages[`outcome${item}`]}
              </option>
            ))}
          </select>
        </label>
        <label>
          {messages.outcomeDetail}
          <input
            value={detail}
            maxLength={80}
            onChange={(event) => {
              setDetail(event.target.value);
            }}
          />
        </label>
      </div>
      {variants.error && (
        <Waiting error={variants.error} refetch={variants.refetch} />
      )}
      {create.error && <ApiProblem error={create.error} />}
      <button
        type="button"
        disabled={!isReady || create.isPending}
        onClick={() => {
          if (start && end) {
            create.mutate({ start: start.ts, end: end.ts });
          }
        }}
      >
        {messages.create}
      </button>
    </details>
  );
}
