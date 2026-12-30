import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { useBlocker } from "react-router";

import type { ApiClient } from "../data/api-client";
import { FileUpload } from "../data/file-upload";
import { createTrace } from "../data/studio-api";
import type { JobView, TraceClass } from "../schema/api.gen";
import { ApiProblem } from "./ApiProblem";
import { useFormats } from "./format";
import { fillIn, useStudioMessages } from "./studio-messages";
import {
  buildNewTrace,
  createChoice,
  type FileChoice,
  findFileProblem,
} from "./upload-choices";

interface UploadFormProps {
  api: ApiClient;
  /** Called with the job of S1 when the API has all files. */
  onSent: (job: JobView) => void;
}

interface Sending {
  uploads: FileUpload[];
  isActive: boolean;
  error: unknown;
}

/** Ask for the files of one capture session, and send them. */
export function UploadForm({ api, onSent }: UploadFormProps) {
  const messages = useStudioMessages();
  const [choices, setChoices] = useState<FileChoice[]>([]);
  const [traceClass, setTraceClass] = useState<TraceClass | null>(null);
  const [sending, setSending] = useState<Sending | null>(null);
  const abort = useRef<AbortController | null>(null);
  useEffect(
    () => () => {
      abort.current?.abort();
    },
    [],
  );

  const isActive = sending?.isActive ?? false;
  const fileProblem = findFileProblem(choices, messages);

  const send = async (uploads: FileUpload[], chosenClass: TraceClass) => {
    const controller = new AbortController();
    abort.current = controller;
    setSending({ uploads, isActive: true, error: null });
    try {
      const uploadIds: string[] = [];
      for (const upload of uploads) {
        uploadIds.push(await upload.run(api, controller.signal));
      }
      const job = await createTrace(
        api,
        buildNewTrace(chosenClass, choices, uploadIds),
      );
      setSending(null);
      setChoices([]);
      setTraceClass(null);
      onSent(job);
    } catch (error) {
      if (!controller.signal.aborted) {
        setSending({ uploads, isActive: false, error });
      }
    }
  };

  const change = (index: number, changes: Partial<FileChoice>) => {
    setChoices(
      choices.map((choice, place) =>
        place === index ? { ...choice, ...changes } : choice,
      ),
    );
  };

  return (
    <section className="upload" aria-labelledby="upload-title">
      <h2 id="upload-title">{messages.uploadTitle}</h2>
      <LeaveGuard isActive={isActive} />
      <form
        onSubmit={(event) => {
          event.preventDefault();
          if (traceClass !== null && fileProblem === null) {
            const uploads =
              // After an error, the files that are there stay there.
              sending?.uploads ??
              choices.map(({ file }) => new FileUpload(file));
            void send(uploads, traceClass);
          }
        }}
      >
        <fieldset disabled={isActive}>
          <FilePicker
            onPick={(files) => {
              setSending(null);
              setChoices([...choices, ...files.map(createChoice)]);
            }}
          />
          <p className="muted">{messages.oneSession}</p>
          {choices.length > 0 && (
            <>
              <FileTable
                choices={choices}
                onChange={change}
                onRemove={(index) => {
                  setSending(null);
                  setChoices(choices.toSpliced(index, 1));
                }}
              />
              <p className="muted">{messages.clockHint}</p>
              {fileProblem !== null && (
                <p className="notice" role="alert">
                  {fileProblem}
                </p>
              )}
              <ClassChoice value={traceClass} onChange={setTraceClass} />
              <button
                type="submit"
                className="main-action"
                disabled={fileProblem !== null}
              >
                {sending ? messages.tryAgain : messages.upload}
              </button>
            </>
          )}
        </fieldset>
      </form>
      {sending && (
        <ul className="uploads">
          {sending.uploads.map((upload) => (
            <UploadLine key={upload.file.name} upload={upload} />
          ))}
        </ul>
      )}
      {sending && !isActive && <ApiProblem error={sending.error} />}
    </section>
  );
}

function FilePicker({ onPick }: { onPick: (files: File[]) => void }) {
  const messages = useStudioMessages();
  const [isOver, setIsOver] = useState(false);
  return (
    <label
      className="file-picker"
      data-over={isOver || undefined}
      onDragOver={(event) => {
        event.preventDefault();
        setIsOver(true);
      }}
      onDragLeave={() => {
        setIsOver(false);
      }}
      onDrop={(event) => {
        event.preventDefault();
        setIsOver(false);
        // A label does not know that its field set is disabled.
        if (!event.currentTarget.matches(":disabled *")) {
          onPick([...event.dataTransfer.files]);
        }
      }}
    >
      {messages.chooseFiles}
      <input
        type="file"
        multiple
        accept=".pcap,.pcapng,.cap"
        onChange={(event) => {
          onPick([...(event.target.files ?? [])]);
          // The same file can be chosen again after its line is removed.
          event.target.value = "";
        }}
      />
    </label>
  );
}

interface FileTableProps {
  choices: readonly FileChoice[];
  onChange: (index: number, changes: Partial<FileChoice>) => void;
  onRemove: (index: number) => void;
}

function FileTable({ choices, onChange, onRemove }: FileTableProps) {
  const messages = useStudioMessages();
  const formats = useFormats();
  return (
    <div className="table-box">
      <table>
        <thead>
          <tr>
            <th>{messages.file}</th>
            <th className="number">{messages.size}</th>
            <th>{messages.capturePoint}</th>
            <th>{messages.clockOffset}</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {choices.map(({ file, capturePoint, clockOffset }, index) => (
            // Two files can have the same name until the person corrects it.
            <tr key={`${String(index)} ${file.name}`}>
              <td>{file.name}</td>
              <td className="number">{formats.size(file.size)}</td>
              <td>
                <input
                  required
                  pattern=".*\S.*"
                  aria-label={`${messages.capturePoint}, ${file.name}`}
                  placeholder={messages.capturePointHint}
                  value={capturePoint}
                  onChange={(event) => {
                    onChange(index, { capturePoint: event.target.value });
                  }}
                />
              </td>
              <td>
                <input
                  type="number"
                  step="any"
                  aria-label={`${messages.clockOffset}, ${file.name}`}
                  value={clockOffset}
                  onChange={(event) => {
                    onChange(index, { clockOffset: event.target.value });
                  }}
                />
              </td>
              <td>
                <button
                  type="button"
                  aria-label={fillIn(messages.removeFile, file.name)}
                  onClick={() => {
                    onRemove(index);
                  }}
                >
                  ×
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

interface ClassChoiceProps {
  value: TraceClass | null;
  onChange: (value: TraceClass) => void;
}

function ClassChoice({ value, onChange }: ClassChoiceProps) {
  const messages = useStudioMessages();
  return (
    <fieldset className="class-choice">
      <legend>{messages.traceClass}</legend>
      {(["lab", "real"] as const).map((name) => (
        <label key={name}>
          <input
            type="radio"
            name="trace-class"
            required
            // The API refuses a real trace, and an upload can take an hour.
            disabled={name === "real"}
            checked={value === name}
            onChange={() => {
              onChange(name);
            }}
          />
          {messages[`class${name}`]}
        </label>
      ))}
      <p className="muted">
        {messages.classWarning} {messages.realNotYet}
      </p>
    </fieldset>
  );
}

function UploadLine({ upload }: { upload: FileUpload }) {
  const messages = useStudioMessages();
  const formats = useFormats();
  const { phase, done } = useSyncExternalStore(
    upload.subscribe,
    upload.getProgress,
  );
  const { name, size } = upload.file;
  return (
    <li data-phase={phase}>
      <span>{name}</span>
      <progress
        aria-label={fillIn(messages.progressOf, name)}
        max={size}
        value={done}
      />
      <span className="muted">
        {formats.size(done)} / {formats.size(size)}
      </span>
      <span role="status">{messages[`phase${phase}`]}</span>
      {phase === "broken" && (
        <button type="button" onClick={upload.retryNow}>
          {messages.continueNow}
        </button>
      )}
    </li>
  );
}

/** Ask before the person leaves, because the upload lives in this page. */
function LeaveGuard({ isActive }: { isActive: boolean }) {
  const messages = useStudioMessages();
  const blocker = useBlocker(
    ({ currentLocation, nextLocation }) =>
      isActive && currentLocation.pathname !== nextLocation.pathname,
  );
  useEffect(() => {
    if (!isActive) return;
    const warn = (event: BeforeUnloadEvent) => {
      event.preventDefault();
    };
    window.addEventListener("beforeunload", warn);
    return () => {
      window.removeEventListener("beforeunload", warn);
    };
  }, [isActive]);
  if (blocker.state !== "blocked") {
    return null;
  }
  return (
    <div className="notice" role="alert">
      <p>{messages.leaveWarning}</p>
      <button type="button" onClick={blocker.reset}>
        {messages.stay}
      </button>{" "}
      <button type="button" onClick={blocker.proceed}>
        {messages.leave}
      </button>
    </div>
  );
}
