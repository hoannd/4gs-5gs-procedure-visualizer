import { useQueryClient } from "@tanstack/react-query";
import { lazy, Suspense, useMemo } from "react";
import { Navigate, Outlet, type RouteObject, useParams } from "react-router";

import { CALLBACK_PATH } from "../data/login-flow";
import { openStaticRoot } from "../data/open-static-root";
import { useTranslation } from "../ui/messages";
import { type Generation, usePreferences } from "../ui/preferences";
import { App, PublishedPages } from "./App";
import { RouteError } from "./ErrorMessage";
import { NotFoundPage } from "./NotFoundPage";
import { useAppConfig, useLogin } from "./use-login";

const HomePage = lazy(async () => ({
  default: (await import("../home/HomePage")).HomePage,
}));
const ScenarioPage = lazy(async () => ({
  default: (await import("../scenario/ScenarioPage")).ScenarioPage,
}));
const ComparePage = lazy(async () => ({
  default: (await import("../scenario/ComparePage")).ComparePage,
}));
const StudioRoutes = lazy(async () => ({
  default: (await import("../studio/StudioRoutes")).StudioRoutes,
}));

function isGeneration(value: string | undefined): value is Generation {
  return value === "4g" || value === "5g";
}

function LastHome() {
  const generation = usePreferences((state) => state.generation);
  return <Navigate to={`/h/${generation}`} replace />;
}

/** Go back to the page that was open before the login. */
function LoginReturn() {
  const { data: login } = useLogin();
  return <Navigate to={login?.returnTo ?? "/"} replace />;
}

function HomeRoute() {
  const { generation } = useParams();
  return isGeneration(generation) ? (
    <HomePage generation={generation} />
  ) : (
    <NotFoundPage />
  );
}

function ScenarioRoute() {
  const { generation, variantId = "", screenKey = "" } = useParams();
  return isGeneration(generation) ? (
    <ScenarioPage
      key={`${generation}/${variantId}`}
      generation={generation}
      variantId={variantId}
      screenKey={screenKey}
    />
  ) : (
    <NotFoundPage />
  );
}

function CompareRoute() {
  const { generation, variantId = "" } = useParams();
  return isGeneration(generation) ? (
    <ComparePage generation={generation} variantId={variantId} />
  ) : (
    <NotFoundPage />
  );
}

function StudioRoute() {
  const { data: config } = useAppConfig();
  const { data: login } = useLogin();
  const client = useQueryClient();
  const content = useMemo(
    () =>
      config &&
      login && {
        files: openStaticRoot(config, login.session, client),
        hasSpecIEs: config.hasSpecIEs,
      },
    [config, login, client],
  );
  // `ConfiguredApp` shows this page only when it has both.
  return (
    config &&
    content && (
      <StudioRoutes hasLogin={config.login !== null} content={content} />
    )
  );
}

function PageLoader() {
  const { messages } = useTranslation();
  return (
    <Suspense fallback={<p role="status">{messages.loading}</p>}>
      <Outlet />
    </Suspense>
  );
}

/**
 * The routes of table E1-2 that exist. Live comes with its own work package.
 * Studio needs a login, so it never opens in the static mode.
 */
export const ROUTES: RouteObject[] = [
  {
    element: <App />,
    errorElement: <RouteError />,
    children: [
      {
        element: <PageLoader />,
        errorElement: <RouteError />,
        children: [
          { path: `/${CALLBACK_PATH}`, element: <LoginReturn /> },
          { path: "/studio/*", element: <StudioRoute /> },
          {
            element: <PublishedPages />,
            children: [
              { path: "/", element: <LastHome /> },
              { path: "/h/:generation", element: <HomeRoute /> },
              {
                path: "/s/:generation/:variantId/:screenKey",
                element: <ScenarioRoute />,
              },
              { path: "/c/:generation/:variantId", element: <CompareRoute /> },
              { path: "*", element: <NotFoundPage /> },
            ],
          },
        ],
      },
    ],
  },
];
