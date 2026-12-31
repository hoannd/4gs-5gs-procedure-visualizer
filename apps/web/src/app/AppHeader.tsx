import { useEffect } from "react";
import { Link, NavLink, useLocation } from "react-router";

import { LANGUAGES, type Language, useTranslation } from "../ui/messages";
import { type Theme, usePreferences } from "../ui/preferences";
import { LoginControl } from "./LoginControl";
import { useStudioStart } from "./use-login";

export function AppHeader() {
  const { messages } = useTranslation();
  const { language, theme } = usePreferences();
  const { pathname } = useLocation();
  const studioStart = useStudioStart();

  useEffect(() => {
    document.documentElement.lang = language;
    document.documentElement.dataset.theme = theme;
  }, [language, theme]);

  return (
    <header className="app-header">
      <Link to="/" className="app-name">
        {messages.appName}
      </Link>
      <nav aria-label={messages.mainPages}>
        <NavLink to="/h/4g">4G EPS</NavLink>
        <NavLink to="/h/5g">5GS</NavLink>
        {studioStart !== null && (
          <Link
            to={studioStart}
            aria-current={pathname.startsWith("/studio/") ? "page" : undefined}
          >
            Studio
          </Link>
        )}
      </nav>
      <label>
        {messages.language}
        <select
          value={language}
          onChange={(event) => {
            usePreferences.setState({
              language: event.target.value as Language,
            });
          }}
        >
          {Object.entries(LANGUAGES).map(([key, name]) => (
            <option key={key} value={key}>
              {name}
            </option>
          ))}
        </select>
      </label>
      <label>
        {messages.theme}
        <select
          value={theme}
          onChange={(event) => {
            usePreferences.setState({ theme: event.target.value as Theme });
          }}
        >
          <option value="system">{messages.themeSystem}</option>
          <option value="light">{messages.themeLight}</option>
          <option value="dark">{messages.themeDark}</option>
        </select>
      </label>
      <LoginControl />
    </header>
  );
}
