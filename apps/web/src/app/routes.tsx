import { lazy, Suspense } from "react";
import { Navigate, Outlet, type RouteObject, useParams } from "react-router";

import { CALLBACK_PATH } from "../data/login-flow";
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

function StudioRoute() {
  const { data: config } = useAppConfig();
  return <StudioRoutes hasLogin={config?.login != null} />;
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
 * The routes of table E1-2 that exist. The comparison `/c/` and Live come with
 * their own work packages. Studio needs a login, so it never opens in the
 * static mode.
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
              { path: "*", element: <NotFoundPage /> },
            ],
          },
        ],
      },
    ],
  },
];
