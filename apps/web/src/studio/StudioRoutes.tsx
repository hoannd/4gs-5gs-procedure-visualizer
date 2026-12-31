import "./studio.css";

import { useQuery } from "@tanstack/react-query";
import { Navigate, NavLink, Route, Routes, useParams } from "react-router";

import { type ApiClient, useApiClient } from "../data/api-client";
import { readPerson } from "../data/studio-api";
import type { PersonView } from "../schema/api.gen";
import { BindingSetPage } from "./BindingSetPage";
import { InstancePage } from "./InstancePage";
import { Waiting } from "./ListParts";
import { ManifestPage } from "./ManifestPage";
import { PackListPage } from "./PackListPage";
import { PackPage } from "./PackPage";
import { useReviewMessages } from "./review-messages";
import { ReviewListPage } from "./ReviewListPage";
import type { StudioContent } from "./ScenarioFrame";
import { useStudioMessages } from "./studio-messages";
import { TraceListPage } from "./TraceListPage";
import { TracePage } from "./TracePage";
import { UEPage } from "./UEPage";

interface StudioRoutesProps {
  /** Whether this server has a login service, and so an API. */
  hasLogin: boolean;
  content: StudioContent;
}

/** Studio: the screens of table E5-1. All of them need a login. */
export function StudioRoutes({ hasLogin, content }: StudioRoutesProps) {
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
  return <StudioPages api={api} content={content} />;
}

interface PagesProps {
  api: ApiClient;
  content: StudioContent;
}

function StudioPages({ api, content }: PagesProps) {
  const { data, error, refetch } = useQuery({
    queryKey: ["person"],
    queryFn: () => readPerson(api),
    staleTime: Infinity,
  });
  if (!data) {
    return <Waiting error={error} refetch={refetch} />;
  }
  const props = { api, content, person: data };
  const isReviewerOnly =
    data.roles.includes("reviewer") && !data.roles.includes("trace_custodian");
  return (
    <>
      <StudioNavigation person={data} />
      <Routes>
        <Route path="traces" element={<TraceListPage api={api} />} />
        <Route path="traces/:traceId" element={<TraceRoute api={api} />} />
        <Route
          path="manifests/:manifestId"
          element={<ManifestRoute {...props} />}
        />
        <Route
          path="manifests/:manifestId/ues/:ueId"
          element={<UERoute {...props} />}
        />
        <Route
          path="manifests/:manifestId/instances/:instanceId"
          element={<InstanceRoute {...props} />}
        />
        <Route
          path="bindingsets/:bindingSetId/:screenKey?"
          element={<BindingSetRoute {...props} />}
        />
        <Route path="reviews" element={<ReviewListPage api={api} />} />
        <Route path="packs" element={<PackListPage api={api} />} />
        <Route
          path="packs/:packId/:screenKey?"
          element={<PackRoute {...props} />}
        />
        <Route
          path="*"
          element={
            <Navigate
              to={isReviewerOnly ? "/studio/reviews" : "/studio/traces"}
              replace
            />
          }
        />
      </Routes>
    </>
  );
}

function StudioNavigation({ person }: { person: PersonView }) {
  const messages = useReviewMessages();
  const { tracesTitle } = useStudioMessages();
  const isCustodian = person.roles.includes("trace_custodian");
  if (!isCustodian && !person.roles.includes("reviewer")) {
    return null;
  }
  return (
    <nav className="screens" aria-label={messages.studioPages}>
      {isCustodian && <NavLink to="/studio/traces">{tracesTitle}</NavLink>}
      <NavLink to="/studio/reviews">{messages.reviewsTitle}</NavLink>
      <NavLink to="/studio/packs">{messages.packsTitle}</NavLink>
    </nav>
  );
}

interface RouteProps extends PagesProps {
  person: PersonView;
}

// Each page starts again for another object, so its state never moves over.

function TraceRoute({ api }: { api: ApiClient }) {
  const { traceId = "" } = useParams();
  return <TracePage key={traceId} api={api} traceId={traceId} />;
}

function ManifestRoute({ api, person }: RouteProps) {
  const { manifestId = "" } = useParams();
  return (
    <ManifestPage
      key={manifestId}
      api={api}
      manifestId={manifestId}
      isCustodian={person.roles.includes("trace_custodian")}
    />
  );
}

function UERoute({ api, content, person }: RouteProps) {
  const { manifestId = "", ueId = "" } = useParams();
  return (
    <UEPage
      key={ueId}
      api={api}
      files={content.files}
      manifestId={manifestId}
      ueId={ueId}
      isCustodian={person.roles.includes("trace_custodian")}
    />
  );
}

function InstanceRoute({ api, content, person }: RouteProps) {
  const { manifestId = "", instanceId = "" } = useParams();
  return (
    <InstancePage
      key={instanceId}
      api={api}
      files={content.files}
      manifestId={manifestId}
      instanceId={instanceId}
      isCustodian={person.roles.includes("trace_custodian")}
    />
  );
}

function BindingSetRoute(props: RouteProps) {
  const { bindingSetId = "", screenKey } = useParams();
  return (
    <BindingSetPage
      key={bindingSetId}
      {...props}
      bindingSetId={bindingSetId}
      screenKey={screenKey}
    />
  );
}

function PackRoute(props: RouteProps) {
  const { packId = "", screenKey } = useParams();
  return (
    <PackPage key={packId} {...props} packId={packId} screenKey={screenKey} />
  );
}
