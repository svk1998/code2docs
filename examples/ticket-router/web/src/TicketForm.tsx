import { useState } from "react";
import { submitTicket, Ticket } from "./api";

export function TicketForm() {
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [result, setResult] = useState<Ticket | null>(null);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setResult(await submitTicket(subject, body));
  }

  return (
    <form onSubmit={onSubmit}>
      <input value={subject} onChange={(e) => setSubject(e.target.value)} />
      <textarea value={body} onChange={(e) => setBody(e.target.value)} />
      <button type="submit">Submit</button>
      {result && <p>Routed to {result.team}</p>}
    </form>
  );
}
