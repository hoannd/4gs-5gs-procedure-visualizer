import { Link } from "react-router";

import { useTranslation } from "../ui/messages";
import { Problem } from "../ui/Problem";

export function NotFoundPage() {
  const { messages } = useTranslation();
  return (
    <Problem title={messages.notFoundTitle}>
      <p>{messages.notFoundText}</p>
      <Link to="/">{messages.backHome}</Link>
    </Problem>
  );
}
