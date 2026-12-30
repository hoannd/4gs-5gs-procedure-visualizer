import { useEffect } from "react";
import { Link, NavLink } from "react-router";

import { LANGUAGES, type Language, useTranslation } from "../ui/messages";
import { type Theme, usePreferences } from "../ui/preferences";
import { LoginControl } from "./LoginControl";

export function AppHeader() {
  const { messages } = useTranslation();
  const { language, theme } = usePreferences();

  useEffect(() => {
    document.documentElement.lang = language;
    document.documentElement.dataset.theme = theme;
  }, [language, theme]);

  return (
    <header className="app-header">
      <Link to="/" className="app-name">
        {messages.appName}
      </Link>
      <nav aria-label={messages.generations}>
        <NavLink to="/h/4g">4G EPS</NavLink>
        <NavLink to="/h/5g">5GS</NavLink>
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
