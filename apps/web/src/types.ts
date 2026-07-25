export type User = {
  id: number;
  full_name: string;
  email: string;
  role: string;
  branch_id: number | null;
  status: string;
  verification_status: string;
};

export type AuthPayload = {
  access_token: string;
  user: User;
  permissions: string[];
};

export type DashboardData = {
  cards: Record<string, number>;
  fleetStatus: { status: string; count: number }[];
  bookingStatus: { status: string; count: number }[];
};
