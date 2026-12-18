export interface Ticket { id: number; team: string; confidence?: number; status?: string }

const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function submitTicket(subject: string, body: string): Promise<Ticket> {
  const res = await fetch(`${BASE}/tickets`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ subject, body }),
  });
  if (!res.ok) throw new Error(`submit failed: ${res.status}`);
  return res.json();
}

export const reassignTicket = async (id: number, team: string): Promise<Ticket> => {
  const res = await fetch(`${BASE}/tickets/${id}/reassign`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ team }),
  });
  return res.json();
};
