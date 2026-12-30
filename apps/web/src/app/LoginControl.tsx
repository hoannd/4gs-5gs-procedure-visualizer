import { useState } from "react";

import { endLogin, startLogin } from "../data/login-flow";
import { useTranslation } from "../ui/messages";
import { useAppConfig, useLogin } from "./use-login";

/** The name of the person, and the button that starts or ends the login. */
export function LoginControl() {
  const { messages } = useTranslation();
  const { data: config } = useAppConfig();
  const { data: login } = useLogin();
  const [hasFailed, setHasFailed] = useState(false);

  const settings = config?.login;
  if (!settings || !login) {
    return null;
  }
  const { session } = login;
  if (session) {
    return (
      <div className="login">
        <span title={messages.loggedInAs}>{session.userName}</span>
        <button type="button" onClick={() => void endLogin(settings, session)}>
          {messages.logOut}
        </button>
      </div>
    );
  }
  return (
    <div className="login">
      {hasFailed && <span role="alert">{messages.loginUnreachable}</span>}
      <button
        type="button"
        onClick={() => {
          setHasFailed(false);
          startLogin(settings, { isSilent: false }).catch(() => {
            setHasFailed(true);
          });
        }}
      >
        {messages.logIn}
      </button>
    </div>
  );
}
