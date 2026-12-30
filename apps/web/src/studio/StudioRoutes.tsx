import "./studio.css";

import { Navigate, Route, Routes, useParams } from "react-router";

import { type ApiClient, useApiClient } from "../data/api-client";
import { useStudioMessages } from "./studio-messages";
import { TraceListPage } from "./TraceListPage";
import { TracePage } from "./TracePage";

interface StudioRoutesProps {
  /** Whether this server has a login service, and so an API. */
  hasLogin: boolean;
}

/** Studio: the screens of table E5-1. All of them need a login. */
export function StudioRoutes({ hasLogin }: StudioRoutesProps) {
  const messages = useStudioMessages();
  const api = useApiClient();
  if (api === null) {
    return (
      <section className="problem">
        <title>Studio · PSIM</title>
        <h1>Studio</h1>
        <p>{hasLogin ? messages.loginNeeded : messages.noLoginService}</p>
      </section>
    );
  }
  return (
    <Routes>
      <Route path="traces" element={<TraceListPage api={api} />} />
      <Route path="traces/:traceId" element={<TraceRoute api={api} />} />
      <Route path="*" element={<Navigate to="/studio/traces" replace />} />
    </Routes>
  );
}

function TraceRoute({ api }: { api: ApiClient }) {
  const { traceId = "" } = useParams();
  return <TracePage key={traceId} api={api} traceId={traceId} />;
}
