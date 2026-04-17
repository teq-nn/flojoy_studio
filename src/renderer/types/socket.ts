import { z } from "zod";

export enum ServerStatus {
  STANDBY = "🐢 awaiting a new job",

  // client-only statuses
  OFFLINE = "🛑 server offline",
  CONNECTING = "Connecting to server...",
}

export const ServerStatusEnum = z.nativeEnum(ServerStatus);
export type ServerStatusEnum = z.infer<typeof ServerStatusEnum>;
