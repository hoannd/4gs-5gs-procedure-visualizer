import "./ui/theme.css";
import "./ui/layout.css";

import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { createBrowserRouter, createHashRouter } from "react-router";
import { RouterProvider } from "react-router/dom";

import { ROUTES } from "./app/routes";

const container = document.getElementById("root");
if (container === null) {
  throw new Error("index.html has no element with the id root");
}
const router = __HASH_ROUTER__
  ? createHashRouter(ROUTES)
  : createBrowserRouter(ROUTES);

createRoot(container).render(
  <StrictMode>
    <RouterProvider router={router} />
  </StrictMode>,
);
